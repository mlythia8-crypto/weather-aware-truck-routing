
from osrm_routing import get_real_road_route
from route_checkpoints import generate_checkpoints

# Salem coordinates
start_lat = 11.6643
start_lon = 78.1460

# Coimbatore coordinates
end_lat = 11.0168
end_lon = 76.9558

# Get actual road route
route_coordinates, distance, duration = get_real_road_route(
    start_lat,
    start_lon,
    end_lat,
    end_lon
)

# Generate checkpoints every 30 km
checkpoints = generate_checkpoints(
    route_coordinates,
    interval_km=30
)

print("===== REAL ROAD WEATHER CHECKPOINTS =====")

print("Total Road Distance:", round(distance, 2), "km")
print("Total Checkpoints:", len(checkpoints))

for i, point in enumerate(checkpoints, start=1):

    print(f"\nCheckpoint {i}")
    print("Latitude:", point["latitude"])
    print("Longitude:", point["longitude"])
    print("Distance:", point["distance_km"], "km")
