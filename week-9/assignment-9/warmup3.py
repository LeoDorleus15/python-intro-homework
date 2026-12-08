import os
import requests


def main():
    api_key = os.environ.get("RESTCOUNTRIES_API_KEY")
    if not api_key:
        print("No API key found. Set RESTCOUNTRIES_API_KEY and try again.")
        return

    url = "https://api.restcountries.com/countries/v5/region/Europe"
    headers = {"Authorization": f"Bearer {api_key}"}
    params = {"response_fields": "names.common,population"}

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()

    countries = response.json()["data"]["objects"]
    for country in countries[:10]:
        name = country.get("names", {}).get("common", "N/A")
        print(name)


if __name__ == "__main__":
    main()