
from osrm_routing import get_real_road_route

# Salem coordinates
start_lat = 11.6643
start_lon = 78.1460

# Coimbatore coordinates
end_lat = 11.0168
end_lon = 76.9558

route_coordinates, distance, duration = get_real_road_route(
    start_lat,
    start_lon,
    end_lat,
    end_lon
)

print("===== REAL ROAD ROUTE =====")

print("Total Distance:", round(distance, 2), "km")
print("Estimated Duration:", round(duration, 2), "minutes")

print("Total GPS Coordinates:", len(route_coordinates))

print("\nFirst 5 GPS Coordinates:")

for coordinate in route_coordinates[:5]:
    print(coordinate)
