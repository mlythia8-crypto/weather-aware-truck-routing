
from datetime import datetime, timedelta, timezone

from osrm_routing import get_real_road_route
from route_checkpoints import generate_checkpoints

from weather import (
    get_weather_by_coordinates,
    get_forecast_by_coordinates
)

from risk import (
    analyze_current_weather_risk,
    analyze_forecast_risk
)

from map_visualization import create_route_map


RISK_SCORES = {
    "LOW": 1,
    "MODERATE": 2,
    "HIGH": 3,
    "SEVERE": 4,
    "NO TRAVEL": 5
}

MAX_FORECAST_GAP_MINUTES = 90
KM_TO_MILES = 0.621371
FORECAST_HOURS = 48


# ==========================================
# DRIVER INPUTS
# ==========================================

def get_valid_coordinate(prompt, minimum, maximum):

    while True:
        try:
            value = float(input(prompt))

            if minimum <= value <= maximum:
                return value

            print(f"Enter a value between {minimum} and {maximum}.")

        except ValueError:
            print("Invalid input. Please enter a number.")


def get_driver_inputs():

    print("\n===== TRUCK JOURNEY DETAILS =====")

    print("\nEnter origin coordinates:")

    start_lat = get_valid_coordinate(
        "Origin latitude: ", -90, 90
    )

    start_lon = get_valid_coordinate(
        "Origin longitude: ", -180, 180
    )

    print("\nEnter destination coordinates:")

    end_lat = get_valid_coordinate(
        "Destination latitude: ", -90, 90
    )

    end_lon = get_valid_coordinate(
        "Destination longitude: ", -180, 180
    )

    while True:
        try:
            load_weight = float(
                input("\nEnter truck load weight (lbs): ")
            )

            if load_weight > 0:
                break

            print("Load weight must be greater than zero.")

        except ValueError:
            print("Invalid input. Enter a number.")

    return (
        start_lat,
        start_lon,
        end_lat,
        end_lon,
        load_weight
    )


# ==========================================
# ROUTE METRICS
# ==========================================

def calculate_route_metrics(checkpoints):

    severe_miles = 0
    high_miles = 0
    no_travel_miles = 0
    unanalyzed_miles = 0

    weighted_risk_total = 0
    analyzed_miles = 0

    for index in range(len(checkpoints) - 1):

        current_point = checkpoints[index]
        next_point = checkpoints[index + 1]

        segment_km = (
            next_point["distance_km"]
            - current_point["distance_km"]
        )

        segment_miles = max(
            0,
            segment_km * KM_TO_MILES
        )

        risk = current_point.get(
            "overall_risk",
            "NOT ANALYZED"
        )

        if risk == "NOT ANALYZED":
            unanalyzed_miles += segment_miles
            continue

        analyzed_miles += segment_miles

        weighted_risk_total += (
            RISK_SCORES[risk] * segment_miles
        )

        if risk in ("SEVERE", "NO TRAVEL"):
            severe_miles += segment_miles

        if risk == "HIGH":
            high_miles += segment_miles

        if risk == "NO TRAVEL":
            no_travel_miles += segment_miles

    average_risk = (
        round(weighted_risk_total / analyzed_miles, 2)
        if analyzed_miles > 0
        else None
    )

    return {
        "severe_miles": round(severe_miles, 2),
        "high_miles": round(high_miles, 2),
        "no_travel_miles": round(no_travel_miles, 2),
        "unanalyzed_miles": round(unanalyzed_miles, 2),
        "analyzed_miles": round(analyzed_miles, 2),
        "average_risk": average_risk
    }


# ==========================================
# 48-HOUR FORECAST TIMELINE
# ==========================================

