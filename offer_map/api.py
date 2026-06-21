from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from offer_map.alerts import check_alerts
from offer_map.config import settings
from offer_map.db import HotProduct, Offer, PriceAlert, SessionLocal, User, UserProduct, init_db
from offer_map.guest import get_or_create_guest_user
from offer_map.hot_list import current_list_month, refresh_hot_list
from offer_map.marketplaces import MARKETPLACES
from offer_map.scanner import filter_offers_for_user, scan_all, sort_offers_impartial
from offer_map.schemas import (
    AlertCheckResult,
    AlertOnRegister,
    AlertOut,
    HotListOut,
    HotListRefreshResult,
    HotProductOut,
    MarketplaceOut,
    OfferOut,
    ProductSuggestionOut,
    ScanResult,
    UserCreate,
    UserOut,
    UserProductCreate,
    UserProductOut,
)
from offer_map.seed import seed_demo_data
from offer_map.suggestions import suggest_products

STATIC_DIR = Path(__file__).resolve().parent.parent / "preview-web" / "dist"

api = APIRouter(prefix="/api")


def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def _product_out(session: Session, product: UserProduct, user_id: int) -> UserProductOut:
    alert = (
        session.query(PriceAlert)
        .filter_by(user_id=user_id, user_product_id=product.id, active=True)
        .first()
    )
    alert_data = (
        AlertOnRegister(max_price=alert.max_price, currency=alert.currency) if alert else None
    )
    return UserProductOut(
        id=product.id,
        user_id=product.user_id,
        name=product.name,
        created_at=product.created_at,
        alert=alert_data,
    )


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    with SessionLocal() as session:
        seed_demo_data(session)
        get_or_create_guest_user(session)
        month = current_list_month()
        if not session.query(HotProduct).filter_by(list_month=month).first():
            refresh_hot_list(session, list_month=month)
        scan_all(session)
    yield


