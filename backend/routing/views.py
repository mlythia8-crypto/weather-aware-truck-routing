
import json
import sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Indian Standard Time
IST = ZoneInfo("Asia/Kolkata")

# Connect Django to the existing src folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_PATH = PROJECT_ROOT / "src"

if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

# Import existing Python functions
from main import (
    get_real_road_route,
    check_route_weather,
)


def home(request):
    return JsonResponse({
        "message": "Weather-Aware Truck Routing API is running!",
        "status": "success"
    })


@csrf_exempt
def analyze_routes(request):

    if request.method != "POST":
        return JsonResponse({
            "error": "Only POST requests are allowed."
        }, status=405)

    try:
        data = json.loads(request.body)

        # Read journey details
        start_lat = float(data["start_lat"])
        start_lon = float(data["start_lon"])
        end_lat = float(data["end_lat"])
        end_lon = float(data["end_lon"])
        load_weight = float(data["load_weight"])

        interval_miles = int(data.get("interval_miles", 25))

        # Validate coordinates
        if not (-90 <= start_lat <= 90):
            raise ValueError("Invalid origin latitude.")

        if not (-180 <= start_lon <= 180):
            raise ValueError("Invalid origin longitude.")

        if not (-90 <= end_lat <= 90):
            raise ValueError("Invalid destination latitude.")

        if not (-180 <= end_lon <= 180):
            raise ValueError("Invalid destination longitude.")

        # Validate truck load
        if load_weight <= 0:
            raise ValueError("Load weight must be greater than zero.")

        # Validate checkpoint interval
        if interval_miles not in (10, 25, 50):
            raise ValueError("Interval must be 10, 25, or 50 miles.")

        # Read and process departure date and time
        departure_value = data.get("departure_time")

        if departure_value:
            parsed_time = datetime.fromisoformat(departure_value)

            if parsed_time.tzinfo is None:
                # Frontend sends local time without timezone.
                # Interpret it as Indian Standard Time.
                parsed_time = parsed_time.replace(tzinfo=IST)
            else:
                # Convert timezone-aware input into Indian Standard Time.
                parsed_time = parsed_time.astimezone(IST)

            # Existing weather analysis functions use naive local datetimes.
            departure_time = parsed_time.replace(tzinfo=None)

        else:
            # Default to current Indian Standard Time.
            departure_time = datetime.now(IST).replace(tzinfo=None)

        # Reject past departure times
        current_ist = datetime.now(IST).replace(tzinfo=None)

        if departure_time < current_ist:
            raise ValueError(
                "Departure date and time must be in the future."
            )

        # Find alternative road routes
        routes = get_real_road_route(
            start_lat,
            start_lon,
            end_lat,
            end_lon
        )

        if not routes:
            return JsonResponse({
                "error": "No routes found."
            }, status=404)

        route_results = []

        # Analyze weather for each route
        for route in routes:

            result = check_route_weather(
                route,
                load_weight,
                departure_time,
                interval_miles
            )

            route_results.append(result)

        # Select the recommended route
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

            all_analyzed = all(
                result["coverage_percentage"] == 100
                and result["route_metrics"]["unanalyzed_miles"] == 0
                for result in route_results
            )

            recommendation_type = (
                "WEATHER-BASED" if all_analyzed else "PROVISIONAL"
            )

        else:

            recommended = min(
                route_results,
                key=lambda result: result["route"]["duration_minutes"]
            )

            recommendation_type = "PROVISIONAL"

        # Prepare JSON response
        response_routes = []

        for result in route_results:

            route = result["route"]

            response_routes.append({
                "route_number": route["route_number"],
                "via": route.get("via", "Not specified"),
                "distance_km": route["distance_km"],
                "duration_minutes": route["duration_minutes"],
                "coordinates": route["coordinates"],
                "checkpoints": result["checkpoints"],
                "risk_summary": result["risk_summary"],
                "risk_score": result["risk_score"],
                "analyzed_count": result["analyzed_count"],
                "total_checkpoints": result["total_checkpoints"],
                "coverage_percentage": result["coverage_percentage"],
                "route_metrics": result["route_metrics"]
            })

        return JsonResponse({
            "status": "success",
            "departure_time_ist": departure_time.isoformat(),
            "recommendation_type": recommendation_type,
            "recommended_route": recommended["route"]["route_number"],
            "routes": response_routes
        })

    except (KeyError, TypeError, ValueError) as error:

        return JsonResponse({
            "error": str(error)
        }, status=400)

    except Exception as error:

        return JsonResponse({
            "error": str(error)
        }, status=500)
