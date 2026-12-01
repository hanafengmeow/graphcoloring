"""
Tabucol (Hertz & de Werra, 1987) for graph k-coloring.

Contract (same as input_eval.py):
    tabucol(adj, k) -> list of ints in range(k), or None if no coloring was found.

NOTE: Tabucol is a LOCAL SEARCH (incomplete) algorithm. Returning None means
"gave up within the budget", NOT "proved no k-coloring exists". On UNSAT
instances (e.g. complete_20 with k=19) it will always burn the whole budget.

Idea
    - Fix k. Start from a (possibly conflicting) assignment of k colors.
    - Cost f = number of monochromatic edges. Goal: f = 0.
    - Move = recolor ONE conflicting vertex v from color a to color b.
    - Pick the best non-tabu move (lowest delta f). The reverse color (v, a)
      becomes tabu for `tenure` iterations, to avoid cycling.
    - Aspiration: a tabu move is allowed if it yields a new best f.
    - gamma[v][c] = number of neighbors of v with color c, kept incrementally,
      so delta(v: a->b) = gamma[v][b] - gamma[v][a] in O(1), and a move costs
      O(deg(v)) to update.
    - Tenure (Galinier & Hao 1999): randint(0, 9) + 0.6 * (#conflicting vertices).

Only numpy is used (no networkx), per the team rule.
"""
import time

import numpy as np

_BIG = 1 << 30


def tabucol(adj, k, time_limit=8.0, max_iters=None, seed=0,
            tenure_a=0.6, tenure_rand=10):
    """
    adj        : list of lists, adj[v] = neighbors of v (undirected, nodes 0..n-1)
    k          : number of colors
    time_limit : wall-clock budget in seconds (must stay below the runner's
                 timeout, which is 10s in input_eval.py, or the run counts as TIMEOUT)
    max_iters  : optional hard cap on iterations (None = only the time limit)
    seed       : RNG seed (deterministic runs -> reproducible report numbers)
    tenure_a, tenure_rand : tabu tenure = int(tenure_a * #conflicting) + randint(0, tenure_rand-1)
    """
    n = len(adj)
    if n == 0:
        return []
    if k <= 0:
        return None
    nbrs = [np.unique(np.asarray([u for u in a if u != i], dtype=np.int64))
            for i, a in enumerate(adj)]
    if all(len(a) == 0 for a in nbrs):
        return [0] * n            # no edges: one color is enough
    if k == 1:
        return None               # has an edge, 1 color can never work

    rng = np.random.default_rng(seed)
    start = time.perf_counter()
    ar = np.arange(n)

    # ---- initial solution: greedy "min-conflict" in random order ----------
    # gamma[v, c] = number of neighbors of v currently colored c
    gamma = np.zeros((n, k), dtype=np.int32)
    color = np.full(n, -1, dtype=np.int64)
    for v in rng.permutation(n):
        c = int(np.argmin(gamma[v]))
        color[v] = c
        gamma[nbrs[v], c] += 1

    tabu = np.zeros((n, k), dtype=np.int64)   # tabu[v, c] = first iteration when (v -> c) is allowed again
    f = int(gamma[ar, color].sum()) // 2      # number of monochromatic edges
    best_f = f
    it = 0

    while True:
        cur = gamma[ar, color]                # conflicts of each vertex in its own color
        cv = np.flatnonzero(cur > 0)          # conflicting vertices
        if cv.size == 0:                      # f == 0 -> proper coloring
            return [int(c) for c in color]

        if max_iters is not None and it >= max_iters:
            return None
        if (it & 63) == 0 and time.perf_counter() - start > time_limit:
            return None
        it += 1

        m = cv.size
        # delta[i, c] = change in f if conflicting vertex cv[i] switches to color c
        delta = gamma[cv].astype(np.int64) - cur[cv][:, None]
        delta[np.arange(m), color[cv]] = _BIG                 # same color is not a move
        allowed = (tabu[cv] <= it) | (f + delta < best_f)     # non-tabu OR aspiration
        cand = np.where(allowed, delta, _BIG)
        dmin = cand.min()

        if dmin >= _BIG:                      # everything tabu: random move
            r = int(rng.integers(m))
            c = int(rng.integers(k - 1))
            if c >= color[cv[r]]:
                c += 1
            d = int(delta[r, c])
        else:
            ties = np.flatnonzero(cand == dmin)               # random tie-break
            idx = int(ties[rng.integers(ties.size)])
            r, c = divmod(idx, k)
            d = int(dmin)

        v = int(cv[r])
        old = int(color[v])
        color[v] = c
        gamma[nbrs[v], old] -= 1
        gamma[nbrs[v], c] += 1
        f += d
        if f < best_f:
            best_f = f
        tabu[v, old] = it + int(tenure_a * m) + int(rng.integers(tenure_rand))


if __name__ == "__main__":
    # Quick self-test with the shared pipeline:  python Tabucol.py
    import input_eval as ev
    ev.evaluate({"tabucol": tabucol}, ev.build_suite(seed=42), timeout=10)
