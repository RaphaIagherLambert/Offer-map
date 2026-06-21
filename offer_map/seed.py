from offer_map.db import HotProduct, PriceAlert, User, UserProduct
from offer_map.guest import GUEST_EMAIL, get_or_create_guest_user
from offer_map.hot_list import current_list_month, refresh_hot_list
from offer_map.marketplaces import DEFAULT_MARKETPLACE_IDS


def seed_demo_data(session) -> int:
    created = 0

    get_or_create_guest_user(session)

    if not session.query(User).filter_by(email="demo@example.com").first():
        session.add(
            User(
                email="demo@example.com",
                delivery_location="BR",
                marketplaces=DEFAULT_MARKETPLACE_IDS.copy(),
            )
        )
        created += 1

    session.commit()

    month = current_list_month()
    if not session.query(HotProduct).filter_by(list_month=month).first():
        refresh_hot_list(session, list_month=month)
        created += 1

    guest = session.query(User).filter_by(email=GUEST_EMAIL).one()
    if not session.query(UserProduct).filter_by(user_id=guest.id).first():
        product = UserProduct(
            user_id=guest.id,
            name="Apple AirPods Pro 2ª geração",
        )
        session.add(product)
        session.commit()
        session.refresh(product)
        created += 1

        session.add(
            PriceAlert(
                user_id=guest.id,
                user_product_id=product.id,
                max_price=1700.0,
                currency="BRL",
            )
        )
        session.commit()
        created += 1

    return created
