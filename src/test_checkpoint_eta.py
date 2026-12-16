
from osrm_routing import get_real_road_route
from route_checkpoints import generate_checkpoints

# Salem coordinates
start_lat = 11.6643
start_lon = 78.1460

# Coimbatore coordinates
end_lat = 11.0168
end_lon = 76.9558

# Get actual road route
route_coordinates, total_distance, total_duration = (
    get_real_road_route(
        start_lat, start_lon,
        end_lat, end_lon
    )
)

# Generate checkpoints
checkpoints = generate_checkpoints(
    route_coordinates,
    interval_km=30
)

print("===== CHECKPOINT ARRIVAL TIME ESTIMATION =====")

print("Total Distance:", round(total_distance, 2), "km")
print("Total Duration:", round(total_duration, 2), "minutes")

for i, point in enumerate(checkpoints, start=1):

    # Estimate arrival time based on route progress
    arrival_minutes = (
        point["distance_km"] / total_distance
    ) * total_duration

    print(f"\nCheckpoint {i}")
    print("Distance:", point["distance_km"], "km")
    print("Estimated Arrival:", round(arrival_minutes, 2), "minutes after departure")

# Destination arrival
print("\n===== DESTINATION =====")
print("Estimated Arrival:", round(total_duration, 2), "minutes after departure")
