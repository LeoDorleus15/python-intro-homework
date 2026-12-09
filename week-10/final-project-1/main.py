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

def process_data(
    records: list[dict], min_population: int | None = None
) -> list[dict]:
    """Transform raw country objects into clean dicts and optionally filter by population."""
    cleaned: list[dict] = []

    for country in records:
        if not isinstance(country, dict):
            continue

        names = country.get("names")
        name = names.get("common") if isinstance(names, dict) else None
        name = name or "Unknown"

        capitals = country.get("capitals")
        if isinstance(capitals, list) and capitals and isinstance(capitals[0], dict):
            capital = capitals[0].get("name") or "N/A"
        else:
            capital = "N/A"

        subregion = country.get("subregion") or "N/A"

        population = country.get("population")
        if not isinstance(population, int) or isinstance(population, bool):
            population = 0

        if min_population is not None and population < min_population:
            continue

        cleaned.append(
            {
                "name": name,
                "capital": capital,
                "subregion": subregion,
                "population": population,
            }
        )

    cleaned.sort(key=lambda item: item["population"], reverse=True)
    return cleaned