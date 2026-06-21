from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

from offer_map.config import settings
from offer_map.users import parse_user_marketplaces, serialize_user_marketplaces


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    delivery_location: Mapped[str] = mapped_column(String(16), index=True)
    marketplaces_json: Mapped[str] = mapped_column(
        Text,
        default=lambda: serialize_user_marketplaces(None),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    products: Mapped[list["UserProduct"]] = relationship(back_populates="user")
    alerts: Mapped[list["PriceAlert"]] = relationship(back_populates="user")

    @property
    def marketplaces(self) -> list[str]:
        return parse_user_marketplaces(self.marketplaces_json)

    @marketplaces.setter
    def marketplaces(self, marketplace_ids: list[str]) -> None:
        self.marketplaces_json = serialize_user_marketplaces(marketplace_ids)


class HotProduct(Base):
    """Top 50 most searched products on Google — refreshed monthly."""

    __tablename__ = "hot_products"
    __table_args__ = (UniqueConstraint("list_month", "rank", name="uq_hot_month_rank"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rank: Mapped[int] = mapped_column(Integer, index=True)
    name: Mapped[str] = mapped_column(String(512))
    list_month: Mapped[str] = mapped_column(String(7), index=True)  # YYYY-MM
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    offers: Mapped[list["Offer"]] = relationship(back_populates="hot_product")


class UserProduct(Base):
    """Product registered by a logged-in user."""

    __tablename__ = "user_products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    user: Mapped["User"] = relationship(back_populates="products")
    offers: Mapped[list["Offer"]] = relationship(back_populates="user_product")
    alerts: Mapped[list["PriceAlert"]] = relationship(back_populates="user_product")


class Offer(Base):
    __tablename__ = "offers"
    __table_args__ = (
        CheckConstraint(
            "(hot_product_id IS NOT NULL AND user_product_id IS NULL) OR "
            "(hot_product_id IS NULL AND user_product_id IS NOT NULL)",
            name="ck_offer_single_target",
        ),
        UniqueConstraint(
            "hot_product_id", "provider", "external_id", name="uq_hot_offer_source"
        ),
        UniqueConstraint(
            "user_product_id", "provider", "external_id", name="uq_user_offer_source"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    hot_product_id: Mapped[int | None] = mapped_column(
        ForeignKey("hot_products.id"), index=True, nullable=True
    )
    user_product_id: Mapped[int | None] = mapped_column(
        ForeignKey("user_products.id"), index=True, nullable=True
    )
    provider: Mapped[str] = mapped_column(String(64), index=True)
    source_type: Mapped[str] = mapped_column(String(32))
    external_id: Mapped[str] = mapped_column(String(128))
    title: Mapped[str] = mapped_column(String(512))
    url: Mapped[str] = mapped_column(String(1024))
    price: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(8), default="BRL")
    in_stock: Mapped[bool] = mapped_column(Boolean, default=True)
    ships_to: Mapped[str] = mapped_column(String(16), index=True)
    is_promotion: Mapped[bool] = mapped_column(Boolean, default=False)
    promotion_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    search_rank: Mapped[int | None] = mapped_column(Integer, nullable=True)
    discovered_via: Mapped[str] = mapped_column(String(32), default="google_search")
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    hot_product: Mapped["HotProduct | None"] = relationship(back_populates="offers")
    user_product: Mapped["UserProduct | None"] = relationship(back_populates="offers")


class PriceAlert(Base):
    __tablename__ = "price_alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    user_product_id: Mapped[int] = mapped_column(ForeignKey("user_products.id"), index=True)
    max_price: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(8), default="BRL")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    last_triggered_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    user: Mapped["User"] = relationship(back_populates="alerts")
    user_product: Mapped["UserProduct"] = relationship(back_populates="alerts")


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    alert_id: Mapped[int] = mapped_column(ForeignKey("price_alerts.id"), index=True)
    offer_id: Mapped[int] = mapped_column(ForeignKey("offers.id"), index=True)
    message: Mapped[str] = mapped_column(Text)
    sent_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )


engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
