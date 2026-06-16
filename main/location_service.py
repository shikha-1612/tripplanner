import json
import urllib.error
import urllib.request
from functools import lru_cache
from pathlib import Path

from django.conf import settings

DATA_DIR = Path(__file__).resolve().parent / 'data'
SAMPLE_LOCATION_FILE = DATA_DIR / 'sample_locations.json'

API_BASE_URL = getattr(settings, 'LOCATION_DATA_API_BASE_URL', 'https://api.countrystatecity.in/v1')
API_KEY = getattr(settings, 'LOCATION_DATA_API_KEY', '').strip()


def _load_local_locations():
    try:
        with open(SAMPLE_LOCATION_FILE, encoding='utf-8') as handle:
            return json.load(handle)
    except Exception:
        return {'countries': [], 'states': {}, 'cities': {}}


@lru_cache(maxsize=1)
def _local_locations():
    return _load_local_locations()


def _build_headers():
    headers = {
        'Accept': 'application/json',
    }
    if API_KEY:
        headers['X-CSCAPI-KEY'] = API_KEY
    return headers


def _fetch_json(url):
    request = urllib.request.Request(url, headers=_build_headers())
    with urllib.request.urlopen(request, timeout=15) as response:
        if response.status != 200:
            raise urllib.error.HTTPError(url, response.status, response.reason, response.headers, None)
        return json.loads(response.read().decode('utf-8'))


def get_countries():
    if not API_KEY:
        return [
            {'code': country['iso2'], 'name': country['name']}
            for country in _local_locations().get('countries', [])
        ]

    try:
        countries = _fetch_json(f"{API_BASE_URL}/countries")
        return [{'code': item.get('iso2'), 'name': item.get('name')} for item in countries if item.get('iso2')]
    except Exception:
        return [
            {'code': country['iso2'], 'name': country['name']}
            for country in _local_locations().get('countries', [])
        ]


def get_states(country_code):
    if not country_code:
        return []

    if not API_KEY:
        return [
            {'code': state['iso2'], 'name': state['name']}
            for state in _local_locations().get('states', {}).get(country_code, [])
        ]

    try:
        states = _fetch_json(f"{API_BASE_URL}/countries/{country_code}/states")
        return [{'code': item.get('iso2'), 'name': item.get('name')} for item in states if item.get('iso2')]
    except Exception:
        return [
            {'code': state['iso2'], 'name': state['name']}
            for state in _local_locations().get('states', {}).get(country_code, [])
        ]


def get_cities(country_code, state_code):
    if not country_code or not state_code:
        return []

    if not API_KEY:
        return _local_locations().get('cities', {}).get(country_code, {}).get(state_code, [])

    try:
        cities = _fetch_json(f"{API_BASE_URL}/countries/{country_code}/states/{state_code}/cities")
        return [{'name': item.get('name')} for item in cities if item.get('name')]
    except Exception:
        return _local_locations().get('cities', {}).get(country_code, {}).get(state_code, [])
