
from osrm_routing import get_real_road_route
from route_checkpoints import generate_checkpoints
from weather import get_weather_by_coordinates

# Salem
start_lat = 11.6643
start_lon = 78.1460

# Coimbatore
end_lat = 11.0168
end_lon = 76.9558

# Get actual road route
route_coordinates, distance, duration = get_real_road_route(
    start_lat, start_lon, end_lat, end_lon
)

# Generate checkpoints
checkpoints = generate_checkpoints(
    route_coordinates,
    interval_km=30
)

print("===== WEATHER AT ROUTE CHECKPOINTS =====")

for i, point in enumerate(checkpoints, start=1):

    print(f"\nCheckpoint {i}")

    print("Latitude:", point["latitude"])
    print("Longitude:", point["longitude"])

    weather = get_weather_by_coordinates(
        point["latitude"],
        point["longitude"]
    )

    print("Weather Data:", weather)
