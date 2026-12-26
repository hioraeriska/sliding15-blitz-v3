import os
import sys
import zlib
from base64 import b64decode

GROUPS = ((1, 2, 5, 6, 9), (3, 4, 7, 8, 12), (10, 11, 13, 14, 15))
GOAL = sum(t << (4 * (t - 1)) for t in range(1, 16))
TCELL = [(p % 4) * 4 + p // 4 for p in range(16)]

MD = [0] * 256
for _t in range(16):
    for _p in range(16):
        MD[_t * 16 + _p] = abs((_t - 1) // 4 - _p // 4) + abs((_t - 1) % 4 - _p % 4) if _t else 0

NB = []
for _b in range(16):
    _r, _c = divmod(_b, 4)
    _ns = []
    if _r > 0:
        _ns.append((_b - 4, 4 * (_b - 4)))
    if _r < 3:
        _ns.append((_b + 4, 4 * (_b + 4)))
    if _c > 0:
        _ns.append((_b - 1, 4 * (_b - 1)))
    if _c < 3:
        _ns.append((_b + 1, 4 * (_b + 1)))
    NB.append(tuple(_ns))

SLOT = {}
for _gi, _g in enumerate(GROUPS):
    for _i, _t in enumerate(_g):
        SLOT[_t] = (_gi, 4 * _i + 2)

# A table index packs the blank row in the low two bits, then the five
# group tile positions in nibbles above it.  DELTA gives, for a tile
# sliding into the blank, the Manhattan change and the six index
# changes (three groups, then the same three under transpose mirror).
DELTA = [None] * 4096
for _t in range(1, 16):
    _gr, _gc = divmod(_t - 1, 4)
    _tt = _gc * 4 + _gr + 1
    _gi, _sh = SLOT[_t]
    _gi2, _sh2 = SLOT[_tt]
    for _blank in range(16):
        for _nb, _ in NB[_blank]:
            _dc = [_nb // 4 - _blank // 4] * 3
            _dc[_gi] += (_blank - _nb) << _sh
            _tb, _tnb = TCELL[_blank], TCELL[_nb]
            _dc2 = [_tnb // 4 - _tb // 4] * 3
            _dc2[_gi2] += (_tb - _tnb) << _sh2
            DELTA[(_t * 16 + _blank) * 16 + _nb] = (
                MD[_t * 16 + _blank] - MD[_t * 16 + _nb],
                _dc[0], _dc[1], _dc[2], _dc2[0], _dc2[1], _dc2[2],
            )

TAB0 = TAB1 = TAB2 = None


def load_tables():
    global TAB0, TAB1, TAB2
    if TAB0 is not None:
        return
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tables.txt"), "rb") as fh:
        lines = fh.read().split()
    TAB0 = zlib.decompress(b64decode(lines[0]))
    TAB1 = zlib.decompress(b64decode(lines[1]))
    TAB2 = zlib.decompress(b64decode(lines[2]))


def initial_state(board):
    pos = [0] * 16
    for p, t in enumerate(board):
        pos[t] = p
    md = 0
    for t in range(1, 16):
        md += MD[t * 16 + pos[t]]
    tabs = (TAB0, TAB1, TAB2)
    codes = [0] * 6
    esums = [0, 0]
    pp = [0] * 16
    for t in range(16):
        tt = ((t - 1) % 4) * 4 + (t - 1) // 4 + 1 if t else 0
        pp[tt] = TCELL[pos[t]]
    for reading, src in enumerate((pos, pp)):
        total = 0
        for gi, g in enumerate(GROUPS):
            code = src[0] // 4
            for i, t in enumerate(g):
                code |= src[t] << (4 * i + 2)
            codes[reading * 3 + gi] = code
            total += tabs[gi][code]
        esums[reading] = total
    bint = 0
    for p, t in enumerate(board):
        bint |= t << (4 * p)
    start = (bint, pos[0], -1, 0, md,
             codes[0], codes[1], codes[2], codes[3], codes[4], codes[5],
             esums[0], esums[1])
    return start, md + 2 * max(esums)


def solve(board):
    load_tables()
    start, h = initial_state(board)
    buckets = [[[] for _ in range(90)] for _ in range(160)]
    buckets[h][0].append(start)
    closed = {start[0]: 0}
    cget = closed.get
    f = h
    curg = 0
    tab0, tab1, tab2, delta, nbtab = TAB0, TAB1, TAB2, DELTA, NB
    goal = GOAL
    while True:
        while not buckets[f][curg]:
            if curg > 0:
                curg -= 1
                continue
            f += 1
            curg = 89
            while curg > 0 and not buckets[f][curg]:
                curg -= 1
        node = buckets[f][curg].pop()
        (bint, blank, prev, g, md, c0, c1, c2, c3, c4, c5, es0, es1) = node
        if cget(bint, 999) < g:
            continue
        if bint == goal:
            return g
        ng = g + 1
        bshift = 4 * blank
        for nb, nbshift in nbtab[blank]:
            if nb == prev:
                continue
            t = (bint >> nbshift) & 15
            nbint = bint + (t << bshift) - (t << nbshift)
            if cget(nbint, 999) <= ng:
                continue
            closed[nbint] = ng
            dmd, dc0, dc1, dc2, dc3, dc4, dc5 = delta[(t * 16 + blank) * 16 + nb]
            nmd = md + dmd
            nc0 = c0 + dc0
            nc1 = c1 + dc1
            nc2 = c2 + dc2
            nc3 = c3 + dc3
            nc4 = c4 + dc4
            nc5 = c5 + dc5
            nes0 = tab0[nc0] + tab1[nc1] + tab2[nc2]
            nes1 = tab0[nc3] + tab1[nc4] + tab2[nc5]
            nf = ng + nmd + 2 * (nes0 if nes0 >= nes1 else nes1)
            buckets[nf][ng].append(
                (nbint, nb, blank, ng, nmd, nc0, nc1, nc2, nc3, nc4, nc5, nes0, nes1))
            if nf < f:
                f = nf
                curg = ng
            elif nf == f and ng > curg:
                curg = ng


def solve_easy(board, md):
    # Manhattan-only A* for near-solved boards; avoids loading tables.
    import heapq

    pos = [0] * 16
    for p, t in enumerate(board):
        pos[t] = p
    bint = 0
    for p, t in enumerate(board):
        bint |= t << (4 * p)
    heap = [(md, 0, bint, pos[0], -1, md)]
    closed = {bint: 0}
    while heap:
        _f, neg_g, bint, blank, prev, md = heapq.heappop(heap)
        g = -neg_g
        if bint == GOAL:
            return g
        ng = g + 1
        for nb, nbshift in NB[blank]:
            if nb == prev:
                continue
            t = (bint >> nbshift) & 15
            nbint = bint + (t << (4 * blank)) - (t << nbshift)
            if closed.get(nbint, 999) <= ng:
                continue
            closed[nbint] = ng
            nmd = md + MD[t * 16 + blank] - MD[t * 16 + nb]
            heapq.heappush(heap, (ng + nmd, -ng, nbint, nb, blank, nmd))


def board_md(board):
    pos = [0] * 16
    for p, t in enumerate(board):
        pos[t] = p
    return sum(MD[t * 16 + pos[t]] for t in range(1, 16))


def main():
    in_dir = "/input"
    names = []
    if os.path.isdir(in_dir):
        names = [n for n in sorted(os.listdir(in_dir)) if n.endswith(".in")]
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
        name = None
    nums = [int(x) for x in data.split()]
    answers = []
    for i in range(0, len(nums) - 15, 16):
        board = nums[i:i + 16]
        md = board_md(board)
        if md <= 22:
            answers.append(str(solve_easy(board, md)))
        else:
            answers.append(str(solve(board)))
    text = "\n".join(answers)
    if text:
        text += "\n"
    if name is not None:
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
