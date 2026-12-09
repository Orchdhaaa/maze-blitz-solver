# maze-blitz-solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Orchdhaaa/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Orchdhaaa/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

**Exact shortest-path solver for batches of grid mazes in Python 3.13, standard library only — built for speed.** It reads a batch of mazes from `/input/<id>.in` and writes one line per maze to `/output/<id>.out`: the minimum number of 4-directional steps from `S` to `E`, or `-1` if unreachable.

## How it works

Two engines, picked per maze at run time:

- **Bitset BFS** — the whole grid is one Python `int` (one bit per cell, one spare wall bit between rows so shifts never leak across rows). Each BFS level is a handful of big-int shifts/ands, so a level costs the same whether the frontier is 2 cells or 2,000 wide. This is what makes open grids fast: a 120x120 open maze solves in ~0.5 ms.
- **Flat-array BFS** — if the search is still going after 48 levels with only ~200 cells visited (or after 96 levels with at most 450), the maze is a narrow corridor maze, where a bitset level costs the same as for a wide grid but a plain BFS touches only the cells on the path. It switches to a tight layer BFS over a wall-padded byte grid, marking visited cells in place as `#` so each neighbour needs a single check.

Input is parsed in one C-level pass (`bytes.translate` + a single `int(..., 2)` over the whole grid). No imports beyond `os`, no network, no randomness — two runs on the same input produce byte-identical output.

## Run it

The grader runs it bare, once per test, with the input mounted at `/input`:

```sh
python3.13 main.py
```

It reads the single file in `/input` and writes `/output/<id>.out` — one line per maze, the fewest steps as a decimal integer, or `-1`. No arguments, no stdin/stdout, no network.

## Verification

- All 3 public examples pass byte-for-byte against the kit's reference outputs (including the 40-maze practice test, ~212,000 cells).
- 240 randomized mazes of every kind in the rules (open, random walls, dense, rooms, serpentine, perfect, caves, spirals) match an independent textbook BFS, plus 12 hand-made edge cases (2x2 diagonals, boxed-in `S`/`E`, 2x120 and 120x2 corridors, fully open 120x120).
- Hidden-scale timing on this machine (Python 3.12; the grader's Python 3.13 is faster): practice test 12.8 ms, 19 open 120x120 mazes 9.7 ms, 29 rooms mazes 9.3 ms, 37 dense mazes 3.4 ms, 39 serpentine/spiral mazes 41.4 ms, 31 perfect 120x120 mazes 63.4 ms. For comparison, a plain flat-grid BFS (the reference shape in the rules) takes 6.5–9.5x longer on the open tests and about the same on corridor tests.

---

<sub>Entered on [make.fun](https://make.fun/?ref=1kansq7j&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
