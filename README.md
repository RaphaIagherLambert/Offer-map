# offer-map

Compare product prices across Brazilian stores **without marketplace API partnerships**. Offers are discovered from **Google search results**, ranked impartially by price.

## Standalone — public URL (recommended for F&F)

Deploy **free** to the cloud and share a link like `https://offer-map.onrender.com` — works from anywhere, no PC IP.

See **[DEPLOY.md](DEPLOY.md)** for step-by-step (GitHub + Render, $0).

## Standalone — local PC only

**One command** starts the full website + API on your machine. **No registration required.**

```powershell
cd C:\Users\thais\Projects\offer-map
.\run-standalone.bat
```

| Who | URL |
|-----|-----|
| **You (same PC)** | http://localhost:8080 |
| **Family on same Wi‑Fi** | http://YOUR-PC-IP:8080 |

See **[STANDALONE.md](STANDALONE.md)** for local network testing.

---

## Core concepts

| Feature | Who can access | Description |
|---|---|---|
| **Top 50 (Hot List)** | Everyone (no login) | 50 most searched products on Google, refreshed monthly |
| **Meus produtos** | Open access (testing) / registered users (later) | Personal product watchlist with optional price alerts |
| **Product field** | Open access (testing) | Single text field with Google-style suggestions |
| **Suggestions** | Everyone | Google-style search — any product on the web, not just Top 50 |

## Default stores (5)

- [Magazine Luiza](https://www.magazineluiza.com.br/)
- [Mercado Livre](https://www.mercadolivre.com.br/)
- [Amazon Brasil](https://www.amazon.com.br/)
- [Americanas](https://www.americanas.com.br/)
- [Casas Bahia](https://www.casasbahia.com.br/)

---

## Setup

```powershell
cd C:\Users\thais\Projects\offer-map
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
python -m offer_map.cli init
python -m offer_map.cli scan
```

**Important:** Delete `offer_map.db` before `init` if upgrading from an older schema.

---

## CLI

```powershell
# Hot list (public)
python -m offer_map.cli hot-list
python -m offer_map.cli hot-refresh
python -m offer_map.cli offers-hot --hot-product-id 3

# User registration
python -m offer_map.cli user-create --email you@example.com --location BR

# Register product + alert (single field)
python -m offer_map.cli product-add --user-id 1 --name "Apple AirPods Pro 2ª geração" --max-price 1700

# Suggestions while typing
python -m offer_map.cli suggestions "airpods"

# Scan all (hot + user products)
python -m offer_map.cli scan
python -m offer_map.cli watch
```

---

## API

All routes are under the `/api` prefix.

### Public (no registration)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/hot-products` | Current top 50 list |
| GET | `/api/hot-products/{id}/offers?location=BR` | Offers for a hot product |
| GET | `/api/products/suggestions?q=airpods` | Autocomplete suggestions |
| POST | `/api/hot-products/refresh` | Refresh monthly hot list |
| POST | `/api/scan` | Refresh all offers |

### Open access (family testing — `OFFER_MAP_OPEN_ACCESS=true`)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/products` | Guest user's products |
| POST | `/api/products` | Register product + optional alert |
| GET | `/api/products/{id}/offers` | Offers for guest product |

### Registered users (when open access is off)

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/users` | Create account |
| GET | `/api/users/{id}/products` | User's products tab |
| POST | `/api/users/{id}/products` | Register product + optional alert |
| GET | `/api/users/{id}/products/{id}/offers` | Offers for user product |

### Register product with alert

```json
POST /users/1/products
{
  "name": "Apple AirPods Pro 2ª geração",
  "alert": {
    "max_price": 1700,
    "currency": "BRL"
  }
}
```

Omit `"alert"` to register without a price notification.

---

## Monthly hot list refresh

- `python -m offer_map.cli hot-refresh` — manual refresh
- `python -m offer_map.cli watch` — auto-refreshes when the calendar month changes
- Demo data: `offer_map/hot_list.py` (`DEMO_TOP_50`)
- Production: replace `fetch_top_searched_products()` with Google Trends / search interest API

---

## UI

### Standalone (recommended — any browser, no Cursor)

```powershell
cd C:\Users\thais\Projects\offer-map
.\run-standalone.bat
```

Open **http://localhost:8080** — website and API on one port.

### Dev mode (two terminals)

Terminal 1 — API + built UI:

```powershell
cd C:\Users\thais\Projects\offer-map
python -m offer_map.serve
```

Terminal 2 — hot reload frontend:

```powershell
cd C:\Users\thais\Projects\offer-map\preview-web
npm.cmd run dev
```

Open **http://localhost:5174** — proxies `/api` to port 8080.

### Inside Cursor

Open the interactive canvas: `C:\Users\thais\.cursor\projects\empty-window\canvases\offer-map-preview.canvas.tsx`

---

## Architecture

```
offer_map/
├── suggestions.py    # Google-style product autocomplete (open web)
├── hot_list.py       # Top 50 data + monthly refresh
├── api.py            # Public hot list + user product endpoints
├── db.py             # HotProduct, UserProduct, Offer, PriceAlert
├── scanner.py        # Scans hot list + user products
└── providers/        # Google search discovery (demo + live)
```
