
import requests

routes = {
    "Route A (via Erode)": [
        (11.6643, 78.1460),
        (11.3410, 77.7172),
        (11.0168, 76.9558)
    ],
    "Route B (via Namakkal)": [
        (11.6643, 78.1460),
        (11.2189, 78.1677),
        (11.0168, 76.9558)
    ]
}

for name, points in routes.items():

    coordinates = ";".join(
        f"{lon},{lat}" for lat, lon in points
    )

    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        + coordinates
    )

    params = {
        "overview": "full",
        "geometries": "geojson"
    }

    response = requests.get(url, params=params, timeout=30)
    data = response.json()

    print("\n", name)

    if data.get("routes"):
        route = data["routes"][0]
        print("Distance:", round(route["distance"] / 1000, 2), "km")
        print("Road coordinates:", len(route["geometry"]["coordinates"]))
    else:
        print("No route found")
