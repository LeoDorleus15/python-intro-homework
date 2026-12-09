import requests


def main():
    url = "https://api.agify.io/?name=michael"

    response = requests.get(url)
    data = response.json()

    print(f"Name: {data.get('name', 'Unknown')}")
    print(f"Predicted age: {data.get('age', 'Unknown')}")
    print(f"Birthday: {data.get('birthday') or 'Not available'}")


if __name__ == "__main__":
    main()