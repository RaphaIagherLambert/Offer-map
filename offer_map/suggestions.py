import re

import httpx

from offer_map.config import settings
from offer_map.hot_list import DEMO_TOP_50
from offer_map.marketplaces import MARKETPLACES

# Broader demo catalog simulating open-web Google results (not limited to Top 50).
_DEMO_WEB_CATALOG: list[str] = [
    *DEMO_TOP_50,
    "iPhone 15 Pro Max 256GB",
    "iPhone 14 128GB",
    "Samsung Galaxy A54 5G",
    "Samsung Galaxy Buds2 Pro",
    "Motorola Edge 40 Neo",
    "Xiaomi Redmi Note 13 Pro",
    "Google Pixel 8",
    "MacBook Air M2 13 polegadas",
    "MacBook Pro M3 14 polegadas",
    "Notebook Lenovo IdeaPad 3",
    "Notebook Acer Aspire 5",
    "Smart TV LG 50 polegadas 4K",
    "Smart TV Samsung 65 polegadas QLED",
    "Console Nintendo Switch OLED",
    "Controle DualSense PS5",
    "Headset Gamer HyperX Cloud II",
    "Cadeira ergonômica Flexform",
    "Mesa digitalizadora Wacom",
    "Projetor Epson Home Cinema",
    "Lava e seca Samsung 11kg",
    "Máquina de lavar Brastemp 12kg",
    "Cooktop indução Electrolux 4 bocas",
    "Forno elétrico de embutir Fischer",
    "Freezer vertical Consul 142L",
    "Frigobar Midea 93L",
    "Purificador de água Electrolux",
    "Ventilador de coluna Mondial",
    "Umidificador de ar Ultrasonic",
    "Desumidificador de ar Desidrat",
    "Aspirador robô iRobot Roomba",
    "Aspirador robô Multilaser",
    "Ferro de passar a vapor Philips",
    "Torradeira elétrica Oster",
    "Sanduicheira grill Britânia",
    "Batedeira planetária Arno",
    "Processador de alimentos Mondial",
    "Panela elétrica de arroz Panasonic",
    "Chaleira elétrica inox Tramontina",
    "Garrafa térmica Stanley 1L",
    "Mochila escolar Eastpak",
    "Mochila de hiking Deuter",
    "Mala de bordo Samsonite",
    "Relógio smartwatch Garmin Forerunner",
    "Relógio Orient automático",
    "Óculos de sol Ray-Ban Aviator",
    "Bolsa feminina Schutz",
    "Carteira masculina couro",
    "Perfume Calvin Klein Eternity",
    "Perfume Paco Rabanne 1 Million",
    "Kit skincare La Roche-Posay",
    "Protetor solar facial Nivea Sun",
    "Shampoo Salon Line Meu Liso",
    "Condicionador Pantene Hidratação",
    "Escova secadora Taiff Vulcan",
    "Aparador de pelos Multigroom Philips",
    "Creme para barbear Gillette",
    "Escova de dentes elétrica Oral-B",
    "Irrigador oral Waterpik",
    "Termômetro digital G-Tech",
    "Oxímetro de dedo Beurer",
    "Tensiómetro digital Microlife",
    "Nebulizador ultrassônico G-Tech",
    "Cadeira de alimentação Burigotto",
    "Berço desmontável Pampers",
    "Carrinho de bebê Galzerano",
    "Fralda Pampers Confort Sec G",
    "Mamadeira Philips Avent",
    "Bicicleta ergométrica Movement",
    "Esteira elétrica Athletic",
    "Halteres ajustáveis 20kg",
    "Kit yoga tapete e bloco",
    "Bola de futebol campo Nike",
    "Raquete de tênis Wilson",
    "Patins inline Rollerblade",
    "Skate profissional Element",
    "Capacete bike MTB",
    "Tenda camping 4 pessoas",
    "Saco de dormir camping",
    "Lanterna LED recarregável",
    "Multiferramenta Victorinox",
    "Jogo de ferramentas Bosch",
    "Furadeira parafusadeira Makita",
    "Serra tico-tico Black+Decker",
    "Compressor de ar portátil",
    "Pneu Aro 15 185/65",
    "GPS automotivo Garmin",
    "Suporte veicular celular",
    "Carregador veicular USB-C 65W",
    "Papel A4 Chamex 500 folhas",
    "Caneta esferográfica Bic",
    "Caderno universitário 10 matérias",
    "Mochila notebook anti-furto",
    "Calculadora científica Casio",
    "Lousa digital interativa",
    "Projetor laser 4K",
    "Roteador mesh Intelbras",
    "Switch gigabit 8 portas TP-Link",
    "Cabo HDMI 2.1 2 metros",
    "Webcam Logitech C920",
    "Microfone condensador Blue Yeti",
    "Ring light 26cm com tripé",
    "HD externo Seagate 2TB",
    "Pen drive SanDisk 128GB",
    "Cartão microSD 256GB Samsung",
    "Nobreak APC 1200VA",
    "Estabilizador 500VA TS Shara",
    "Fonte notebook universal",
    "Teclado sem fio Microsoft",
    "Mousepad gamer grande",
    "Suporte articulado monitor",
    "Hub USB-C 7 em 1",
    "Carregador MagSafe Apple",
    "Power bank 20000mAh Anker",
    "Fone intra-auricular Samsung",
    "Soundbar Samsung 2.1 canais",
    "Home Theater LG 1000W",
    "Violão nylon Giannini",
    "Teclado musical Casio 61 teclas",
    "Bateria eletrônica Roland",
    "Livro O Senhor dos Anéis box",
    "Kindle Paperwhite 16GB",
    "Audiobook speaker Alexa Echo",
    "Google Nest Mini",
    "Lâmpada inteligente WiZ",
    "Tomada inteligente Intelbras",
    "Fechadura digital Yale",
    "Campainha vídeo Ring",
    "Câmera de segurança Intelbras IP",
    "Sensor de movimento Zigbee",
    "Kit jardinagem completo",
    "Cortador de grama elétrico",
    "Mangueira retrátil 30 metros",
    "Churrasqueira a gás portátil",
    "Grelha elétrica Cadence",
    "Cooler cerveja 12 latas",
    "Piscina inflável 3000L",
    "Boia inflável adulto",
    "Prancha de surf iniciante",
    "Óculos de natação Speedo",
    "Ração Golden Special Cães 15kg",
    "Areia sanitária gatos 4kg",
    "Coleira antipulgas cães",
    "Aquário 40 litros completo",
    "Ração Whiskas Gatos Sachê",
]

