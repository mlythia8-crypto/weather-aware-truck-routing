
from datetime import datetime, timedelta


def generate_checkpoints(total_distance_miles, interval_miles, departure_time, average_speed_mph=50):

    if interval_miles not in [10, 25, 50]:
        raise ValueError("Interval must be 10, 25, or 50 miles")

    checkpoints = []

    distance = interval_miles

    while distance < total_distance_miles:
        travel_hours = distance / average_speed_mph

        arrival_time = departure_time + timedelta(hours=travel_hours)

        checkpoints.append({
            "distance_miles": distance,
            "arrival_time": arrival_time
        })

        distance += interval_miles

    checkpoints.append({
        "distance_miles": total_distance_miles,
        "arrival_time": departure_time + timedelta(
            hours=total_distance_miles / average_speed_mph
        )
    })

    return checkpoints
