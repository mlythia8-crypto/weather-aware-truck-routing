
import folium
import os


def create_route_map(route_coordinates, checkpoints, output_file="route_map.html"):

    if not route_coordinates:
        raise ValueError("Route coordinates are empty")

    # Calculate map center
    center_lat = sum(point[0] for point in route_coordinates) / len(route_coordinates)
    center_lon = sum(point[1] for point in route_coordinates) / len(route_coordinates)

    # Create map
    route_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=9,
        tiles=None
    )

    # Add Esri street map background
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles © Esri",
        name="Esri World Street Map",
        overlay=False,
        control=True
    ).add_to(route_map)

    # Draw road route
    folium.PolyLine(
        locations=route_coordinates,
        color="blue",
        weight=5,
        opacity=0.8,
        tooltip="Salem to Coimbatore Route"
    ).add_to(route_map)

    # Starting point
    folium.Marker(
        location=route_coordinates[0],
        popup="Starting Point: Salem",
        tooltip="Salem",
        icon=folium.Icon(color="green", icon="play")
    ).add_to(route_map)

    # Risk marker colors
    risk_colors = {
        "LOW": "green",
        "MODERATE": "orange",
        "HIGH": "red",
        "SEVERE": "darkred",
        "NO TRAVEL": "black",
        "NOT ANALYZED": "blue"
    }

    # Checkpoint markers
    for index, point in enumerate(checkpoints, start=1):

        risk = point.get("overall_risk", "NOT ANALYZED")

        # Determine weather analysis status
        if risk == "NOT ANALYZED":
            status = "NOT ANALYZED"
        else:
            status = "ANALYZED"

        popup_text = (
            f"<b>Checkpoint {index}</b><br>"
            f"Distance: {point['distance_km']} km<br>"
            f"Weather Status: {status}<br>"
            f"Overall Risk: {risk}"
        )

        folium.Marker(
            location=[
                point["latitude"],
                point["longitude"]
            ],
            popup=folium.Popup(popup_text, max_width=250),
            tooltip=f"Checkpoint {index} - {status}",
            icon=folium.Icon(
                color=risk_colors.get(risk, "blue")
            )
        ).add_to(route_map)

    # Destination
    folium.Marker(
        location=route_coordinates[-1],
        popup="Destination: Coimbatore",
        tooltip="Coimbatore",
        icon=folium.Icon(color="red", icon="flag")
    ).add_to(route_map)

    # Add map legend
    legend_html = """
    <div style="
        position: fixed;
        bottom: 30px;
        left: 30px;
        width: 190px;
        background-color: white;
        border: 2px solid grey;
        z-index: 9999;
        padding: 10px;
        font-size: 13px;
        ">
        <b>Weather Risk Legend</b><br>
        <span style="color:green;">●</span> LOW<br>
        <span style="color:orange;">●</span> MODERATE<br>
        <span style="color:red;">●</span> HIGH<br>
        <span style="color:darkred;">●</span> SEVERE<br>
        <span style="color:black;">●</span> NO TRAVEL<br>
        <span style="color:blue;">●</span> NOT ANALYZED
    </div>
    """

    route_map.get_root().html.add_child(
        folium.Element(legend_html)
    )

    # Layer control
    folium.LayerControl().add_to(route_map)

    # Save map
    project_folder = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    map_path = os.path.join(project_folder, output_file)

    route_map.save(map_path)

    print("\n===== ROUTE MAP GENERATED =====")
    print("Map saved at:", map_path)
