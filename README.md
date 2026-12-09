# makefun-maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/nofrizal05/makefun-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/nofrizal05/makefun-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest Python solver for the [64-Maze Blitz bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142): for each maze in a batch, the fewest steps from `S` to `E`, or `-1` if unreachable. Pure standard library.

The search adapts per maze. Open mazes are solved by bidirectional BFS over the whole grid at once, using Python big integers as bitsets (one bit per cell; dilating a frontier is a few C-speed shifts and ors). Corridor-like mazes (perfect/serpentine, detected by mean open-cell degree) use a per-cell BFS on a flat padded bytearray, and a bitset search that runs unexpectedly long falls back to bidirectional per-cell BFS.

## Run it

```sh
python3 main.py
```

In grading it reads the batch from the only file in `/input` and writes answers to `/output/<id>.out`. With no `/input` directory it reads stdin and writes stdout instead, so `python3 main.py < sample.txt` also works.

---

<sub>Entered on [make.fun](https://make.fun/?ref=31w76kz9&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