_STORE_SUFFIXES = tuple(
    sorted({m.name for m in MARKETPLACES.values()}, key=len, reverse=True)
) + (
    "Amazon.com.br",
    "Wikipedia",
    "Buscapé",
    "Zoom",
)

_TITLE_SPLIT = re.compile(r"\s*[|\-–—:]\s*")


def _clean_google_title(title: str) -> str:
    text = title.strip()
    for _ in range(3):
        parts = _TITLE_SPLIT.split(text)
        if len(parts) < 2:
            break
        tail = parts[-1].strip()
        if any(store.lower() in tail.lower() for store in _STORE_SUFFIXES):
            text = parts[-2].strip()
            continue
        if len(tail) < 40 and not tail.endswith("?"):
            text = parts[-2].strip()
            continue
        break
    return re.sub(r"\s+", " ", text).strip()


def _unique_keep_order(items: list[str], limit: int) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        key = item.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        result.append(item.strip())
        if len(result) >= limit:
            break
    return result


def _google_suggestions(query: str, *, limit: int) -> list[str]:
    if not settings.google_api_key or not settings.google_cse_id:
        raise RuntimeError("Google API credentials required for live suggestions")

    params = {
        "key": settings.google_api_key,
        "cx": settings.google_cse_id,
        "q": query.strip(),
        "num": min(max(limit, 1), 10),
        "gl": "br",
        "hl": "pt-BR",
        "safe": "active",
    }
    with httpx.Client(timeout=15.0) as client:
        response = client.get("https://www.googleapis.com/customsearch/v1", params=params)
        response.raise_for_status()
        payload = response.json()

    titles = [
        _clean_google_title(item.get("title", ""))
        for item in payload.get("items", [])
    ]
    return _unique_keep_order([t for t in titles if len(t) >= 3], limit)


def _demo_suggestions(session, query: str, *, limit: int) -> list[str]:
    from offer_map.db import HotProduct, UserProduct
    from offer_map.hot_list import current_list_month

    needle = query.strip().lower()
    candidates: list[str] = []

    for name in _DEMO_WEB_CATALOG:
        if needle in name.lower():
            candidates.append(name)

    month = current_list_month()
    for row in (
        session.query(HotProduct.name)
        .filter(HotProduct.list_month == month, HotProduct.name.ilike(f"%{needle}%"))
        .order_by(HotProduct.rank)
        .limit(limit)
        .all()
    ):
        candidates.append(row[0])

    for row in (
        session.query(UserProduct.name)
        .filter(UserProduct.name.ilike(f"%{needle}%"))
        .order_by(UserProduct.created_at.desc())
        .limit(limit)
        .all()
    ):
        candidates.append(row[0])

    # Google-like prefix matches when the query is short.
    if len(candidates) < limit and len(needle) >= 2:
        for name in _DEMO_WEB_CATALOG:
            words = name.lower().split()
            if any(word.startswith(needle) for word in words):
                candidates.append(name)

    return _unique_keep_order(candidates, limit)


def suggest_products(session, query: str, *, limit: int = 10) -> list[str]:
    """
    Suggest product names like a Google search — open web, not limited to Top 50.
    Live mode uses Google Custom Search result titles; demo uses a broad catalog.
    """
    needle = query.strip()
    if len(needle) < 2:
        return []

    if settings.discovery_mode.lower() == "google":
        try:
            live = _google_suggestions(needle, limit=limit)
            if live:
                return live
        except Exception:
            pass

    return _demo_suggestions(session, needle, limit=limit)
