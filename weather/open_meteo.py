import math
from datetime import UTC, datetime

import requests


FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class WeatherUnavailable(Exception):
    pass


def current_temperature(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m",
        "temperature_unit": "celsius",
        "timezone": "GMT",
    }
    try:
        response = requests.get(FORECAST_URL, params=params, timeout=8)
        response.raise_for_status()
        current = response.json()["current"]
        temperature = float(current["temperature_2m"])
        if not math.isfinite(temperature):
            raise ValueError("Non-finite temperature")
        observed_at = datetime.fromisoformat(current["time"]).replace(tzinfo=UTC)
    except (requests.RequestException, KeyError, TypeError, ValueError) as error:
        raise WeatherUnavailable("Current weather is unavailable. Please try again.") from error
    return temperature, observed_at