app = FastAPI(title="offer-map", version="0.3.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@api.get("/health")
def health() -> dict[str, str | bool]:
    return {
        "status": "ok",
        "discovery_mode": settings.discovery_mode,
        "open_access": settings.open_access,
        "google_configured": bool(settings.google_api_key and settings.google_cse_id),
    }


@api.get("/marketplaces", response_model=list[MarketplaceOut])
def list_marketplaces() -> list[MarketplaceOut]:
    return [
        MarketplaceOut(id=item.id, name=item.name, url=item.url, country=item.country)
        for item in MARKETPLACES.values()
    ]


@api.get("/hot-products", response_model=HotListOut)
def list_hot_products(session: Session = Depends(get_session)) -> HotListOut:
    month = current_list_month()
    rows = (
        session.query(HotProduct)
        .filter_by(list_month=month)
        .order_by(HotProduct.rank)
        .all()
    )
    if not rows:
        refresh_hot_list(session, list_month=month)
        rows = (
            session.query(HotProduct)
            .filter_by(list_month=month)
            .order_by(HotProduct.rank)
            .all()
        )
    return HotListOut(list_month=month, products=rows, total=len(rows))


@api.get("/hot-products/{hot_product_id}/offers", response_model=list[OfferOut])
def list_hot_offers(
    hot_product_id: int,
    location: str = Query(default="BR", min_length=2, max_length=16),
    session: Session = Depends(get_session),
) -> list[Offer]:
    product = session.get(HotProduct, hot_product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Hot product not found")
    offers = (
        session.query(Offer)
        .filter_by(hot_product_id=hot_product_id, ships_to=location.upper())
        .all()
    )
    return sort_offers_impartial(offers)


@api.get("/products/suggestions", response_model=ProductSuggestionOut)
def product_suggestions(
    q: str = Query(..., min_length=2, max_length=128),
    limit: int = Query(default=10, ge=1, le=20),
    session: Session = Depends(get_session),
) -> ProductSuggestionOut:
    return ProductSuggestionOut(suggestions=suggest_products(session, q, limit=limit))


@api.post("/hot-products/refresh", response_model=HotListRefreshResult)
def refresh_hot_products(session: Session = Depends(get_session)) -> HotListRefreshResult:
    month = current_list_month()
    count = refresh_hot_list(session, list_month=month)
    return HotListRefreshResult(list_month=month, products_refreshed=count)


# --- Open access: products without registration ---


@api.get("/products", response_model=list[UserProductOut])
def list_products_open(session: Session = Depends(get_session)) -> list[UserProductOut]:
    if not settings.open_access:
        raise HTTPException(status_code=403, detail="Registration required")
    user = get_or_create_guest_user(session)
    products = (
        session.query(UserProduct)
        .filter_by(user_id=user.id)
        .order_by(UserProduct.created_at.desc())
        .all()
    )
    return [_product_out(session, p, user.id) for p in products]


@api.post("/products", response_model=UserProductOut)
def create_product_open(
    payload: UserProductCreate,
    session: Session = Depends(get_session),
) -> UserProductOut:
    if not settings.open_access:
        raise HTTPException(status_code=403, detail="Registration required")
    user = get_or_create_guest_user(session)
    product = UserProduct(user_id=user.id, name=payload.name.strip())
    session.add(product)
    session.commit()
    session.refresh(product)

    if payload.alert:
        session.add(
            PriceAlert(
                user_id=user.id,
                user_product_id=product.id,
                max_price=payload.alert.max_price,
                currency=payload.alert.currency,
            )
        )
        session.commit()

    return _product_out(session, product, user.id)


@api.get("/products/{product_id}/offers", response_model=list[OfferOut])
def list_product_offers_open(
    product_id: int,
    location: str = Query(default="BR", min_length=2, max_length=16),
    session: Session = Depends(get_session),
) -> list[Offer]:
    if not settings.open_access:
        raise HTTPException(status_code=403, detail="Registration required")
    user = get_or_create_guest_user(session)
    product = session.get(UserProduct, product_id)
    if not product or product.user_id != user.id:
        raise HTTPException(status_code=404, detail="Product not found")

    offers = (
        session.query(Offer)
        .filter_by(user_product_id=product_id, ships_to=location.upper())
        .all()
    )
    offers = filter_offers_for_user(offers, user)
    return sort_offers_impartial(offers)


# --- Optional user registration (disabled while open_access is on) ---


@api.post("/users", response_model=UserOut)
def create_user(payload: UserCreate, session: Session = Depends(get_session)) -> UserOut:
    existing = session.query(User).filter_by(email=payload.email).one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="User already exists")
    user = User(
        email=payload.email,
        delivery_location=payload.delivery_location.upper(),
        marketplaces=payload.marketplaces,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return UserOut.from_db(user)


@api.get("/users/{user_id}/products", response_model=list[UserProductOut])
def list_user_products(
    user_id: int, session: Session = Depends(get_session)
) -> list[UserProductOut]:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    products = (
        session.query(UserProduct)
        .filter_by(user_id=user_id)
        .order_by(UserProduct.created_at.desc())
        .all()
    )
    return [_product_out(session, p, user_id) for p in products]


@api.post("/users/{user_id}/products", response_model=UserProductOut)
def register_user_product(
    user_id: int,
    payload: UserProductCreate,
    session: Session = Depends(get_session),
) -> UserProductOut:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    product = UserProduct(user_id=user_id, name=payload.name.strip())
    session.add(product)
    session.commit()
    session.refresh(product)
    if payload.alert:
        session.add(
            PriceAlert(
                user_id=user_id,
                user_product_id=product.id,
                max_price=payload.alert.max_price,
                currency=payload.alert.currency,
            )
        )
        session.commit()
    return _product_out(session, product, user_id)


@api.get("/users/{user_id}/products/{product_id}/offers", response_model=list[OfferOut])
def list_user_product_offers(
    user_id: int,
    product_id: int,
    location: str | None = Query(default=None, min_length=2, max_length=16),
    session: Session = Depends(get_session),
) -> list[Offer]:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    product = session.get(UserProduct, product_id)
    if not product or product.user_id != user_id:
        raise HTTPException(status_code=404, detail="Product not found")
    target_location = (location or user.delivery_location).upper()
    offers = (
        session.query(Offer)
        .filter_by(user_product_id=product_id, ships_to=target_location)
        .all()
    )
    offers = filter_offers_for_user(offers, user)
    return sort_offers_impartial(offers)


@api.post("/scan", response_model=ScanResult)
def scan(
    location: str | None = Query(default=None),
    session: Session = Depends(get_session),
) -> ScanResult:
    items_scanned, offers_upserted = scan_all(session, location=location)
    return ScanResult(items_scanned=items_scanned, offers_upserted=offers_upserted)


@api.post("/check-alerts", response_model=AlertCheckResult)
def run_alert_check(session: Session = Depends(get_session)) -> AlertCheckResult:
    alerts_checked, notifications_sent = check_alerts(session)
    return AlertCheckResult(
        alerts_checked=alerts_checked,
        notifications_sent=notifications_sent,
    )


app.include_router(api)

if STATIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="frontend")
