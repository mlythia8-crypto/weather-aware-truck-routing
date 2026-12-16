
from weather import get_weather_by_coordinates
from risk import analyze_checkpoint_weather

latitude = 11.6643
longitude = 78.1460

load_weight = 35000

data = get_weather_by_coordinates(latitude, longitude)

result = analyze_checkpoint_weather(data, load_weight)

print("===== CHECKPOINT WEATHER RISK =====")

print("Wind Risk:", result["wind_risk"])
print("Rain Risk:", result["rain_risk"])
print("Snow Risk:", result["snow_risk"])

print("Overall Risk:", result["overall_risk"])

print("Weather Values:", result["weather_values"])