def build_forecast_timeline(
    forecast_data,
    departure_time,
    load_weight
):

    timeline = []

    timezone_offset = forecast_data["city"]["timezone"]

    for item in forecast_data.get("list", []):

        forecast_time = datetime.fromtimestamp(
            item["dt"],
            timezone.utc
        ).astimezone(
            timezone(
                timedelta(seconds=timezone_offset)
            )
        ).replace(tzinfo=None)

        hours_from_departure = (
            forecast_time - departure_time
        ).total_seconds() / 3600

        if not (0 <= hours_from_departure <= FORECAST_HOURS):
            continue

        risk = analyze_forecast_risk(
            item,
            load_weight
        )

        weather_values = risk["weather_values"]

        timeline.append({

            "forecast_time": forecast_time.isoformat(
                timespec="minutes"
            ),

            "hours_from_departure": round(
                hours_from_departure, 2
            ),

            "temperature": item.get(
                "main", {}
            ).get("temp"),

            "weather_description": (
                item.get("weather", [{}])[0].get(
                    "description", "Unknown"
                )
            ),

            "wind_speed_mph": round(
                weather_values["wind_mph"], 2
            ),

            "rain_inches_per_hour": round(
                weather_values["rain_inches_per_hour"], 4
            ),

            "snow_inches_per_hour": round(
                weather_values["snow_inches_per_hour"], 4
            ),

            "wind_risk": risk["wind_risk"],
            "rain_risk": risk["rain_risk"],
            "snow_risk": risk["snow_risk"],
            "overall_risk": risk["overall_risk"]
        })

    timeline.sort(
        key=lambda entry: entry["hours_from_departure"]
    )

    return timeline


# ==========================================
# WEATHER ANALYSIS FOR EACH ROUTE
# ==========================================

