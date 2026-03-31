# weather.py — Fetches live weather data from OpenWeatherMap API

import requests
import time
import config

# Cache to avoid hitting the API too frequently (5-minute cache)
_cache = {
    "data": None,
    "timestamp": 0
}
CACHE_TTL = 300  # seconds

def get_weather() -> dict:
    """
    Fetch current weather for the configured city.
    Returns cached data if within 5-minute TTL.
    """
    now = time.time()
    if _cache["data"] and (now - _cache["timestamp"]) < CACHE_TTL:
        return _cache["data"]

    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={config.WEATHER_CITY}"
            f"&appid={config.WEATHER_API_KEY}"
            f"&units=metric"
        )
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        result = {
            "city":        data["name"],
            "temp":        data["main"]["temp"],
            "feels_like":  data["main"]["feels_like"],
            "humidity":    data["main"]["humidity"],
            "condition":   data["weather"][0]["description"].title(),
            "icon":        data["weather"][0]["icon"],
            "success":     True
        }
        _cache["data"] = result
        _cache["timestamp"] = now
        print(f"[WEATHER] {result['city']}: {result['temp']}°C, {result['condition']}")
        return result

    except Exception as e:
        print(f"[WEATHER] Error fetching weather: {e}")
        # Return last cached data if available, otherwise return error state
        if _cache["data"]:
            return _cache["data"]
        return {
            "city":      config.WEATHER_CITY,
            "temp":      None,
            "humidity":  None,
            "condition": "Unavailable",
            "icon":      "01d",
            "success":   False,
            "error":     str(e)
        }

def is_hot_outside() -> bool:
    """Return True if outside temperature exceeds the configured threshold."""
    weather = get_weather()
    if weather.get("temp") is None:
        return False
    return weather["temp"] > config.TEMP_THRESHOLD

def invalidate_cache():
    """Force a fresh weather fetch on next call."""
    _cache["data"] = None
    _cache["timestamp"] = 0
