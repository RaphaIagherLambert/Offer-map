import time

import typer
from apscheduler.schedulers.blocking import BlockingScheduler

from offer_map.alerts import check_alerts
from offer_map.config import settings
from offer_map.db import HotProduct, Offer, SessionLocal, User, UserProduct, init_db
from offer_map.hot_list import current_list_month, refresh_hot_list
from offer_map.suggestions import suggest_products
from offer_map.marketplaces import DEFAULT_MARKETPLACE_IDS, MARKETPLACES, validate_marketplace_ids
from offer_map.scanner import filter_offers_for_user, scan_all, sort_offers_impartial
from offer_map.seed import seed_demo_data

app = typer.Typer(help="offer-map CLI")


@app.command()
def init() -> None:
    """Initialize database, hot list, and demo data."""
    init_db()
    with SessionLocal() as session:
        created = seed_demo_data(session)
    typer.echo(f"Database ready. Records created: {created}")


@app.command("user-create")
def user_create(
    email: str,
    location: str = "BR",
    marketplaces: str = "",
) -> None:
    selected = (
        validate_marketplace_ids([part.strip() for part in marketplaces.split(",") if part.strip()])
        if marketplaces
        else DEFAULT_MARKETPLACE_IDS.copy()
    )
    with SessionLocal() as session:
        user = User(
            email=email,
            delivery_location=location.upper(),
            marketplaces=selected,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        typer.echo(
            f"User #{user.id} {user.email} ({user.delivery_location}) "
            f"marketplaces={', '.join(user.marketplaces)}"
        )


@app.command("hot-list")
def hot_list() -> None:
    """Show the current top 50 hot products."""
    with SessionLocal() as session:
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
        typer.echo(f"Hot list ({month}) — {len(rows)} products")
        for row in rows:
            typer.echo(f"{row.rank:2}. {row.name}")


@app.command("hot-refresh")
def hot_refresh() -> None:
    """Refresh the monthly top 50 list."""
    with SessionLocal() as session:
        month = current_list_month()
        count = refresh_hot_list(session, list_month=month)
    typer.echo(f"Refreshed {count} hot products for {month}.")


@app.command("suggestions")
def suggestions(query: str) -> None:
    with SessionLocal() as session:
        items = suggest_products(session, query)
    if not items:
        typer.echo("No suggestions.")
        raise typer.Exit(code=1)
    for item in items:
        typer.echo(item)


@app.command("product-add")
def product_add(user_id: int, name: str, max_price: float = 0, currency: str = "BRL") -> None:
    """Register a user product. Optionally set a price alert."""
    with SessionLocal() as session:
        user = session.get(User, user_id)
        if not user:
            typer.echo("User not found.")
            raise typer.Exit(code=1)
        product = UserProduct(user_id=user_id, name=name.strip())
        session.add(product)
        session.commit()
        session.refresh(product)
        typer.echo(f"Product #{product.id}: {product.name}")
        if max_price > 0:
            from offer_map.db import PriceAlert

            session.add(
                PriceAlert(
                    user_id=user_id,
                    user_product_id=product.id,
                    max_price=max_price,
                    currency=currency,
                )
            )
            session.commit()
            typer.echo(f"Alert set at {currency} {max_price:.2f}")


@app.command("offers-hot")
def offers_hot(hot_product_id: int, location: str = "BR") -> None:
    with SessionLocal() as session:
        rows = (
            session.query(Offer)
            .filter_by(hot_product_id=hot_product_id, ships_to=location.upper())
            .all()
        )
        rows = sort_offers_impartial(rows)
        if not rows:
            typer.echo("No offers found. Run `scan` first.")
            raise typer.Exit(code=1)
        for offer in rows:
            typer.echo(f"{offer.provider:15} {offer.currency} {offer.price:8.2f}  {offer.url}")


@app.command("offers-user")
def offers_user(user_id: int, product_id: int, location: str = "") -> None:
    with SessionLocal() as session:
        user = session.get(User, user_id)
        if not user:
            typer.echo("User not found.")
            raise typer.Exit(code=1)
        target = (location or user.delivery_location).upper()
        rows = (
            session.query(Offer)
            .filter_by(user_product_id=product_id, ships_to=target)
            .all()
        )
        rows = filter_offers_for_user(rows, user)
        rows = sort_offers_impartial(rows)
        if not rows:
            typer.echo("No offers found. Run `scan` first.")
            raise typer.Exit(code=1)
        for offer in rows:
            typer.echo(f"{offer.provider:15} {offer.currency} {offer.price:8.2f}  {offer.url}")


@app.command("marketplaces-list")
def marketplaces_list() -> None:
    for item in MARKETPLACES.values():
        typer.echo(f"{item.id:15} {item.name:16} {item.url}")


@app.command()
def scan(location: str = "") -> None:
    with SessionLocal() as session:
        items, upserted = scan_all(session, location=location or None)
    typer.echo(f"Scanned {items} item(s), upserted {upserted} offer(s).")


@app.command()
def alerts() -> None:
    with SessionLocal() as session:
        checked, sent = check_alerts(session)
    typer.echo(f"Checked {checked} alert(s), sent {sent} notification(s).")


@app.command()
def watch() -> None:
    """Run periodic scan, monthly hot-list refresh, and alert checks."""
    scheduler = BlockingScheduler()
    last_hot_month = {"value": ""}

    def job() -> None:
        with SessionLocal() as session:
            month = current_list_month()
            if last_hot_month["value"] != month:
                refresh_hot_list(session, list_month=month)
                last_hot_month["value"] = month
                typer.echo(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] hot list refreshed for {month}")
            scan_all(session)
            checked, sent = check_alerts(session)
        typer.echo(
            f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] scan complete; "
            f"checked {checked} alerts, sent {sent} notifications"
        )

    scheduler.add_job(job, "interval", minutes=settings.scan_interval_minutes, id="offer_watch")
    typer.echo(f"Watching every {settings.scan_interval_minutes} minute(s). Ctrl+C to stop.")
    job()
    scheduler.start()


def main() -> None:
    app()


if __name__ == "__main__":
    main()
