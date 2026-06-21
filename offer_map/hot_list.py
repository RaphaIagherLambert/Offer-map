from datetime import datetime, timezone

from sqlalchemy.orm import Session

from offer_map.db import HotProduct

# Demo top-50 for Brazil. In production, replace fetch_top_searched_products()
# with Google Trends / search interest API and run refresh_hot_list() monthly.
DEMO_TOP_50: list[str] = [
    "iPhone 15",
    "Samsung Galaxy S24",
    "Apple AirPods Pro 2ª geração",
    "Smart TV 55 polegadas 4K",
    "Notebook Dell Inspiron 15",
    "PlayStation 5",
    "Xbox Series X",
    "Geladeira Brastemp Frost Free",
    "Fogão 4 bocas Consul",
    "Micro-ondas Electrolux 31 litros",
    "Ar condicionado Split 12000 BTUs",
    "Aspirador de pó vertical",
    "Air Fryer Mondial 4 litros",
    "Cafeteira Nespresso Vertuo",
    "Liquidificador Philips Walita",
    "Panela de pressão elétrica",
    "Fone de ouvido Bluetooth JBL",
    "Caixa de som JBL Flip 6",
    "Kindle 11ª geração",
    "Tablet Samsung Galaxy Tab A9",
    "Apple Watch Series 9",
    "Smartwatch Xiaomi Redmi Watch",
    "Câmera GoPro Hero 12",
    "Impressora multifuncional HP",
    "Roteador Wi-Fi 6 TP-Link",
    "SSD Kingston 1TB",
    "Memória RAM DDR4 16GB",
    "Placa de vídeo RTX 4060",
    "Monitor gamer 27 polegadas 144Hz",
    "Teclado mecânico Logitech",
    "Mouse sem fio Logitech MX Master",
    "Cadeira gamer DT3 Sports",
    "Mesa para escritório",
    "Tênis Nike Air Max",
    "Tênis Adidas Ultraboost",
    "Bicicleta caloi aro 29",
    "Patinete elétrico Xiaomi",
    "Perfume Lancôme La Vie Est Belle",
    "Kit maquiagem Ruby Rose",
    "Secador de cabelo Taiff",
    "Barbeador Philips OneBlade",
    "Relógio Casio G-Shock",
    "Mochila executiva Samsonite",
    "Mala de viagem 23kg",
    "Ventilador de teto",
    "Purificador de ar",
    "Robô aspirador Xiaomi",
    "Cama box casal ortopédica",
    "Colchão Queen molas ensacadas",
    "Jogo de panelas antiaderente Tramontina",
]


def current_list_month(now: datetime | None = None) -> str:
    moment = now or datetime.now(timezone.utc)
    return moment.strftime("%Y-%m")


def fetch_top_searched_products() -> list[str]:
    """Fetch the current top 50 from Google search interest. Demo list for now."""
    return DEMO_TOP_50[:50]


def refresh_hot_list(session: Session, *, list_month: str | None = None) -> int:
    month = list_month or current_list_month()
    names = fetch_top_searched_products()

    session.query(HotProduct).filter_by(list_month=month).delete()
    for rank, name in enumerate(names, start=1):
        session.add(HotProduct(rank=rank, name=name, list_month=month))
    session.commit()
    return len(names)

