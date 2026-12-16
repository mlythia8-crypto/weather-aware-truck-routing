
import math


def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def interpolate_coordinates(point1, point2, fraction):

    lat1, lon1 = point1
    lat2, lon2 = point2

    latitude = lat1 + (lat2 - lat1) * fraction
    longitude = lon1 + (lon2 - lon1) * fraction

    return latitude, longitude


def generate_checkpoints(
    route_coordinates,
    interval_miles=25,
    total_route_distance_km=None
):

    if interval_miles not in (10, 25, 50):
        raise ValueError("Interval must be 10, 25, or 50 miles")

    if not route_coordinates:
        return []

    if len(route_coordinates) < 2:
        raise ValueError("Route must contain at least two coordinates")

    interval_km = interval_miles * 1.60934

    # Calculate cumulative GPS distances along the route geometry.
    cumulative_distances = [0.0]

    total_geometry_distance = 0.0

    for i in range(1, len(route_coordinates)):

        lat1, lon1 = route_coordinates[i - 1]
        lat2, lon2 = route_coordinates[i]

        segment_distance = calculate_distance(
            lat1, lon1, lat2, lon2
        )

        total_geometry_distance += segment_distance
        cumulative_distances.append(total_geometry_distance)

    if total_geometry_distance <= 0:
        raise ValueError("Route geometry has zero distance")

    # Use the actual OSRM road distance when supplied.
    if total_route_distance_km is not None:

        if total_route_distance_km <= 0:
            raise ValueError("Route distance must be positive")

        distance_scale = (
            total_route_distance_km / total_geometry_distance
        )

        actual_total_distance = total_route_distance_km

    else:

        distance_scale = 1.0
        actual_total_distance = total_geometry_distance

    checkpoints = []

    # Add the starting point.
    first_lat, first_lon = route_coordinates[0]

    checkpoints.append({
        "latitude": first_lat,
        "longitude": first_lon,
        "distance_km": 0.0
    })

    # Generate checkpoints at exact interval distances.
    next_checkpoint_distance = interval_km

    while next_checkpoint_distance < actual_total_distance:

        # Convert actual road distance to geometry distance.
        target_geometry_distance = (
            next_checkpoint_distance / distance_scale
        )

        for i in range(1, len(cumulative_distances)):

            if (
                cumulative_distances[i]
                >= target_geometry_distance
            ):

                previous_distance = cumulative_distances[i - 1]
                current_distance = cumulative_distances[i]

                segment_length = current_distance - previous_distance

                if segment_length == 0:
                    fraction = 0
                else:
                    fraction = (
                        target_geometry_distance - previous_distance
                    ) / segment_length

                latitude, longitude = interpolate_coordinates(
                    route_coordinates[i - 1],
                    route_coordinates[i],
                    fraction
                )

                checkpoints.append({
                    "latitude": latitude,
                    "longitude": longitude,
                    "distance_km": round(
                        next_checkpoint_distance, 2
                    )
                })

                break

        next_checkpoint_distance += interval_km

    # Always add the destination.
    last_lat, last_lon = route_coordinates[-1]

    checkpoints.append({
        "latitude": last_lat,
        "longitude": last_lon,
        "distance_km": round(actual_total_distance, 2)
    })

    return checkpoints
