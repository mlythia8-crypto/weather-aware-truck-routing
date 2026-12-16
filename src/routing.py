
import networkx as nx

def create_road_network():

    G = nx.Graph()

    G.add_edge("Salem", "Erode", distance=65, weather_risk=1)
    G.add_edge("Salem", "Namakkal", distance=55, weather_risk=0)
    G.add_edge("Erode", "Coimbatore", distance=100, weather_risk=1)
    G.add_edge("Namakkal", "Coimbatore", distance=110, weather_risk=0)

    return G


def find_weather_aware_route(start, end):

    G = create_road_network()

    for u, v, data in G.edges(data=True):
        data["total_cost"] = data["distance"] + (data["weather_risk"] * 50)

    route = nx.shortest_path(
        G,
        source=start,
        target=end,
        weight="total_cost"
    )

    distance = nx.shortest_path_length(
        G,
        source=start,
        target=end,
        weight="distance"
    )

    print("Weather-Aware Truck Route:", route)
    print("Total Distance:", distance, "km")
