from datetime import date
import json
import os
import requests
from config import SEARCHAPI_KEY

_CACHE_FILE = os.path.join(os.path.dirname(__file__), "airport_code_cache.json")

def _load_cache():
    if os.path.exists(_CACHE_FILE):
        with open(_CACHE_FILE) as f:
            return json.load(f)
    return {}

def _save_cache(cache):
    with open(_CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)


AIRPORT_CODE_CACHE = _load_cache()


def get_airport_code(city, country):
    name = f"{city}, {country}".strip().lower()

    if name in AIRPORT_CODE_CACHE:
        return AIRPORT_CODE_CACHE[name]

    try:
        response = requests.get(
            "https://www.searchapi.io/api/v1/search",
            params={
                "engine": "google_flights_location_search",
                "q": name,
                "api_key": SEARCHAPI_KEY
            }
        )

        data = response.json()

        for location in data.get("locations", []):
            airports = location.get("airports", [])
            if airports:
                code = airports[0]["airport_code"]
                AIRPORT_CODE_CACHE[name] = code
                _save_cache(AIRPORT_CODE_CACHE)
                return code # 3 letter airport code

        AIRPORT_CODE_CACHE[name] = None
        _save_cache(AIRPORT_CODE_CACHE)
        return None

    except requests.exceptions.RequestException as e:
        print(f"API error looking up airport code for {name}: {e}")
        return None
    

def get_currency_code(currecy_name):
    # Implement a mapping of currency names to codes, or use an API to get this information
    pass