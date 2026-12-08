import requests


def fetch_with_error_handling(url):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            print(f"Error: Request failed with status code {response.status_code}.")
            return None
        return response.json()
    except requests.exceptions.RequestException:
        print("Error: Could not reach the server. Check your connection and try again.")
        return None


def main():
    test_url = "https://thisurldoesnotexist.example.com"
    result = fetch_with_error_handling(test_url)
    if result is not None:
        print(result)


if __name__ == "__main__":
    main()