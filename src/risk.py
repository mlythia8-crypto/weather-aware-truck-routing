
def classify_wind(wind_mph, load_weight):
    if wind_mph >= 55:
        return "NO TRAVEL"
    elif wind_mph >= 45:
        if load_weight > 30000:
            return "NO TRAVEL"
        return "SEVERE"
    elif wind_mph >= 35:
        if load_weight > 40000:
            return "SEVERE"
        return "HIGH"
    elif wind_mph >= 25:
        return "MODERATE"
    return "LOW"


def classify_rain(rain_inches_per_hour):
    if rain_inches_per_hour > 1.00:
        return "NO TRAVEL"
    elif rain_inches_per_hour >= 0.50:
        return "SEVERE"
    elif rain_inches_per_hour >= 0.25:
        return "HIGH"
    elif rain_inches_per_hour >= 0.10:
        return "MODERATE"
    return "LOW"


def classify_snow(snow_inches_per_hour):
    if snow_inches_per_hour > 3.00:
        return "NO TRAVEL"
    elif snow_inches_per_hour >= 2.00:
        return "SEVERE"
    elif snow_inches_per_hour >= 1.00:
        return "HIGH"
    elif snow_inches_per_hour >= 0.50:
        return "MODERATE"
    return "LOW"


def calculate_checkpoint_risk(wind_risk, rain_risk, snow_risk):

    risk_levels = {
        "LOW": 1,
        "MODERATE": 2,
        "HIGH": 3,
        "SEVERE": 4,
        "NO TRAVEL": 5
    }

    risks = [wind_risk, rain_risk, snow_risk]

    return max(risks, key=lambda risk: risk_levels[risk])


def analyze_weather_values(
    wind_mps,
    rain_mm_per_hour,
    snow_mm_per_hour,
    load_weight
):

    # Convert weather units
    wind_mph = wind_mps * 2.23694
    rain_inches = rain_mm_per_hour / 25.4
    snow_inches = snow_mm_per_hour / 25.4

    converted = {
        "wind_mph": wind_mph,
        "rain_inches_per_hour": rain_inches,
        "snow_inches_per_hour": snow_inches
    }

    # Classify each weather condition
    wind_risk = classify_wind(wind_mph, load_weight)
    rain_risk = classify_rain(rain_inches)
    snow_risk = classify_snow(snow_inches)

    # Find overall checkpoint risk
    overall_risk = calculate_checkpoint_risk(
        wind_risk,
        rain_risk,
        snow_risk
    )

    return {
        "wind_risk": wind_risk,
        "rain_risk": rain_risk,
        "snow_risk": snow_risk,
        "overall_risk": overall_risk,
        "weather_values": converted
    }


def analyze_current_weather_risk(weather_data, load_weight):

    wind_mps = weather_data.get("wind", {}).get("speed", 0)
    rain_mm = weather_data.get("rain", {}).get("1h", 0)
    snow_mm = weather_data.get("snow", {}).get("1h", 0)

    return analyze_weather_values(
        wind_mps,
        rain_mm,
        snow_mm,
        load_weight
    )


def analyze_checkpoint_weather(weather_data, load_weight):

    return analyze_current_weather_risk(
        weather_data,
        load_weight
    )


def analyze_forecast_risk(forecast, load_weight):

    wind_mps = forecast.get("wind", {}).get("speed", 0)

    # OpenWeather forecast rain and snow are 3-hour totals.
    rain_mm_per_hour = forecast.get("rain", {}).get("3h", 0) / 3
    snow_mm_per_hour = forecast.get("snow", {}).get("3h", 0) / 3

    return analyze_weather_values(
        wind_mps,
        rain_mm_per_hour,
        snow_mm_per_hour,
        load_weight
    )
