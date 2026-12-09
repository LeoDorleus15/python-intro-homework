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

#Processing section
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

#CLI, Display section
VALID_REGIONS = ("Africa", "Americas", "Asia", "Europe", "Oceania")


def display_results(results: list[dict], region: str) -> None:
    """Print formatted country results."""
    if not results:
        print(f"\nNo countries found for '{region}' matching your criteria.")
        return

    print(f"\nCountries in {region} ({len(results)} found):")
    print("-" * 68)
    print(f"{'Country':<25} {'Capital':<20} {'Population':>15}")
    print("-" * 68)
    for row in results:
        print(
            f"{row['name']:<25} {row['capital']:<20} {row['population']:>15,}"
        )


def get_user_inputs() -> tuple[str, int | None] | None:
    """Prompt the user for a region and optional minimum population filter."""
    print("Available regions:", ", ".join(VALID_REGIONS))
    raw_region = input("Enter a region to explore: ").strip()

    matched_region = next(
        (r for r in VALID_REGIONS if r.lower() == raw_region.lower()), None
    )
    if not matched_region:
        print(
            f"Invalid region '{raw_region}'. Please choose from: {', '.join(VALID_REGIONS)}."
        )
        return None

    raw_min_pop = input(
        "Minimum population filter (press Enter to show all): "
    ).strip()
    if not raw_min_pop:
        return matched_region, None

    try:
        min_pop = int(raw_min_pop.replace(",", ""))
        if min_pop < 0:
            print("Population must be 0 or greater.")
            return None
        return matched_region, min_pop
    except ValueError:
        print(f"Invalid number '{raw_min_pop}'. Please enter digits only.")
        return None


def main() -> None:
    user_choice = get_user_inputs()
    if user_choice is None:
        return

    region, min_population = user_choice
    raw_records = fetch_data(region)
    if not raw_records:
        return

    countries = process_data(raw_records, min_population=min_population)
    display_results(countries, region)


if __name__ == "__main__":
    main()