def check_route_weather(
    route,
    load_weight,
    departure_time,
    interval_miles
):

    coordinates = route["coordinates"]
    total_distance = route["distance_km"]
    total_duration = route["duration_minutes"]

    print("\nDEBUG route distance:", total_distance)
    print("DEBUG coordinate count:", len(coordinates))
    print("DEBUG interval:", interval_miles)

    checkpoints = generate_checkpoints(
        coordinates,
        interval_miles=interval_miles,
        total_route_distance_km=total_distance
    )

    risk_summary = {
        "LOW": 0,
        "MODERATE": 0,
        "HIGH": 0,
        "SEVERE": 0,
        "NO TRAVEL": 0,
        "NOT ANALYZED": 0
    }

    print("\nRoute", route["route_number"])
    print("Via:", route.get("via", "Not specified"))
    print("Distance:", total_distance, "km")
    print("Duration:", total_duration, "minutes")
    print("Checkpoint Interval:", interval_miles, "miles")
    print("Total Checkpoints:", len(checkpoints))

    # Cache identical coordinate requests within this route.
    forecast_cache = {}

    for index, point in enumerate(checkpoints, start=1):

        point["overall_risk"] = "NOT ANALYZED"
        point["forecast"] = []

        arrival_minutes = (
            point["distance_km"] / total_distance
        ) * total_duration if total_distance > 0 else 0

        arrival_time = departure_time + timedelta(
            minutes=arrival_minutes
        )

        print("\n------------------------------")
        print("Checkpoint:", index)
        print("Distance:", point["distance_km"], "km")
        print(
            "Estimated Arrival:",
            arrival_time.strftime("%Y-%m-%d %H:%M")
        )

        # Current weather at the first checkpoint.
        if index == 1:

            try:

                weather_data = get_weather_by_coordinates(
                    point["latitude"],
                    point["longitude"]
                )

                risk = analyze_current_weather_risk(
                    weather_data,
                    load_weight
                )

                point["overall_risk"] = risk["overall_risk"]

                print("Weather Source: Current Weather API")

                print(
                    "Weather:",
                    weather_data["weather"][0]["description"]
                )

                print(
                    "Temperature:",
                    weather_data["main"]["temp"],
                    "°C"
                )

                print("Overall Risk:", risk["overall_risk"])

            except Exception as error:

                print("Current weather check failed:", error)

        # Forecast request.
        try:

            cache_key = (
                round(point["latitude"], 3),
                round(point["longitude"], 3)
            )

            if cache_key not in forecast_cache:

                forecast_cache[cache_key] = (
                    get_forecast_by_coordinates(
                        point["latitude"],
                        point["longitude"]
                    )
                )

            forecast_data = forecast_cache[cache_key]

            point["forecast"] = build_forecast_timeline(
                forecast_data,
                departure_time,
                load_weight
            )

            print(
                "48-hour forecast records:",
                len(point["forecast"])
            )

            timezone_offset = forecast_data["city"]["timezone"]

            forecast_entries = []

            for item in forecast_data.get("list", []):

                forecast_time = datetime.fromtimestamp(
                    item["dt"],
                    timezone.utc
                ).astimezone(
                    timezone(
                        timedelta(seconds=timezone_offset)
                    )
                ).replace(tzinfo=None)

                forecast_entries.append(
                    (forecast_time, item)
                )

            if not forecast_entries:
                raise ValueError("No forecast entries available.")

            matched_time, matched_forecast = min(
                forecast_entries,
                key=lambda entry: abs(
                    (entry[0] - arrival_time).total_seconds()
                )
            )

            time_difference = abs(
                (matched_time - arrival_time).total_seconds()
            ) / 60

            print("Matched Forecast Time:", matched_time)

            print(
                "Forecast Time Difference:",
                round(time_difference, 2),
                "minutes"
            )

            if time_difference <= MAX_FORECAST_GAP_MINUTES:

                risk = analyze_forecast_risk(
                    matched_forecast,
                    load_weight
                )

                # Preserve current weather at first checkpoint.
                # Use forecast risk if current weather was unavailable.
                if index != 1 or point["overall_risk"] == "NOT ANALYZED":
                    point["overall_risk"] = risk["overall_risk"]

                print(
                    "Forecast Overall Risk:",
                    risk["overall_risk"]
                )

            else:

                print(
                    "Warning: Forecast is too far from arrival time."
                )

        except Exception as error:

            print("Forecast check failed:", error)

        risk_summary[point["overall_risk"]] += 1

    # Calculate coverage.
    analyzed_checkpoints = [
        point for point in checkpoints
        if point["overall_risk"] != "NOT ANALYZED"
    ]

    analyzed_count = len(analyzed_checkpoints)
    total_checkpoints = len(checkpoints)

    if analyzed_count > 0:

        risk_score = sum(
            RISK_SCORES[point["overall_risk"]]
            for point in analyzed_checkpoints
        ) / analyzed_count

        risk_score = round(risk_score, 2)

    else:

        risk_score = None

    coverage_percentage = round(
        (analyzed_count / total_checkpoints) * 100,
        2
    ) if total_checkpoints > 0 else 0

    route_metrics = calculate_route_metrics(checkpoints)

    return {
        "route": route,
        "checkpoints": checkpoints,
        "risk_summary": risk_summary,
        "risk_score": risk_score,
        "analyzed_count": analyzed_count,
        "total_checkpoints": total_checkpoints,
        "coverage_percentage": coverage_percentage,
        "route_metrics": route_metrics
    }


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print("===== WEATHER-AWARE TRUCK ROUTING SYSTEM =====")

    (
        start_lat,
        start_lon,
        end_lat,
        end_lon,
        load_weight
    ) = get_driver_inputs()

    print("\nTruck Load Weight:", load_weight, "lbs")

    print("\nSelect checkpoint interval:")
    print("1. 10 miles")
    print("2. 25 miles")
    print("3. 50 miles")

    interval_choices = {
        "1": 10,
        "2": 25,
        "3": 50
    }

    while True:

        choice = input(
            "Enter your choice (1, 2, or 3): "
        ).strip()

        if choice in interval_choices:

            interval_miles = interval_choices[choice]
            break

        print("Invalid choice. Please enter 1, 2, or 3.")

    print(
        "Selected Checkpoint Interval:",
        interval_miles,
        "miles"
    )

    # Find alternative routes.
    print("\n1. FINDING ALTERNATIVE ROAD ROUTES")

    try:

        routes = get_real_road_route(
            start_lat,
            start_lon,
            end_lat,
            end_lon
        )

    except Exception as error:

        print("Route finding failed:", error)
        return

    if not routes:

        print("No routes available.")
        return

    print("Routes Found:", len(routes))

    departure_time = datetime.now()

    # Analyze weather.
    print("\n2. CHECKING WEATHER FOR EACH ROUTE")

    route_results = []

    for route in routes:

        try:

            result = check_route_weather(
                route,
                load_weight,
                departure_time,
                interval_miles
            )

            route_results.append(result)

        except Exception as error:

            print(
                "Route",
                route["route_number"],
                "analysis failed:",
                error
            )

    if not route_results:

        print("No routes could be analyzed.")
        return

    # Route comparison.
    print("\n===== ROUTE COMPARISON =====")

    for result in route_results:

        route = result["route"]
        metrics = result["route_metrics"]

        print("\nRoute", route["route_number"])
        print("Via:", route.get("via", "Not specified"))
        print("Distance:", route["distance_km"], "km")
        print("Duration:", route["duration_minutes"], "minutes")

        print(
            "Average Checkpoint Risk Score:",
            result["risk_score"]
        )

        print(
            "Weather Coverage:",
            result["coverage_percentage"],
            "%"
        )

        print("Severe Miles:", metrics["severe_miles"])
        print("High Miles:", metrics["high_miles"])
        print("NO TRAVEL Miles:", metrics["no_travel_miles"])
        print("Unanalyzed Miles:", metrics["unanalyzed_miles"])

        print(
            "Distance with Analyzed Weather:",
            metrics["analyzed_miles"]
        )

        print(
            "Distance-Weighted Average Risk:",
            metrics["average_risk"]
        )

        print("Risk Summary:", result["risk_summary"])

    # Recommendation.
    print("\n===== ROUTE RECOMMENDATION =====")

    comparable_results = [
        result for result in route_results
        if result["route_metrics"]["average_risk"] is not None
    ]

    if comparable_results:

        recommended = min(
            comparable_results,
            key=lambda result: (
                result["route_metrics"]["severe_miles"],
                result["route_metrics"]["high_miles"],
                result["route_metrics"]["average_risk"],
                result["route"]["duration_minutes"]
            )
        )

        all_routes_analyzed = all(
            result["coverage_percentage"] == 100
            and result["route_metrics"]["unanalyzed_miles"] == 0
            for result in route_results
        )

        if all_routes_analyzed:

            print("Recommendation Type: WEATHER-BASED")

        else:

            print("Recommendation Type: PROVISIONAL")

            print(
                "Some route checkpoints have unavailable weather data."
            )

    else:

        recommended = min(
            route_results,
            key=lambda result: result["route"]["duration_minutes"]
        )

        print("Recommendation Type: PROVISIONAL")
        print("No route has sufficient analyzed weather data.")
        print("Shortest travel time selected.")

    selected_route = recommended["route"]
    selected_checkpoints = recommended["checkpoints"]
    selected_metrics = recommended["route_metrics"]

    print("\nSelected Route:", selected_route["route_number"])
    print("Via:", selected_route.get("via", "Not specified"))
    print("Distance:", selected_route["distance_km"], "km")
    print("Duration:", selected_route["duration_minutes"], "minutes")

    print("Severe Miles:", selected_metrics["severe_miles"])
    print("High Miles:", selected_metrics["high_miles"])
    print("NO TRAVEL Miles:", selected_metrics["no_travel_miles"])

    print(
        "Unanalyzed Miles:",
        selected_metrics["unanalyzed_miles"]
    )

    print(
        "Distance-Weighted Average Risk:",
        selected_metrics["average_risk"]
    )

    print(
        "Weather Coverage:",
        recommended["coverage_percentage"],
        "%"
    )

    # Generate map.
    print("\n===== GENERATING SELECTED ROUTE MAP =====")

    try:

        create_route_map(
            selected_route["coordinates"],
            selected_checkpoints
        )

        print("Route map generated successfully.")

    except Exception as error:

        print("Map generation failed:", error)

    print("\n===== ROUTE ANALYSIS COMPLETED =====")


if __name__ == "__main__":
    main()
