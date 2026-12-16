import csv
import os
from datetime import datetime

import requests

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
API_URL = "https://api.restcountries.com/countries/v5/region"
API_KEY_ENV = "RESTCOUNTRIES_API_KEY"
VALID_REGIONS = ("Africa", "Americas", "Asia", "Europe", "Oceania")
CSV_FIELDS = ["name", "capital", "subregion", "region", "population"]


# ---------------------------------------------------------------------------
# Fetching
# ---------------------------------------------------------------------------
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
    except requests.exceptions.JSONDecodeError as exc:
        print(f"Failed to parse JSON response: {exc}")
        return []
    except requests.exceptions.RequestException as exc:
        print(f"API request failed: {exc}")
        return []

    objects = payload.get("data", {}).get("objects", [])
    return objects if isinstance(objects, list) else []


# ---------------------------------------------------------------------------
# Cleaning and processing
# ---------------------------------------------------------------------------
def coerce_population(value) -> int | None:
    """Convert a population value to a non-negative int, or None if not convertible."""
    if isinstance(value, bool):
        return None
    try:
        if isinstance(value, str):
            number = int(value.replace(",", "").strip())
        else:
            number = int(value)
    except (ValueError, TypeError):
        return None
    return number if number >= 0 else None


def is_valid(record: dict) -> bool:
    """Return True if the cleaned record has the minimum required fields."""
    return bool(record.get("name")) and record.get("population") is not None


def clean_data(records: list[dict], region: str) -> list[dict]:
    """
    Clean raw API records into dicts ready for CSV export.
    Keeps only the fields in CSV_FIELDS, normalizes population to int,
    fills missing capital/subregion with "N/A", and skips records without
    a name or a valid population. Does not modify the original records.
    """
    normalized = []
    for record in records:
        if not isinstance(record, dict):
            continue

        names = record.get("names")
        name = names.get("common") if isinstance(names, dict) else None
        name = name.strip() if isinstance(name, str) else None

        capitals = record.get("capitals")
        capital = "N/A"
        if isinstance(capitals, list) and capitals and isinstance(capitals[0], dict):
            capital = capitals[0].get("name") or "N/A"

        normalized.append(
            {
                "name": name,
                "capital": capital,
                "subregion": record.get("subregion") or "N/A",
                "region": region,
                "population": coerce_population(record.get("population")),
            }
        )

    return [r for r in normalized if is_valid(r)]


def filter_and_sort(
    records: list[dict], min_population: int | None = None
) -> list[dict]:
    """Apply the optional population filter and sort largest to smallest."""
    if min_population is not None:
        records = [r for r in records if r["population"] >= min_population]
    return sorted(records, key=lambda r: r["population"], reverse=True)


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------
def build_export_path(region: str, output_dir: str = "exports") -> str:
    """Return a timestamped CSV path, creating the output folder if needed."""
    os.makedirs(output_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(output_dir, f"{region.lower()}_countries_{stamp}.csv")


def export_to_csv(records: list[dict], filename: str) -> bool:
    """Export a list of dicts to a CSV file. Returns True on success."""
    if not records:
        print("No records to export.")
        return False

    try:
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()
            writer.writerows(records)
    except OSError as exc:
        print(f"Could not write CSV: {exc}")
        return False

    print(f"Exported {len(records)} records to {filename}.")
    return True


# ---------------------------------------------------------------------------
# CLI and display
# ---------------------------------------------------------------------------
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
        print(f"{row['name']:<25} {row['capital']:<20} {row['population']:>15,}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> None:
    user_choice = get_user_inputs()
    if user_choice is None:
        return

    region, min_population = user_choice
    raw_records = fetch_data(region)
    if not raw_records:
        return

    cleaned = clean_data(raw_records, region)
    skipped = len(raw_records) - len(cleaned)
    countries = filter_and_sort(cleaned, min_population)

    display_results(countries, region)
    if skipped:
        print(f"\n{skipped} invalid record(s) were skipped during cleaning.")

    if countries and input("\nExport to CSV? (y/n): ").strip().lower() == "y":
        export_to_csv(countries, build_export_path(region))


if __name__ == "__main__":
    main()