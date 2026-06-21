"""Start the standalone offer-map server (UI + API)."""

import os

import uvicorn

from offer_map.config import settings


def main() -> None:
    # Render, Fly.io, Railway, etc. inject PORT without our env prefix.
    port = int(os.environ.get("PORT", str(settings.port)))
    uvicorn.run(
        "offer_map.api:app",
        host=settings.host,
        port=port,
        reload=False,
    )


if __name__ == "__main__":
    main()
