import requests
from config import Config

url = Config.JUDGE0_URL.rstrip("/") + "/languages"

headers = {}

if Config.JUDGE0_API_KEY:
    headers["X-Auth-Token"] = Config.JUDGE0_API_KEY

try:
    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    languages = response.json()

    print("Judge0 connection successful!")
    print("\nSupported languages:")

    for language in languages:
        name = language["name"]

        if (
            name.startswith("C (")
            or name.startswith("C++")
            or name.startswith("Python")
        ):
            print(
                "ID:", language["id"],
                "| Language:", name
            )

except requests.exceptions.RequestException as error:
    print("Judge0 connection failed.")
    print("Error:", error)