import json

import networkx as nx
from networkx import MultiDiGraph


def save(graph: MultiDiGraph[str], filename: str) -> None:
    data = nx.node_link_data(graph, edges="edges")

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def upload(filename: str) -> MultiDiGraph[str]:
    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    graph = nx.node_link_graph(data, edges="edges")
    if not isinstance(graph, MultiDiGraph):
        raise TypeError("Expected a MultiDiGraph")

    return graph
