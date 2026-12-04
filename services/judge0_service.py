
import requests
from requests.exceptions import RequestException, Timeout

from config import Config


BASE_URL = Config.JUDGE0_URL.rstrip("/")


def get_headers():
    headers = {}

    if Config.JUDGE0_API_KEY:
        headers["X-Auth-Token"] = Config.JUDGE0_API_KEY

    return headers


HEADERS = get_headers()


def get_language_id(language_name):
    try:
        response = requests.get(
            f"{BASE_URL}/languages",
            headers=HEADERS,
            timeout=10
        )

        response.raise_for_status()
        languages = response.json()

        if not isinstance(languages, list):
            raise RuntimeError("Invalid language list received from Judge0.")

        for language in languages:
            if language["name"].lower().startswith(language_name.lower()):
                return language["id"]

        raise ValueError(
            f"Language not supported by Judge0: {language_name}"
        )

    except Timeout as error:
        raise RuntimeError(
            "Judge0 language request timed out."
        ) from error

    except RequestException as error:
        raise RuntimeError(
            "Unable to connect to Judge0."
        ) from error

    except ValueError:
        raise

    except (KeyError, TypeError) as error:
        raise RuntimeError(
            "Invalid response received from Judge0."
        ) from error


def submit_code(language_id, source_code, custom_input):
    try:
        response = requests.post(
            f"{BASE_URL}/submissions",
            headers=HEADERS,
            json={
                "language_id": language_id,
                "source_code": source_code,
                "stdin": custom_input
            },
            timeout=15
        )

        response.raise_for_status()
        result = response.json()

        if not isinstance(result, dict) or not result.get("token"):
            raise RuntimeError(
                "Invalid submission response from Judge0."
            )

        return result["token"]

    except Timeout as error:
        raise RuntimeError(
            "Judge0 submission request timed out."
        ) from error

    except RequestException as error:
        raise RuntimeError(
            "Unable to submit code to Judge0."
        ) from error


def get_submission_result(token):
    try:
        response = requests.get(
            f"{BASE_URL}/submissions/{token}",
            headers=HEADERS,
            timeout=10
        )

        response.raise_for_status()
        result = response.json()

        if not isinstance(result, dict):
            raise RuntimeError(
                "Invalid response received from Judge0."
            )

        return result

    except Timeout as error:
        raise RuntimeError(
            "Judge0 result request timed out."
        ) from error

    except RequestException as error:
        raise RuntimeError(
            "Unable to retrieve Judge0 result."
        ) from error
