"""Integration #2: public currency-exchange API (no key needed). Called only from Flask."""
import os
import time

import requests

FX_URL = os.environ.get("FX_API_URL", "https://api.frankfurter.dev/v1/latest")
_cache = {}  # (from, to) -> (timestamp, rate)
CACHE_SECONDS = 3600


def get_rate(from_cur, to_cur):
    """Return the exchange rate, or None if the service is unavailable."""
    if from_cur == to_cur:
        return 1.0
    key = (from_cur, to_cur)
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < CACHE_SECONDS:
        return hit[1]
    try:
        resp = requests.get(FX_URL, params={"base": from_cur, "symbols": to_cur}, timeout=5)
        resp.raise_for_status()
        rate = float(resp.json()["rates"][to_cur])
    except (requests.RequestException, KeyError, ValueError, TypeError):
        return None  # caller shows a friendly note instead of crashing
    _cache[key] = (time.time(), rate)
    return rate
