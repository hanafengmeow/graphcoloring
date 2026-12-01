# Graph Coloring: Test Inputs & Evaluation

Compares Backtrack, Welsh-Powell, DSatur and Tabucol on runtime and solution quality.

## Files

| File | Purpose |
|---|---|
| `graphs.py` | Graph generators, test suites, DIMACS `.col` loader |
| `input_eval.py` | Evaluation pipeline (entry point) |
| `viz.py` | Pictures of small graphs: input vs. each algorithm's result |
| `tabucol.py` | Tabucol (local search) |
| `backtrack.py`, `welsh_powell.py`, `dsatur.py` | Teammates' algorithms |

## Algorithm contract

```python
def name(adj, k):
    # adj[v] = list of neighbors of v; nodes 0..n-1; undirected
    # return list of ints in range(k) (colors[v]), or None if no k-coloring found
```

- Module `X.py` must expose a function `X(adj, k)` (module list: `TEAM` in `input_eval.py`). Missing modules are skipped.
- No networkx inside algorithms (numpy only). Must be top-level functions.
- Each run is killed after 10 s (`TIMEOUT`). Tabucol's `time_limit` (8 s) must stay below it.
- `None` from a heuristic means "gave up", not "proved impossible".

## Run

```
python input_eval.py sanity     # known chi: k=chi must succeed, k=chi-1 must fail
python input_eval.py quality    # smallest k each algorithm reaches (binary search) + time
python input_eval.py scaling    # runtime vs n (easy / tight k), log-log slope
python input_eval.py brute      # largest worst-case instance brute force finishes
python input_eval.py app        # real instances in data/*.col
python input_eval.py viz        # pictures -> viz/
python input_eval.py all
```

Output: `results/*.csv`, `results/scaling_*.png`, `viz/*.png`.
Requires `numpy`, `networkx`, `matplotlib`.

## Test graphs

| Family | Why |
|---|---|
| `gnp` (Erdős–Rényi) | Unstructured; density `p` controls difficulty |
| `regular` | All degrees equal: degree-ordering heuristics get no signal |
| `geometric` (unit-disk) | Frequency-assignment-like; local cliques |
| `planted` | Hidden k-coloring guaranteed (upper bound on chi) |
| `complete`, `cycle`, `grid`, `crown`, `mycielski` | Known chi; crown = order trap, Mycielski = triangle-free but high chi |

Node labels are randomly permuted so ids leak no structure (hidden groups, grid rows, ring order);
`crown` is the exception: its a0,b0,a1,b1,... order is the trap.

## Real-world instances (DIMACS)

Download from the DIMACS/COLOR instances page and put the `.col` files in `data/`:

- Register allocation: `fpsol2.i.*`, `inithx.i.*`, `mulsol.i.*`, `zeroin.i.*`
- School timetabling: `school1`, `school1_nsh`

Best-known color counts are in `KNOWN` (`graphs.py`); verify them against the source.

## Metrics

- Quality: smallest k found (vs. best known / chi).
- Runtime: seconds of the successful run (algorithm only, excludes process startup).
- Scaling: fitted exponent in `time ~ n^s`.
