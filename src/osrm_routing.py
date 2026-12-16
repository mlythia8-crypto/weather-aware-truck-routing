
import requests


def get_real_road_route(start_lat, start_lon, end_lat, end_lon):

    waypoints = {
        "Erode": [
            (start_lat, start_lon),
            (11.3410, 77.7172),
            (end_lat, end_lon)
        ],

        "Namakkal": [
            (start_lat, start_lon),
            (11.2189, 78.1677),
            (end_lat, end_lon)
        ],

        "Tiruppur": [
            (start_lat, start_lon),
            (11.1085, 77.3411),
            (end_lat, end_lon)
        ]
    }

    routes = []

    for index, (town, points) in enumerate(waypoints.items(), start=1):

        coordinates = ";".join(
            f"{lon},{lat}" for lat, lon in points
        )

        url = (
            "https://router.project-osrm.org/route/v1/driving/"
            + coordinates
        )

        params = {
            "overview": "full",
            "geometries": "geojson",
            "steps": "false"
        }

        try:
            response = requests.get(
                url,
                params=params,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()

            if data.get("code") != "Ok" or not data.get("routes"):
                print("Could not find route via", town)
                continue

            route = data["routes"][0]

            route_coordinates = [
                (lat, lon)
                for lon, lat in route["geometry"]["coordinates"]
            ]

            routes.append({
                "route_number": index,
                "via": town,
                "coordinates": route_coordinates,
                "distance_km": round(
                    route["distance"] / 1000, 2
                ),
                "duration_minutes": round(
                    route["duration"] / 60, 2
                )
            })

            print("Successfully found route via", town)

        except requests.RequestException as error:
            print("Error finding route via", town, ":", error)

    if not routes:
        raise ValueError("No road routes found")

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
