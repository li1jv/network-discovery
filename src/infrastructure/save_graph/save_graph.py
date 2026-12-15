import json
from datetime import datetime
from pathlib import Path

import networkx as nx
from networkx import MultiDiGraph


def save_graph(graph: MultiDiGraph[str]) -> str:
    directory = Path("saved_outputs")
    directory.mkdir(parents=True, exist_ok=True)
    filename = directory / f"graph_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
    save(graph, str(filename))
    return str(filename)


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

    for node, attributes in graph.nodes(data=True):
        attributes["observation_status"] = "expected"
    return graph
