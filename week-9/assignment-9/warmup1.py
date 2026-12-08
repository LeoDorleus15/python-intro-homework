import requests


def main():
    url = "https://api.agify.io/?name=michael"

    response = requests.get(url, params=params)
    print(f"Status code: {response.status_code}")
    print(f"Response: {response.json()}")


if __name__ == "__main__":
    main()