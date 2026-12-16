
from datetime import datetime, timezone, timedelta

from weather import get_forecast_by_coordinates


# Salem coordinates
latitude = 11.6643
longitude = 78.1460

print("===== FORECAST TIME DIAGNOSTIC =====")

try:
    forecast_data = get_forecast_by_coordinates(
        latitude,
        longitude
    )

    offset = forecast_data["city"]["timezone"]

    local_timezone = timezone(
        timedelta(seconds=offset)
    )

    print("\nCurrent Local Time:")
    print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    print("\nForecast Timezone Offset:", offset)

    print("\nAvailable Forecast Times:\n")

    for item in forecast_data["list"]:

        utc_time = datetime.fromtimestamp(
            item["dt"],
            timezone.utc
        )

        local_time = utc_time.astimezone(local_timezone)

        print("UTC:", utc_time.strftime("%Y-%m-%d %H:%M"))
        print("Local:", local_time.strftime("%Y-%m-%d %H:%M"))
        print("Weather:", item["weather"][0]["description"])
        print("------------------------------")

except Exception as error:
    print("Forecast test failed:", error)
