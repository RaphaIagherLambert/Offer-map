# offer-map — standalone preview

Run the UI preview in any browser, outside Cursor.

## Quick start

```powershell
cd C:\Users\thais\Projects\offer-map\preview-web
npm install
npm run dev
```

Open **http://localhost:5174**

## With live API (optional)

Terminal 1 — API:

```powershell
cd C:\Users\thais\Projects\offer-map
.\.venv\Scripts\activate
uvicorn offer_map.api:app --reload
python -m offer_map.cli scan
```

Terminal 2 — preview:

```powershell
cd C:\Users\thais\Projects\offer-map\preview-web
npm run dev
```

When the API is running, the preview shows a green banner and loads real hot-list data + offers.

## Production build

```powershell
npm run build
npm run preview
```

Static files are in `dist/` — deploy to any static host.

## Features mirrored from Cursor canvas

- Top 50 hot list (all products, scrollable, one page)
- Click product → offers from 5 default stores
- Meus produtos tab (requires login in full app)
- Product registration with suggestions
- Visual identity screen
