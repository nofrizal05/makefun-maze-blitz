"""64-Maze Blitz solver: fewest steps from S to E for a batch of mazes.

Reads the batch from the only file in /input and writes answers to
/output/<id>.out (falls back to stdin/stdout when /input is absent).

Method, chosen per maze:
- Bidirectional breadth-first search over the whole grid at once, using
  Python big integers as bitsets: one bit per cell (the newline at each
  row end becomes a padding wall bit, so left/right shifts cannot wrap).
  Dilating a frontier by one step is a handful of C-speed shifts/ors,
  which is far faster than visiting cells one by one on open mazes.
- On corridor-like mazes (mean open-cell degree below 2.1, e.g. perfect
  or serpentine mazes) the answer is thousands of layers but each layer
  holds only a cell or two, so a plain per-cell BFS on a flat padded
  bytearray wins there.
- If a bitset search runs unexpectedly long, it is abandoned for a
  bidirectional per-cell BFS, bounding the worst case.
"""
import os
import sys

# '.'/'S'/'E' -> '1', '#' and '\n' -> '0', for int(..., 2) bitmask building.
_BIT = bytes(48 if i in (35, 10) else 49 for i in range(256))
# '\n' -> '#' so row ends act as walls in the flat bytearray grid.
_WALL = bytes(35 if i == 10 else i for i in range(256))


def _cell_bfs(block, width):
    """One-sided BFS on a flat padded bytearray; visited cells become '#'."""
    grid = bytearray(b"#" * width + block.translate(_WALL) + b"#" * width)
    start = grid.find(83)  # 'S'
    goal = grid.find(69)  # 'E'
    grid[start] = 35
    queue = [start]
    append = queue.append
    head = 0
    dist = 0
    while head < len(queue):
        dist += 1
        end = len(queue)
        while head < end:
            pos = queue[head]
            head += 1
            nxt = pos - 1
            if grid[nxt] != 35:
                if nxt == goal:
                    return dist
                grid[nxt] = 35
                append(nxt)
            nxt = pos + 1
            if grid[nxt] != 35:
                if nxt == goal:
                    return dist
                grid[nxt] = 35
                append(nxt)
            nxt = pos - width
            if grid[nxt] != 35:
                if nxt == goal:
                    return dist
                grid[nxt] = 35
                append(nxt)
            nxt = pos + width
            if grid[nxt] != 35:
                if nxt == goal:
                    return dist
                grid[nxt] = 35
                append(nxt)
    return -1


def _cell_bfs_bi(block, width):
    """Bidirectional per-cell BFS, expanding the smaller frontier.

    Visited cells are marked 1 (from S) or 2 (from E); unvisited open
    cells are '.' (46). The two visited balls are disjoint until a step
    lands on the other ball, and that step gives the exact distance:
    a shorter path would have made the balls overlap earlier.
    """
    grid = bytearray(b"#" * width + block.translate(_WALL) + b"#" * width)
    start = grid.find(83)
    goal = grid.find(69)
    grid[start] = 1
    grid[goal] = 2
    front_a = [start]
    front_b = [goal]
    dist_a = 0
    dist_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt_front = []
            append = nxt_front.append
            for pos in front_a:
                nxt = pos - 1
                val = grid[nxt]
                if val == 46:
                    grid[nxt] = 1
                    append(nxt)
                elif val == 2:
                    return dist_a + dist_b
                nxt = pos + 1
                val = grid[nxt]
                if val == 46:
                    grid[nxt] = 1
                    append(nxt)
                elif val == 2:
                    return dist_a + dist_b
                nxt = pos - width
                val = grid[nxt]
                if val == 46:
                    grid[nxt] = 1
                    append(nxt)
                elif val == 2:
                    return dist_a + dist_b
                nxt = pos + width
                val = grid[nxt]
                if val == 46:
                    grid[nxt] = 1
                    append(nxt)
                elif val == 2:
                    return dist_a + dist_b
            front_a = nxt_front
        else:
            dist_b += 1
            nxt_front = []
            append = nxt_front.append
            for pos in front_b:
                nxt = pos - 1
                val = grid[nxt]
                if val == 46:
                    grid[nxt] = 2
                    append(nxt)
                elif val == 1:
                    return dist_a + dist_b
                nxt = pos + 1
                val = grid[nxt]
                if val == 46:
                    grid[nxt] = 2
                    append(nxt)
                elif val == 1:
                    return dist_a + dist_b
                nxt = pos - width
                val = grid[nxt]
                if val == 46:
                    grid[nxt] = 2
                    append(nxt)
                elif val == 1:
                    return dist_a + dist_b
                nxt = pos + width
                val = grid[nxt]
                if val == 46:
                    grid[nxt] = 2
                    append(nxt)
                elif val == 1:
                    return dist_a + dist_b
            front_b = nxt_front
    return -1


def solve(rows, cols, block):
    width = cols + 1  # newline padding column included
    open_mask = int(block.translate(_BIT), 2)
    open_cells = open_mask.bit_count()
    if open_cells > 2500:
        # Mean degree of open cells from adjacency counts (bitset ops).
        edges = (open_mask & (open_mask >> 1)).bit_count() + (
            open_mask & (open_mask >> width)
        ).bit_count()
        if 20 * edges < 21 * open_cells:  # mean degree < 2.1: corridors
            return _cell_bfs(block, width)
    size = len(block)
    front_a = 1 << (size - 1 - block.find(b"S"))
    front_b = 1 << (size - 1 - block.find(b"E"))
    visited_a = front_a
    visited_b = front_b
    avail_a = open_mask ^ front_a
    avail_b = open_mask ^ front_b
    dist_a = 0
    dist_b = 0
    # Abandon the bitset search if it runs far past the point where a
    # per-cell search would have finished; roughly half the estimated
    # per-cell cost, expressed in bitset layers.
    layer_cap = 1200 * open_cells // (rows * cols + 3000)
    layers = 0
    while True:
        front_a = (
            (front_a << 1) | (front_a >> 1) | (front_a << width) | (front_a >> width)
        ) & avail_a
        dist_a += 1
        if front_a & visited_b:
            return dist_a + dist_b
        if not front_a:
            return -1
        avail_a ^= front_a
        visited_a |= front_a
        front_b = (
            (front_b << 1) | (front_b >> 1) | (front_b << width) | (front_b >> width)
        ) & avail_b
        dist_b += 1
        if front_b & visited_a:
            return dist_a + dist_b
        if not front_b:
            return -1
        avail_b ^= front_b
        visited_b |= front_b
        layers += 2
        if layers > layer_cap:
            return _cell_bfs_bi(block, width)


def run(data):
    pos = data.find(b"\n")
    count = int(data[:pos])
    pos += 1
    answers = []
    append = answers.append
    for _ in range(count):
        space = data.find(b" ", pos)
        newline = data.find(b"\n", space)
        rows = int(data[pos:space])
        cols = int(data[space + 1 : newline])
        pos = newline + 1
        block_size = rows * (cols + 1)
        append(str(solve(rows, cols, data[pos : pos + block_size])))
        pos += block_size
    return ("\n".join(answers) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
        stem = name[:-3] if name.endswith(".in") else name
        try:
            os.makedirs("/output", exist_ok=True)
        except OSError:
            pass
        with open("/output/" + stem + ".out", "wb") as handle:
            handle.write(run(data))
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
