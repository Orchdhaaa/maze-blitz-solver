"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads the batch from /input/<id>.in, writes one line per maze to
/output/<id>.out: the minimum number of 4-directional steps from 'S' to
'E', or -1 if unreachable. Python 3.13, standard library only.

Method: a single-integer bitset BFS (one bit per cell, one spare wall bit
between rows so shifts never leak across rows) for open grids, where each
level costs a handful of big-int ops no matter how wide the frontier is.
If the search is still going after 48 levels with only a couple hundred
cells visited (or after 96 levels with at most 450), the maze is a narrow
corridor maze, where a bitset level costs the same as for a wide grid but
a plain BFS touches only the cells on the path -- so it switches to a
tight flat-array BFS over a wall-padded byte grid.
"""

import os

# '.' 'S' 'E' -> open bit 1, '#' -> wall bit 0, '\n' row separator -> 0
# (a wall bit between rows, so shifts never leak across rows).
_TAB2 = bytes.maketrans(b'.#SE\n', b'10110')


def solve_batch(data):
    """Solve one whole input file; returns the output bytes."""
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        rows = toks[i:i + r]
        i += r
        out.append(str(solve_maze(rows, r, c)))
    return ('\n'.join(out) + '\n').encode()


def solve_maze(rows, r, c):
    """Shortest S->E steps in one maze, or -1."""
    w = c + 1  # stride: one spare bit between rows
    # One big int for the whole grid: bit (r-1-row)*w + (c-1-col) is cell
    # (row, col); the spare bit at the end of each row is 0 (a wall).
    # The whole grid is translated and parsed in one C-level pass.
    blob = b'\n'.join(rows)
    grid = int(blob.translate(_TAB2), 2)
    si = blob.find(b'S')
    ei = blob.find(b'E')
    sr, sc = divmod(si, w)
    er, ec = divmod(ei, w)
    sbit = 1 << ((r - 1 - sr) * w + (c - 1 - sc))
    ebit = 1 << ((r - 1 - er) * w + (c - 1 - ec))
    cur = sbit
    vis = sbit
    d = 0
    while True:
        nxt = ((cur << 1) | (cur >> 1) | (cur << w) | (cur >> w)) & grid
        nxt &= ~vis
        if nxt & ebit:
            return d + 1
        if not nxt:
            return -1
        vis |= nxt
        cur = nxt
        d += 1
        if d == 48:
            if vis.bit_count() <= 200:
                return bfs_bytes(rows, r, c)
        elif d == 96:
            if vis.bit_count() <= 450:
                return bfs_bytes(rows, r, c)


def bfs_bytes(rows, r, c):
    """Plain layer BFS over a wall-padded byte grid (corridor mazes).

    Visited cells are marked in place as '#' (35) in the single grid
    array, so each neighbour needs one check; reaching 'E' is detected
    once per level by looking at E's own cell.
    """
    stride = c + 2
    wall = b'#' * stride
    g = bytearray(wall + b''.join(b'#' + row + b'#' for row in rows) + wall)
    s = e = 0
    for row_i, row in enumerate(rows):
        si = row.find(b'S')
        if si >= 0:
            s = (row_i + 1) * stride + si + 1
        ei = row.find(b'E')
        if ei >= 0:
            e = (row_i + 1) * stride + ei + 1
    g[s] = 35
    cur = [s]
    d = 0
    while cur:
        nxt = []
        ap = nxt.append
        d += 1
        for cell in cur:
            nb = cell - 1
            if g[nb] != 35:
                g[nb] = 35
                ap(nb)
            nb = cell + 1
            if g[nb] != 35:
                g[nb] = 35
                ap(nb)
            nb = cell - stride
            if g[nb] != 35:
                g[nb] = 35
                ap(nb)
            nb = cell + stride
            if g[nb] != 35:
                g[nb] = 35
                ap(nb)
        if g[e] == 35:
            return d
        cur = nxt
    return -1


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith('.in'):
            continue
        with open(os.path.join(in_dir, name), 'rb') as f:
            data = f.read()
        res = solve_batch(data)
        with open(os.path.join(out_dir, name[:-3] + '.out'), 'wb') as f:
            f.write(res)


if __name__ == '__main__':
    main()
