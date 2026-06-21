from offer_map.config import settings
from offer_map.providers.base import DiscoveryProvider
from offer_map.providers.demo_google import DemoGoogleDiscoveryProvider
from offer_map.providers.google_search import GoogleSearchDiscoveryProvider


def get_discovery_provider() -> DiscoveryProvider:
    if settings.discovery_mode.lower() == "google":
        return GoogleSearchDiscoveryProvider()
    return DemoGoogleDiscoveryProvider()
