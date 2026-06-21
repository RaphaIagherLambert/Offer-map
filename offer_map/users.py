import json

from offer_map.marketplaces import DEFAULT_MARKETPLACE_IDS, validate_marketplace_ids


def parse_user_marketplaces(raw: str | None) -> list[str]:
    if not raw:
        return DEFAULT_MARKETPLACE_IDS.copy()
    parsed = json.loads(raw)
    if not isinstance(parsed, list):
        raise ValueError("Stored marketplace preferences must be a JSON list")
    return parsed


def serialize_user_marketplaces(marketplace_ids: list[str] | None) -> str:
    if marketplace_ids is None:
        validated = DEFAULT_MARKETPLACE_IDS.copy()
    else:
        validated = validate_marketplace_ids(marketplace_ids)
    return json.dumps(validated)
