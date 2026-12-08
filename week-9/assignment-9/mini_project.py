import os
import requests


BASE_URL = "https://api.restcountries.com/countries/v5"
PAGE_LIMIT = 100


def extract_capital(country):
    capitals = country.get("capitals")
    if not isinstance(capitals, list) or not capitals:
        return "N/A"
    first_capital = capitals[0]
    if not isinstance(first_capital, dict):
        return "N/A"
    return first_capital.get("name") or "N/A"


def clean_country(raw_country):
    names = raw_country.get("names") if isinstance(raw_country.get("names"), dict) else {}
    population = raw_country.get("population")
    if not isinstance(population, (int, float)):
        population = 0

    return {
        "name": names.get("common") or "N/A",
        "capital": extract_capital(raw_country),
        "region": raw_country.get("region") or "N/A",
        "population": int(population),
    }


def fetch_all_countries(api_key):
    headers = {"Authorization": f"Bearer {api_key}"}
    all_countries = []
    offset = 0
    more = True

    while more:
        params = {
            "response_fields": "names.common,capitals,region,population",
            "limit": PAGE_LIMIT,
            "offset": offset,
        }

        try:
            response = requests.get(BASE_URL, headers=headers, params=params, timeout=15)
            response.raise_for_status()
            payload = response.json()
        except requests.exceptions.RequestException as exc:
            print(f"Error fetching country data: {exc}")
            return None
        except ValueError:
            print("Error: Received invalid JSON from the server.")
            return None

        data = payload.get("data", {})
        objects = data.get("objects", [])
        meta = data.get("meta", {})

        for raw_country in objects:
            if isinstance(raw_country, dict):
                all_countries.append(clean_country(raw_country))

        more = bool(meta.get("more", False))
        offset += PAGE_LIMIT

    return all_countries


def format_country_line(country):
    return (
        f"{country['name']} — Capital: {country['capital']} | "
        f"Region: {country['region']} | Population: {country['population']:,}"
    )


def search_by_name(countries):
    term = input("Search: ").strip().lower()
    if not term:
        print("Please enter a search term.")
        return

    matches = [c for c in countries if term in c["name"].lower()]
    if not matches:
        print(f"No countries found matching '{term}'.")
        return

    for country in matches:
        print(format_country_line(country))


def filter_by_region(countries):
    region_input = input("Region: ").strip().lower()
    if not region_input:
        print("Please enter a region name.")
        return

    matches = [c for c in countries if c["region"].lower() == region_input]
    if not matches:
        print(f"No countries found in region '{region_input}'.")
        return

    sorted_matches = sorted(matches, key=lambda c: c["population"], reverse=True)
    for country in sorted_matches:
        print(format_country_line(country))


def run_menu(countries):
    while True:
        print("\n=== Country Explorer ===")
        print("1. Search by name")
        print("2. Filter by region")
        print("3. Quit")
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            search_by_name(countries)
        elif choice == "2":
            filter_by_region(countries)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


def main():
    api_key = os.environ.get("RESTCOUNTRIES_API_KEY")
    if not api_key:
        print("No API key found. Set RESTCOUNTRIES_API_KEY and try again.")
        return

    countries = fetch_all_countries(api_key)
    if countries is None:
        return

    print(f"Loaded {len(countries)} countries.")
    run_menu(countries)


if __name__ == "__main__":
    main()