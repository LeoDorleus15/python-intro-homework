import os
import requests

API_URL = "https://api.restcountries.com/countries/v5/region"
API_KEY_ENV = "RESTCOUNTRIES_API_KEY"


def fetch_data(region: str, limit: int = 100) -> list[dict]:
    """Fetch country records for a given region; return [] on error."""
    api_key = os.environ.get(API_KEY_ENV)
    if not api_key:
        print(f"Error: {API_KEY_ENV} environment variable is not set.")
        return []

    url = f"{API_URL}/{region}"
    headers = {"Authorization": f"Bearer {api_key}"}
    params = {
        "response_fields": "names,capitals,population,region,subregion",
        "limit": limit,
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        payload = response.json()
    except requests.exceptions.RequestException as exc:
        print(f"API request failed: {exc}")
        return []
    except ValueError as exc:
        print(f"Failed to parse JSON response: {exc}")
        return []

    objects = payload.get("data", {}).get("objects", [])
    return objects if isinstance(objects, list) else []