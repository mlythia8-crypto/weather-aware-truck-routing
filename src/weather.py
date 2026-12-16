
import requests
import os


def get_weather(city):
    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        raise ValueError("Weather API key is missing")

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    return response.json()


def get_weather_by_coordinates(latitude, longitude):

    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        raise ValueError("Weather API key is missing")

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "lat": latitude,
        "lon": longitude,
        "appid": api_key,
        "units": "metric"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    return response.json()


def get_forecast_by_coordinates(latitude, longitude):

    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        raise ValueError("Weather API key is missing")

    url = "https://api.openweathermap.org/data/2.5/forecast"

    params = {
        "lat": latitude,
        "lon": longitude,
        "appid": api_key,
        "units": "metric"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    return response.json()
