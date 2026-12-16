
from weather import get_forecast_by_coordinates

# Salem coordinates
latitude = 11.6643
longitude = 78.1460

forecast_data = get_forecast_by_coordinates(
    latitude,
    longitude
)

print("===== WEATHER FORECAST TEST =====")

print("City:", forecast_data["city"]["name"])

for forecast in forecast_data["list"][:5]:

    print("\nForecast Time:", forecast["dt_txt"])

    print("Temperature:",
          forecast["main"]["temp"], "°C")

    print("Weather:",
          forecast["weather"][0]["description"])

    print("Wind Speed:",
          forecast.get("wind", {}).get("speed", 0), "m/s")

    print("Rain:",
          forecast.get("rain", {}).get("3h", 0), "mm")

    print("Snow:",
          forecast.get("snow", {}).get("3h", 0), "mm")
