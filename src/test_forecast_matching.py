
from weather import get_forecast_by_coordinates
from datetime import datetime, timedelta, timezone

# Salem coordinates
latitude = 11.6643
longitude = 78.1460

# Get forecast data
forecast_data = get_forecast_by_coordinates(
    latitude,
    longitude
)

# Departure time
departure_time = datetime.now()

# Checkpoint arrival times in minutes
checkpoint_times = [0, 23.26, 46.57, 69.74, 93.01, 116.26]

# Convert forecast timestamps into local time
timezone_offset = forecast_data["city"]["timezone"]

forecast_entries = []

for item in forecast_data["list"]:

    forecast_time = datetime.fromtimestamp(
        item["dt"], timezone.utc
    ).astimezone(
        timezone(timedelta(seconds=timezone_offset))
    ).replace(tzinfo=None)

    forecast_entries.append((forecast_time, item))

print("===== CHECKPOINT WEATHER FORECAST =====")

for i, minutes in enumerate(checkpoint_times):

    arrival_time = departure_time + timedelta(minutes=minutes)

    # Find nearest forecast
    nearest_forecast = min(
        forecast_entries,
        key=lambda entry: abs(entry[0] - arrival_time)
    )

    forecast_time, weather = nearest_forecast

    print(f"\nCheckpoint {i + 1}")
    print("Arrival Time:", arrival_time.strftime("%Y-%m-%d %H:%M"))
    print("Matched Forecast:", forecast_time.strftime("%Y-%m-%d %H:%M"))
    print("Temperature:", weather["main"]["temp"], "°C")
    print("Weather:", weather["weather"][0]["description"])
    print("Wind Speed:", weather.get("wind", {}).get("speed", 0), "m/s")
    print("Rain:", weather.get("rain", {}).get("3h", 0), "mm")
    print("Snow:", weather.get("snow", {}).get("3h", 0), "mm")
