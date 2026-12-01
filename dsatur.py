
"""Greedy DSATUR graph coloring.

Input:
    adj: adjacency list of an undirected graph
    k: maximum allowed number of colors

Output:
    A valid coloring if the number of colors used is <= k.
    Otherwise, return None.
"""


def dsatur(adj: list[list[int]], k: int) -> list[int] | None:
    n = len(adj)

    if n == 0:
        return []

    if k <= 0:
        return None

    # A graph with a self-loop cannot be properly colored.
    if any(v in adj[v] for v in range(n)):
        return None

    degree = [len(neighbors) for neighbors in adj]

    # -1 means the vertex has not been colored.
    colors = [-1] * n

    # Store the colors already used by each vertex's neighbors.
    forbidden = [set() for _ in range(n)]

    for _ in range(n):

        # Pick the vertex with the highest saturation degree.
        # Break ties by degree, then by vertex ID.
        v = max(
            (i for i in range(n) if colors[i] == -1),
            key=lambda i: (len(forbidden[i]), degree[i], -i)
        )

        # Find the smallest available color.
        c = 0
        while c in forbidden[v]:
            c += 1

        colors[v] = c

        # Update the saturation of uncolored neighbors.
        for u in adj[v]:
            if colors[u] == -1:
                forbidden[u].add(c)

    # Check k only after coloring all vertices.
    num_colors = len(set(colors))

    if num_colors <= k:
        return colors

    return None
