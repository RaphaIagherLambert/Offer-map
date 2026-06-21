# Deploy online — free public URL (recommended for family & friends)

Get a link like **`https://offer-map.onrender.com`** — works from anywhere, no PC, no IP address.

**Cost:** $0 on [Render](https://render.com) free tier.

See **[DEPLOY.md](DEPLOY.md)** for full instructions.

---

# Standalone — local PC only

Run **one command** on your computer. Others on the **same Wi‑Fi** can use your PC IP (not public internet).

## Start

Double-click **`run-standalone.bat`** or run in PowerShell:

```powershell
cd C:\Users\thais\Projects\offer-map
.\run-standalone.bat
```

Or use the PowerShell script directly:

```powershell
cd C:\Users\thais\Projects\offer-map
.\run-standalone.ps1
```

First run installs dependencies and builds the website (may take a few minutes).

## Open in browser

| Who | URL |
|-----|-----|
| **You (same PC)** | http://localhost:8080 |
| **Family on same Wi‑Fi** | http://YOUR-PC-IP:8080 |

### Find your PC IP

```powershell
ipconfig
```

Look for **IPv4** under your Wi‑Fi adapter (e.g. `192.168.1.42`).

Share: `http://192.168.1.42:8080`

## What testers can do (no login)

- Browse **Top 50** hot list
- Click any product → see offers from 5 default stores
- **Register products** in "Meus produtos"
- Set optional **price alerts**
- Click **Atualizar ofertas** to refresh prices

## Windows Firewall

If others cannot connect, allow port **8080**:

1. Windows Security → Firewall → Advanced settings
2. Inbound Rules → New Rule → Port → TCP **8080** → Allow

Or when Windows asks to allow Python, click **Allow**.

## Stop the server

Press **Ctrl + C** in the terminal window.

## Notes

- `OFFER_MAP_OPEN_ACCESS=true` in `.env` — shared guest mode, no accounts
- Data stored locally in `offer_map.db`
- For real Google prices later: set Google API keys in `.env` and `OFFER_MAP_DISCOVERY_MODE=google`
