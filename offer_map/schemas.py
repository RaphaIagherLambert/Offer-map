from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator

from offer_map.marketplaces import DEFAULT_MARKETPLACE_IDS, validate_marketplace_ids


class MarketplaceOut(BaseModel):
    id: str
    name: str
    url: str
    country: str


class UserCreate(BaseModel):
    email: EmailStr
    delivery_location: str = Field(min_length=2, max_length=16, examples=["BR"])
    marketplaces: list[str] = Field(default_factory=lambda: DEFAULT_MARKETPLACE_IDS.copy())

    @field_validator("marketplaces")
    @classmethod
    def validate_marketplaces(cls, value: list[str]) -> list[str]:
        return validate_marketplace_ids(value)


class UserOut(BaseModel):
    id: int
    email: EmailStr
    delivery_location: str
    marketplaces: list[str]

    @classmethod
    def from_db(cls, user) -> "UserOut":
        return cls(
            id=user.id,
            email=user.email,
            delivery_location=user.delivery_location,
            marketplaces=user.marketplaces,
        )


class HotProductOut(BaseModel):
    id: int
    rank: int
    name: str
    list_month: str
    updated_at: datetime

    model_config = {"from_attributes": True}


class HotListOut(BaseModel):
    list_month: str
    products: list[HotProductOut]
    total: int


class ProductSuggestionOut(BaseModel):
    suggestions: list[str]


class AlertOnRegister(BaseModel):
    max_price: float = Field(gt=0)
    currency: str = "BRL"


class UserProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=512)
    alert: AlertOnRegister | None = None


class UserProductOut(BaseModel):
    id: int
    user_id: int
    name: str
    created_at: datetime
    alert: AlertOnRegister | None = None

    model_config = {"from_attributes": True}


class OfferOut(BaseModel):
    id: int
    provider: str
    source_type: str
    title: str
    url: str
    price: float
    currency: str
    in_stock: bool
    ships_to: str
    is_promotion: bool
    promotion_label: str | None
    search_rank: int | None = None
    discovered_via: str = "google_search"
    fetched_at: datetime

    model_config = {"from_attributes": True}


class AlertOut(BaseModel):
    id: int
    user_id: int
    user_product_id: int
    max_price: float
    currency: str
    active: bool

    model_config = {"from_attributes": True}


class ScanResult(BaseModel):
    items_scanned: int
    offers_upserted: int


class AlertCheckResult(BaseModel):
    alerts_checked: int
    notifications_sent: int


class HotListRefreshResult(BaseModel):
    list_month: str
    products_refreshed: int
