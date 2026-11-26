from pyvis.network import Network

_OPTIONS = """
var options = {
  "edges": {
    "color": {"color": "#94a3b8", "inherit": false},
    "smooth": {"type": "cubicBezier", "forceDirection": "vertical", "roundness": 0.4},
    "width": 2,
    "arrows": {"to": {"enabled": true, "scaleFactor": 0.7}}
  },
  "layout": {
    "hierarchical": {"enabled": true, "levelSeparation": 90, "nodeSpacing": 200,
                     "direction": "UD", "sortMethod": "directed"}
  },
  "physics": {"enabled": false},
  "interaction": {"hover": true, "tooltipDelay": 100}
}
"""

BLUE, ORANGE, GREEN = "#2563eb", "#f97316", "#16a34a"


def roadmap_html(steps, height=520):
    """Vertical flow chart of a roadmap. Hover a box to read the detail."""
    net = Network(height=f"{height}px", width="100%", directed=True, bgcolor="#ffffff",
                  font_color="#1e293b", cdn_resources="in_line")
    net.set_options(_OPTIONS)

    net.add_node("start", label="Start", shape="box", margin=12,
                 color={"background": ORANGE, "border": "#ea580c"},
                 font={"color": "white", "size": 19, "face": "sans-serif"})
    prev = "start"
    for i, step in enumerate(steps):
        node_id = f"s{i}"
        is_last = i == len(steps) - 1
        label = step["title"] if len(step["title"]) <= 34 else step["title"][:33] + "..."
        tooltip = step["title"] + (f"\n\n{step['detail']}" if step["detail"] else "")
        border = GREEN if is_last else BLUE
        net.add_node(node_id, label=f"{i + 1}. {label}", title=tooltip, shape="box", margin=12,
                     borderWidth=2, color={"background": "#ffffff", "border": border},
                     font={"color": "#1e293b", "size": 19, "face": "sans-serif"})
        net.add_edge(prev, node_id)
        prev = node_id
    return net.generate_html()
