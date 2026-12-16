
from weather import get_weather_by_coordinates

latitude = 11.6643
longitude = 78.1460

print("===== CURRENT WEATHER TEST =====")

try:
    data = get_weather_by_coordinates(latitude, longitude)

    print("Location:", data["name"])
    print("Temperature:", data["main"]["temp"], "°C")
    print("Weather:", data["weather"][0]["description"])
    print("Wind Speed:", data["wind"]["speed"], "m/s")

    print("Rain Data:", data.get("rain", {}))
    print("Snow Data:", data.get("snow", {}))

except Exception as error:
    print("Current weather test failed:", error)
