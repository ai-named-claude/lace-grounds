"""Puts a ground on the grid of GroundForge, so that it can be opened there: every arc one of its steps, no crossings, small tile.
    python3 grid.py N PART PARTS SECONDS      writes grid-N-PART.json in LACE_WORK"""
import sys, json, os, time, math
from draw import *
import catalogue as K
STEPS = [(1, 0), (1, 1), (1, -1), (0, 1), (0, -1), (2, 0), (0, 2), (0, -2)]          # (down, right)
LETTER = {frozenset(v): k for k, v in K.SRC.items() if len(v) == 2 and v[0] != v[1]}
def cross(p, q, r, s):
    """Do the segments p-q and r-s meet anywhere but in a common end?"""
    def o(a, b, c): t = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); return (t > 0) - (t < 0)
    def on(a, b, c): return o(a, b, c) == 0 and min(a[0], b[0]) <= c[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= c[1] <= max(a[1], b[1])
    common = {p, q} & {r, s}
    if common:
        for a, b, c, d in ((p, q, r, s), (r, s, p, q)):
            for e in (a, b):
                if e not in common and on(c, d, e): return True
        return False
    if on(p, q, r) or on(p, q, s) or on(r, s, p) or on(r, s, q): return True
    return o(p, q, r) != o(p, q, s) and o(r, s, p) != o(r, s, q)
def bends(vs):
    """Squared turning along the circuits: smooth pictures first."""
    return sum(abs(math.atan2(a[1], a[0]) - math.atan2(b[1], b[0])) for a, b in vs)
def place_on_grid(nxt, n, limit, maxarea):
    arcs, m = lifted(nxt, n); t0 = time.time(); best = None
    one = [1.0] * len(arcs); uu, vv = shape(arcs, rest(arcs, n, one), one); slope = uu[1] / vv[1]          # shift of the natural picture
    order, seen = [], {0}                             # arcs in an order in which each one hangs on what is placed already
    left = list(range(len(arcs)))
    while left:
        i = next((i for i in left if arcs[i][0] in seen and arcs[i][1] in seen), None)
        if i is None: i = next(i for i in left if arcs[i][0] in seen or arcs[i][1] in seen)
        order.append(i); left.remove(i); seen |= {arcs[i][0], arcs[i][1]}
    outs = {(a, s): i for i, (a, w, s, t, X, Y) in enumerate(arcs)}; ins = {(w, t): i for i, (a, w, s, t, X, Y) in enumerate(arcs)}
    ang = lambda d: math.atan2(d[0], d[1])            # 0 = right, pi = left; down is positive
    for area in range(n, maxarea + 1):
        cand = []
        for H in range(1, area + 1):
            if area % H: continue
            W = area // H
            for S in range(math.floor((slope - 3) * H), math.ceil((slope + 3) * H) + 1): cand.append(((S, W), (H, 0)))
        cand.sort(key=lambda uv: (abs(uv[1][0] - uv[0][1]), abs(uv[0][0] - slope * uv[1][0])))
        for u, v in cand:
            pos, vec = {0: (0, 0)}, {}
            def fits(i, d):
                a, w, s, t, X, Y = arcs[i]
                j = outs[a, 'r' if s == 'l' else 'l']           # the other arc that leaves a
                if j in vec: l, r = (d, vec[j]) if s == 'l' else (vec[j], d); 
                if j in vec and not ang(l) > ang(r) + 1e-9: return False
                j = ins[w, 'r' if t == 'l' else 'l']            # the other arc that comes to w; on the left it comes from the left
                if j in vec:
                    l, r = (d, vec[j]) if t == 'l' else (vec[j], d)
                    if not ang(l) < ang(r) - 1e-9: return False
                return True
            def cls(p):
                det = u[0] * v[1] - u[1] * v[0]; x, y = p[0] * v[1] - p[1] * v[0], u[0] * p[1] - u[1] * p[0]; i, j = x // det, y // det
                return p[0] - i * u[0] - j * v[0], p[1] - i * u[1] - j * v[1]
            used = {cls((0, 0)): 0}
            def go(k):
                nonlocal best
                if time.time() - t0 > limit: return
                if k == len(order):
                    segs = [(pos[a], (pos[a][0] + vec[i][0], pos[a][1] + vec[i][1])) for i, (a, *_) in enumerate(arcs)]
                    for i, (p, q) in enumerate(segs):
                        for j in range(i, len(segs)):
                            r, s = segs[j]
                            for x in range(-4, 5):
                                for y in range(-6, 7):
                                    if i == j and (x, y) == (0, 0): continue
                                    o = (x * u[0] + y * v[0], x * u[1] + y * v[1])
                                    if abs(o[0] + r[0] - p[0]) > 4 or abs(o[1] + r[1] - p[1]) > 4: continue
                                    if cross(p, q, (r[0] + o[0], r[1] + o[1]), (s[0] + o[0], s[1] + o[1])): return
                    turn = bends([(vec[ins[x, t]], vec[outs[x, t]]) for x in range(n) for t in 'lr'])
                    xx, xy, yy = (sum(d[i] * d[j] for d in vec.values()) for i, j in ((1, 1), (0, 1), (0, 0))); tr, det = xx + yy, xx * yy - xy * xy
                    big = (tr + max(0, tr * tr - 4 * det) ** .5) / 2; long = math.log(big * big / det)         # pulled out of shape?
                    score = turn / len(arcs) + long + 0.02 * area
                    if best is None or score < best[0] - 1e-9: best = (score, dict(pos), dict(vec), u, v)
                    return
                i = order[k]; a, w, s, t, X, Y = arcs[i]; o = (X * u[0] + Y * v[0], X * u[1] + Y * v[1])
                if a in pos and w in pos:
                    d = (pos[w][0] + o[0] - pos[a][0], pos[w][1] + o[1] - pos[a][1])
                    if d in STEPS and fits(i, d): vec[i] = d; go(k + 1); del vec[i]
                    return
                for d in STEPS:
                    if not fits(i, d): continue
                    if a in pos: new, q = w, (pos[a][0] + d[0] - o[0], pos[a][1] + d[1] - o[1])
                    else: new, q = a, (pos[w][0] + o[0] - d[0], pos[w][1] + o[1] - d[1])
                    c = cls(q)
                    if c in used: continue
                    pos[new] = q; used[c] = new; vec[i] = d; go(k + 1); del vec[i], pos[new], used[c]
            go(0)
        if time.time() - t0 > limit: break
    if not best: return None
    score, pos, vec, u, v = best; H = v[0]; W = u[1]
    grid = [['-'] * W for _ in range(H)]
    for x in range(n):
        r, c = pos[x]; k = c // W; r, c = (r - k * u[0]) % H, c - k * W
        src = frozenset((-vec[ins[x, t]][0], -vec[ins[x, t]][1]) for t in 'lr'); assert grid[r][c] == '-'; grid[r][c] = LETTER[src]
    link = f"tile={','.join(map(''.join, grid))}&shiftColsSW=0&shiftRowsSW={H}&shiftColsSE={W}&shiftRowsSE={u[0] % H}"
    return link
if __name__ == '__main__':
    n, part, parts = map(int, sys.argv[1:4]); out = {}
    for i, c in enumerate(brute(n)[4], 1):
        if (i != -parts if parts < 0 else i % parts != part): continue
        t = time.time(); kind = kind_of(lifted(decode(c), n)[0], n); link = place_on_grid(decode(c), n, float(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 2 * n + 1)
        if link: r = K.read(link); assert not isinstance(r, str), (link, r); assert K.smallest(*r) == (n, c), 'another ground'
        assert not (link and kind == 'U'), (n, i, kind, link)
        out[i] = link; print(f'{n}.{i}', kind, link, f'{time.time() - t:.1f} s', flush=True)
        json.dump(out, open(f'{K.WORK}/grid-{n}-{part}.json', 'w'))
