from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="OFFER_MAP_")

    database_url: str = "sqlite:///./offer_map.db"
    scan_interval_minutes: int = 30
    notification_backend: str = "console"  # console | log

    # Google Custom Search JSON API (discovery only — not marketplace APIs).
    # Free tier: 100 queries/day. https://developers.google.com/custom-search
    google_api_key: str = ""
    google_cse_id: str = ""
    google_results_per_query: int = 10

    # demo = simulated Google results; google = live Custom Search API
    discovery_mode: str = "demo"

    # Hot list is refreshed automatically when the calendar month changes.
    hot_list_size: int = 50

    # Family/friends testing: no login — products use a shared guest account.
    open_access: bool = True

    # Standalone / cloud server
    host: str = "0.0.0.0"
    port: int = 8080


settings = Settings()
