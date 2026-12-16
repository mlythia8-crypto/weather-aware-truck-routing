
from route_checkpoints import generate_checkpoints

# Sample route coordinates: Salem to Erode
route_coordinates = [
    (11.6643, 78.1460),
    (11.6000, 78.1000),
    (11.5000, 77.9000),
    (11.3410, 77.7172)
]

checkpoints = generate_checkpoints(route_coordinates, interval_km=10)

print("===== ROUTE WEATHER CHECKPOINTS =====")

for i, point in enumerate(checkpoints, start=1):
    print(f"\nCheckpoint {i}")
    print("Latitude:", point["latitude"])
    print("Longitude:", point["longitude"])
    print("Distance:", point["distance_km"], "km")
