"""Pictures for small graphs: input | result of each algorithm at the same k (number in node = color)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

from input_eval import greedy_count, run_one, to_adj


def layout(G):
    if "pos" in G.graph:                     # shuffled graphs keep their drawing coordinates
        return G.graph["pos"]
    kind, n = G.graph["name"].split("_")[0], len(G)
    if kind == "complete":
        return nx.circular_layout(G)
    if kind == "crown":                      # a_i on the top row, b_i on the bottom row
        return {v: (v // 2, 1 - v % 2) for v in range(n)}
    if kind == "geo":                        # use the real point positions
        return {v: G.nodes[v]["pos"] for v in range(n)}
    return nx.spring_layout(G, seed=0)


def draw(ax, G, pos, colors, title):
    bad = [] if colors is None else [(u, v) for u, v in G.edges if colors[u] == colors[v]]
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#666666", width=0.8)
    if bad:
        nx.draw_networkx_edges(G, pos, ax=ax, edgelist=bad, edge_color="red", width=3)
        title += f"\n{len(bad)} conflicts"
    fill = ["#dddddd"] * len(G) if colors is None else [plt.cm.tab20(c % 20) for c in colors]
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=fill, edgecolors="black",
                           node_size=350 if len(G) <= 60 else 40)
    if len(G) <= 60:
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=8,
                                labels={v: v if colors is None else colors[v] for v in G})
    ax.set_title(title, fontsize=10)
    ax.axis("off")


def visualize(G, algos, k=None, save_dir="viz", timeout=10):
    """k defaults to the known optimum, else greedy's count."""
    adj, pos, name = to_adj(G), layout(G), G.graph["name"]
    k = k or G.graph["best_known"] or greedy_count(adj)
    fig, axes = plt.subplots(1, 1 + len(algos), figsize=(5 * (1 + len(algos)), 5))
    draw(axes[0], G, pos, None, f"{name}: n={len(G)}, m={G.number_of_edges()}, k={k}")
    for ax, (an, a) in zip(axes[1:], algos.items()):
        st, t, colors = run_one(a, adj, k, timeout)
        draw(ax, G, pos, colors if st == "OK" else None, f"{an}: {st} ({t:.2f}s)")
    os.makedirs(save_dir, exist_ok=True)
    path = f"{save_dir}/{name}.png"
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
