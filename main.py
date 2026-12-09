"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads a batch of mazes and writes one shortest-path length per maze
(4-directional steps from 'S' to 'E', or -1 when unreachable).

Grading mode: reads the single test file /input/<id>.in and writes
/output/<id>.out. Local/sample mode: when no /input file exists, reads
from standard input and writes answers to standard output.

Method: breadth-first search, layer by layer, with each row held as one
Python integer bitmask (bit c-1-col is column col; open cells are 1 bits,
walls are 0). One layer costs a handful of big-int ops per row instead of
one step per frontier cell, and only rows the frontier currently touches
are scanned, so long thin corridors stay cheap while wide open grids stay
fast. Everything is exact: no heuristics, no distance estimates.
"""

import os
import sys

_TR = bytes.maketrans(b".#SE", b"1001")


def solve_maze(rows, r, c):
    """Shortest S->E distance in one maze, or -1. rows are bytes of len c."""
    grid = [int(row.translate(_TR), 2) for row in rows]
    sr = sc = er = ec = -1
    for ri, row in enumerate(rows):
        j = row.find(b"S")
        if j >= 0:
            sr, sc = ri, j
        j = row.find(b"E")
        if j >= 0:
            er, ec = ri, j
    sbit = 1 << (c - 1 - sc)
    ebit = 1 << (c - 1 - ec)

    front = [0] * r
    front[sr] = sbit
    nxt = [0] * r
    seen = front[:]
    lo = hi = sr
    dist = 0
    while True:
        dist += 1
        a = lo - 1
        if a < 0:
            a = 0
        b = hi + 1
        if b > r - 1:
            b = r - 1
        nlo = r
        nhi = -1
        for ri in range(a, b + 1):
            bits = front[ri]
            v = (bits << 1) | (bits >> 1)
            if ri > 0:
                v |= front[ri - 1]
            if ri < r - 1:
                v |= front[ri + 1]
            v &= grid[ri]
            v &= ~seen[ri]
            if v:
                nxt[ri] = v
                seen[ri] |= v
                if ri < nlo:
                    nlo = ri
                if ri > nhi:
                    nhi = ri
        for ri in range(lo, hi + 1):
            front[ri] = 0
        if nhi < 0:
            return -1
        if nxt[er] & ebit:
            return dist
        front, nxt = nxt, front
        lo, hi = nlo, nhi


def solve_all(data):
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    i = 1
    res = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        rows = toks[i:i + r]
        i += r
        res.append(str(solve_maze(rows, r, c)))
    return res


def main():
    in_path = None
    try:
        names = os.listdir("/input")
        ins = [n for n in names if n.endswith(".in")]
        if len(ins) == 1:
            in_path = "/input/" + ins[0]
    except OSError:
        pass
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        out = solve_all(data)
        stem = os.path.basename(in_path)[:-3]
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + stem + ".out", "wb") as f:
            f.write(("\n".join(out) + "\n").encode())
    else:
        data = sys.stdin.buffer.read()
        out = solve_all(data)
        sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
