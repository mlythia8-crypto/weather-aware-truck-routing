
from weather import get_forecast_by_coordinates
from risk import analyze_forecast_risk

# Salem coordinates
latitude = 11.6643
longitude = 78.1460

# Truck load weight in kg
load_weight = 35000

# Get weather forecast
forecast_data = get_forecast_by_coordinates(
    latitude,
    longitude
)

print("===== FORECAST WEATHER RISK ANALYSIS =====")

# Analyze the first five forecast entries
for forecast in forecast_data["list"][:5]:

    risk = analyze_forecast_risk(
        forecast,
        load_weight
    )

    print("\nForecast Time:", forecast["dt_txt"])
    print("Weather:", forecast["weather"][0]["description"])

    print("Wind Risk:", risk["wind_risk"])
    print("Rain Risk:", risk["rain_risk"])
    print("Snow Risk:", risk["snow_risk"])
    print("Overall Risk:", risk["overall_risk"])
