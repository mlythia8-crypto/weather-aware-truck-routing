
import requests


def get_real_road_route(start_lat, start_lon, end_lat, end_lon):

    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{start_lon},{start_lat};{end_lon},{end_lat}"
    )

    params = {
        "overview": "full",
        "geometries": "geojson",
        "alternatives": "true",
        "steps": "false"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError("Unable to find a road route")

    routes = []

    for index, route in enumerate(data["routes"], start=1):

        coordinates = route["geometry"]["coordinates"]

        route_coordinates = [
            (lat, lon) for lon, lat in coordinates
        ]

        distance_km = route["distance"] / 1000
        duration_minutes = route["duration"] / 60

        routes.append({
            "route_number": index,
            "coordinates": route_coordinates,
            "distance_km": round(distance_km, 2),
            "duration_minutes": round(duration_minutes, 2)
        })

    return routes


def get_real_road_route_single(start_lat, start_lon, end_lat, end_lon):

    routes = get_real_road_route(
        start_lat, start_lon, end_lat, end_lon
    )

    best_route = routes[0]

    return (
        best_route["coordinates"],
        best_route["distance_km"],
        best_route["duration_minutes"]
    )
