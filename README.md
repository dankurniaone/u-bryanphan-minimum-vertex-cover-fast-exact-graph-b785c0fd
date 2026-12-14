[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/dankurniaone/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/dankurniaone/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover: Fast Exact Graph Kernel

Entry for the [Minimum Vertex Cover: Fast Exact Graph Kernel](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) bounty on [make.fun](https://make.fun). It reads a batch of up to 64 undirected graphs (at most 40 vertices each) from `/input/<id>.in` and writes the exact minimum vertex cover size of each one to `/output/<id>.out`, one integer per line.

## How it works

A minimum vertex cover is whatever a maximum independent set leaves behind, so the program searches for that set instead. Vertices are bits in a Python integer, and neighbourhoods are single big-int operations.

Disconnected graphs split into pieces first. Inside a piece, sparse regions go through branch-and-reduce: leaves are taken outright, a degree-two vertex splits into taking it or taking both neighbours, and anything else branches on a highest-degree vertex. When the remaining graph gets dense, the search switches to maximum clique on the complement graph, where a greedy colouring gives the pruning bound. A greedy independent set seeds the lower bound before either search starts.

## Run it

```sh
mkdir -p input output
# put a batch file in input/, then:
MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=output python3 main.py
```

In grading it runs as `python3 -P -s main.py` and reads `/input`, writing to `/output`. Standard library only, no network.
