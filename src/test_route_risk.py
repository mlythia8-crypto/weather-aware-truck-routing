
from osrm_routing import get_real_road_route
from route_checkpoints import generate_checkpoints
from weather import get_weather_by_coordinates
from risk import analyze_checkpoint_weather

# Salem coordinates
start_lat = 11.6643
start_lon = 78.1460

# Coimbatore coordinates
end_lat = 11.0168
end_lon = 76.9558

# Truck load weight in kg
load_weight = 35000

# Get actual road route
route_coordinates, distance, duration = get_real_road_route(
    start_lat, start_lon, end_lat, end_lon
)

# Generate checkpoints
checkpoints = generate_checkpoints(
    route_coordinates,
    interval_km=30
)

print("===== WEATHER-AWARE TRUCK ROUTE RISK =====")

print("Total Distance:", round(distance, 2), "km")
print("Truck Load:", load_weight, "kg")

for i, point in enumerate(checkpoints, start=1):

    print(f"\n========== CHECKPOINT {i} ==========")

    data = get_weather_by_coordinates(
        point["latitude"],
        point["longitude"]
    )

    result = analyze_checkpoint_weather(data, load_weight)

    print("Distance:", point["distance_km"], "km")
    print("Wind Risk:", result["wind_risk"])
    print("Rain Risk:", result["rain_risk"])
    print("Snow Risk:", result["snow_risk"])
    print("Overall Risk:", result["overall_risk"])
