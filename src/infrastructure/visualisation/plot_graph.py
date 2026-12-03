import webbrowser
from pathlib import Path

import networkx as nx
from pyvis.network import Network  # type: ignore[import-untyped]

from domain.types import NodeType

from .node_style import NODE_STYLES

OUTPUT = Path("/tmp/network-poc.html")
BASE_SIZE = 24


def plot_graph(graph: nx.MultiDiGraph[str], title: str = "Network") -> None:
    net = Network(
        height="850px",
        width="100%",
        directed=True,
        heading=title,
        cdn_resources="in_line",
    )
    for node_id in graph.nodes:
        if not isinstance(node_id, (str, int)):
            print(f"Invalid node ID: {node_id!r}")
            print(f"Type: {type(node_id)}")
    net.from_nx(graph)
    for node in net.nodes:
        node_type = NodeType(node["kind"])
        style = NODE_STYLES[node_type]

        node["color"] = style.color
        node["size"] = BASE_SIZE * style.size_ratio

    net.write_html(str(OUTPUT), notebook=False, open_browser=False)
    webbrowser.open(OUTPUT.as_uri())

    input("Press ENTER to continue...")
