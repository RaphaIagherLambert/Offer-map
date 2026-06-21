# Deploy online — free public URL for family & friends

Get a link like **`https://offer-map.onrender.com`** that works from anywhere — no PC IP, no VPN, no Cursor.

**Cost:** $0 on [Render](https://render.com) free tier.

**Trade-offs (free tier):**
- App **sleeps after ~15 minutes** without visitors; first visit after sleep takes **30–60 seconds** to wake up
- Product data is **not permanent** — may reset when Render redeploys (OK for testing)
- Fine for family & friends testing

---

## Step 1 — Put the code on GitHub

If you don't have a repo yet:

```powershell
cd C:\Users\thais\Projects\offer-map
git init
git add .
git commit -m "offer-map: open access for family testing"
```

Create a **new empty repo** on GitHub (e.g. `offer-map`), then:

```powershell
git remote add origin https://github.com/YOUR_USERNAME/offer-map.git
git branch -M main
git push -u origin main
```

---

## Step 2 — Deploy on Render (free)

1. Open **[render.com](https://render.com)** and sign up (GitHub login is easiest).
2. Click **New +** → **Blueprint**.
3. Connect your GitHub account and select the **`offer-map`** repository.
4. Render reads `render.yaml` automatically. Click **Apply**.
5. Wait ~5–10 minutes for the first build.

When it's green, your URL is:

```text
https://offer-map.onrender.com
```

(Or the name you chose in Render — shown on the service dashboard.)

Share that link with family and friends. **No registration required** (`OFFER_MAP_OPEN_ACCESS=true`).

---

## Step 3 — Verify

Open in browser:

- `https://YOUR-APP.onrender.com` — website
- `https://YOUR-APP.onrender.com/api/health` — should return `{"status":"ok",...}`

---

## Optional: Google prices (later)

In Render → your service → **Environment**:

| Variable | Value |
|----------|--------|
| `OFFER_MAP_GOOGLE_API_KEY` | your key |
| `OFFER_MAP_GOOGLE_CSE_ID` | your search engine ID |
| `OFFER_MAP_DISCOVERY_MODE` | `google` |

---

## Updates

Push to GitHub `main` — Render redeploys automatically:

```powershell
git add .
git commit -m "update"
git push
```

---

## Alternative free hosts

| Host | URL example | Notes |
|------|-------------|--------|
| **Render** (recommended) | `*.onrender.com` | Easiest with included `render.yaml` |
| **Fly.io** | `*.fly.dev` | Run `fly launch` after installing [flyctl](https://fly.io/docs/hands-on/install-flyctl/) |
| **Koyeb** | `*.koyeb.app` | Connect GitHub, use the same `Dockerfile` |

---

## Local testing only

To run on your PC (not public), see [STANDALONE.md](STANDALONE.md).
