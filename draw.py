"""Straight-line drawings of lace grounds that repeat without bends.

Every arc is a spring; the springs pull the repeat into rest (one linear system). By Tutte's theorem on the torus (Gortler, Gotsman and
Thurston 2006) the picture has no crossings, straight arcs and convex holes, whatever positive strengths the springs have.
All springs equal and a repeat of the shape in which the springs pull equally in all directions: the natural picture.

Two kinds of ground. The directed circuits of the repeat go somewhere (X repeats to the right, Y down). If all these directions lie on one side
of a line, then "down" can be chosen so that every arc goes down (kind D). If not, there are two circuits in opposite
directions: rows, worked to the left and to the right in turn, by a pair that travels sideways (kind R). For kind R no picture has all arcs going down.
(kind_of() splits them once more: in some the rows branch, and then a pair even has to go up somewhere: kind U.)
For kind D: if an arc does not go down in the natural picture, choose drops d > 0 that fit together, and springs of strength 1/d.
Two arcs come in and two go out at every stitch, so up and down are in balance, these heights are the solution, and every arc goes down.

    python3 draw.py check N     draws all prime grounds with up to N stitches (mirrored and upside down ones counted once), checks them
"""
import sys, math
from count import *

def curves(nxt, n):
    """The touching circuits from left to right. An arc that arrives at a stitch on its left side belongs to the circuit on the left of it."""
    seen, out = {}, []
    for v in range(n):
        for s in 'lr':
            if (v, s) in seen: continue
            c, x = [], (v, s)
            while x not in seen: seen[x] = len(out); c.append(x); x = nxt[x]
            out.append(c)
    order, i = [], 0
    while i not in order:
        order.append(i); i = seen[next(v for v, s in out[i] if s == 'l'), 'r']
    assert len(order) == len(out)
    return [out[i] for i in order]

def lifted(nxt, n):
    """arcs: (v, w, side it leaves v, side it arrives, X, Y): w lies X repeats to the right and Y repeats further down."""
    cs = curves(nxt, n); m = len(cs); col = {}                       # col[v] = (column, number in it): column i is right of curve i
    size = [sum(s == 'l' for v, s in c) for c in cs]; index = {}; arcs = []; delta = None
    for i, c in enumerate(cs):
        if i == 0: base = next(k for k, (v, s) in enumerate(c) if s == 'r')          # any stitch on the left side of curve 0
        else: base = next(k for k, (v, s) in enumerate(c) if s == 'r' and index[v] == (i - 1, 0))
        run = c[base:] + c[:base]; l = r = 0; place = []
        for v, s in run:
            if s == 'r': place.append((v, i - 1, l)); l += 1
            else: place.append((v, i, r)); index[v] = (i, r); r += 1
        assert r == size[i] and l == size[i - 1]
        arcs.append((run, place))
    # the stitches left of curve 0 are those of the last column, one repeat to the left, their numbers shifted
    run, place = arcs[0]; first = place[0][0]; assert index[first][0] == m - 1; delta = index[first][1]
    out = []
    for i, (run, place) in enumerate(arcs):
        k = len(run)
        for p in range(k):
            def where(p):
                v, c, j = place[p % k]; X = 0; up = p // k
                if i == 0 and c == -1: j += delta; X = -1; c = m - 1
                a = size[c]; assert j % a == index[v][1]
                return v, X, j // a + up
            v, X1, Y1 = where(p); w, X2, Y2 = where(p + 1)
            out.append((v, w, run[p][1], run[(p + 1) % k][1], X2 - X1, Y2 - Y1))
    return out, m

def gauss(A, B):
    n = len(A); M = [list(map(float, A[i])) + list(map(float, B[i])) for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]; q = M[c][c]
        M[c] = [x / q for x in M[c]]
        for r in range(n):
            if r != c and M[r][c]: q = M[r][c]; M[r] = [x - q * y for x, y in zip(M[r], M[c])]
    return [row[n:] for row in M]

def rest(arcs, n, weight):
    """Position of every stitch in units of the repeat, for springs of the given strengths (stitch 0 at the origin)."""
    if n == 1: return [(0.0, 0.0)]
    A = [[0.0] * n for _ in range(n)]; B = [[0.0, 0.0] for _ in range(n)]
    for (v, w, s, t, X, Y), c in zip(arcs, weight):
        A[v][v] += c; A[v][w] -= c; B[v][0] += c * X; B[v][1] += c * Y
        A[w][w] += c; A[w][v] -= c; B[w][0] -= c * X; B[w][1] -= c * Y
    x = gauss([r[1:] for r in A[1:]], B[1:]); return [(0.0, 0.0)] + [tuple(p) for p in x]

def shape(arcs, pos, weight):
    """The repeat (u to the right, v straight down) for which the springs pull equally in all directions, area = number of stitches."""
    a = b = c = 0.0
    for (v, w, s, t, X, Y), k in zip(arcs, weight):
        dx = pos[w][0] + X - pos[v][0]; dy = pos[w][1] + Y - pos[v][1]; a += k * dx * dx; b += k * dx * dy; c += k * dy * dy
    det = a * c - b * b; g = (det ** 0.5)                     # metric of the repeat: inverse of the energy matrix
    guu, guv, gvv = c / g, -b / g, a / g
    H = gvv ** 0.5; S = guv / H; W = (guu - S * S) ** 0.5; f = len(pos) ** 0.5
    return (W * f, S * f), (0.0, H * f)

def place(pos, u, v): return [(x * u[0] + y * v[0], x * u[1] + y * v[1]) for x, y in pos]

def vectors(arcs, xy, u, v):
    return [(xy[w][0] + X * u[0] + Y * v[0] - xy[a][0], xy[w][1] + X * u[1] + Y * v[1] - xy[a][1]) for a, w, s, t, X, Y in arcs]

def heights(arcs, n, slope):
    """Whole-number levels, every arc at least one level down, the period H as small as possible, the shift S of the repeat to the right
    as near as possible to the slope S/H of the natural picture. Longest paths; a round that never settles means: not possible."""
    for H in range(1, 6 * n + 2):
        for S in sorted(range(math.floor(slope * H) - H, math.ceil(slope * H) + H + 1), key=lambda k: abs(k - slope * H)):
            y = [0] * n
            for _ in range(n + 1):
                ch = False
                for a, w, s, t, X, Y in arcs:
                    z = y[a] + 1 - X * S - Y * H
                    if z > y[w]: y[w] = z; ch = True
                if not ch: return y, S, H
    raise ValueError('no levels found')

def circuits(arcs, n):
    """The classes (X, Y) of all simple directed circuits."""
    go = [[] for _ in range(n)]; out = set()
    for a, w, s, t, X, Y in arcs: go[a].append((w, X, Y))
    def walk(root, v, X, Y, used):
        for w, x, y in go[v]:
            if w == root: out.add((X + x, Y + y))
            elif w > root and w not in used: walk(root, w, X + x, Y + y, used | {w})
    for r in range(n): walk(r, r, 0, 0, {r})
    assert (0, 0) not in out, 'a contractible circuit'
    return out

def rows(cl):
    """Kind R: the classes do not lie strictly on one side of a line. In the torus this happens only with a pair c and -c (disjoint circuits
    are parallel); any other way of filling the plane would need three circuits that surround 0, and is looked for, too."""
    opposite = any((-x, -y) in cl for x, y in cl)
    ang = sorted(math.atan2(y, x) for x, y in cl); gaps = [(ang[(i + 1) % len(ang)] - ang[i]) % (2 * math.pi) for i in range(len(ang))]
    wide = len(cl) == 1 or max(gaps) > math.pi + 1e-9
    assert opposite == (not wide), 'neither of the two kinds'
    return opposite

def flat(arcs, n):
    """The arcs that lie on a circuit whose opposite is there, too. If no arc goes up, all of these are level."""
    go = [[] for _ in range(n)]; walks = []
    for i, (a, w, s, t, X, Y) in enumerate(arcs): go[a].append((w, X, Y, i))
    def walk(root, v, X, Y, used, path):
        for w, x, y, i in go[v]:
            if w == root: walks.append(((X + x, Y + y), path + [i]))
            elif w > root and w not in used: walk(root, w, X + x, Y + y, used | {w}, path + [i])
    for r in range(n): walk(r, r, 0, 0, {r}, [])
    cl = {c for c, _ in walks}
    return {i for (x, y), p in walks if (-x, -y) in cl for i in p}

def kind_of(arcs, n):
    """D: can be drawn with every arc going down. R: not, but with level rows and nothing going up.
    U: some arc has to go up, because two level circuits would share a stitch and then part."""
    if not rows(circuits(arcs, n)): return 'D'
    f = flat(arcs, n); starts = [arcs[i][0] for i in f]
    return 'R' if len(starts) == len(set(starts)) else 'U'

def levels(arcs, n, f):
    """For kind R. Whole-number heights: drop 0 on the arcs in f, at least 1 on the others, and the class of the level rows."""
    cl = circuits(arcs, n); X, Y = next((x, y) for x, y in sorted(cl) if (-x, -y) in cl)
    for t in range(1, 6 * n + 2):
        for X, Y in ((X, Y), (-X, -Y)):
            S, H = -Y * t, X * t; y = [0] * n
            for _ in range(2 * n + 2):
                ch = False
                for i, (a, w, s, r, P, Q) in enumerate(arcs):
                    z = y[a] + (i not in f) - P * S - Q * H
                    if z > y[w]: y[w] = z; ch = True
                    if i in f and y[w] + P * S + Q * H > y[a]: y[a] = y[w] + P * S + Q * H; ch = True
                if not ch: return y, S, H, X, Y
    raise ValueError('no levels found')

def level_rows(arcs, n):
    """A drawing in which the rows are level and every other arc goes down (Theorem 3 c): springs of strength 1 / drop, 1 on the rows.
    The repeat gets a new basis: u along the rows, v somewhere down. -> arcs, xy, u, v, drops"""
    f = flat(arcs, n); y, S, H, X, Y = levels(arcs, n, f); drop = [y[b] + P * S + Q * H - y[a] for a, b, s, t, P, Q in arcs]
    assert all((d == 0) == (i in f) and d >= 0 for i, d in enumerate(drop))
    p, q = next((p, q) for k in range(1, 4 * n + 2) for p in range(-k, k + 1) for q in range(-k, k + 1) if X * q - Y * p == 1)
    new = [(a, b, s, t, P * q - Q * p, Q * X - P * Y) for a, b, s, t, P, Q in arcs]; w = [1 / d if d else 1.0 for d in drop]
    pos = rest(new, n, w); u, v = shape(new, pos, w); k = math.hypot(*u); c, s = u[0] / k, u[1] / k          # turned until the rows are level
    u, v = (k, 0.0), (v[1] * s, v[1] * c); m = round(v[0] / u[0])
    if m: new = [(a, b, x, t, P + m * Q, Q) for a, b, x, t, P, Q in new]; v = (v[0] - m * u[0], v[1]); pos = rest(new, n, w)
    xy = place(pos, u, v); unit = v[1] / (p * S + q * H)
    assert all(abs(d[1] - e * unit) < 1e-7 for d, e in zip(vectors(new, xy, u, v), drop)), 'the heights are not the rest position'
    return new, xy, u, v, drop

def drawing(nxt, n):
    arcs, m = lifted(nxt, n); w = [1.0] * len(arcs); pos = rest(arcs, n, w); u, v = shape(arcs, pos, w); xy = place(pos, u, v)
    vec = vectors(arcs, xy, u, v); kind = kind_of(arcs, n); way = 'equal springs'
    if kind == 'D' and min(d[1] for d in vec) <= 0.02:
        y, S, H = heights(arcs, n, u[1] / v[1]); way = 'chosen drops'
        drop = [y[b] + X * S + Y * H - y[a] for a, b, s, t, X, Y in arcs]; w = [1 / d for d in drop]
        pos = rest(arcs, n, w); u, v = shape(arcs, pos, w)
        W = u[0] / v[1] * H; xy = [(p[0] * W, p[0] * S + p[1] * H) for p in pos]; u, v = (W, S), (0.0, H)       # exactly these heights
        assert all(abs(d[1] - e) < 1e-7 for d, e in zip(vectors(arcs, xy, u, v), drop)), 'heights are not the rest position'
    if kind == 'R' and min(d[1] for d in vec) < -1e-9: arcs, xy, u, v, _ = level_rows(arcs, n); way = 'level rows'
    return arcs, m, xy, u, v, kind, way

def check(arcs, n, xy, u, v, kind):
    """No crossings: the arcs leave every stitch in the right order round it, once round, and every hole is strictly convex. All arcs go down."""
    vec = vectors(arcs, xy, u, v); out = {}; into = {}
    for (a, w, s, t, X, Y), d in zip(arcs, vec): out[a, s] = (w, t, d); into[w, t] = (a, s, d)
    lo = min(d[1] for d in vec)
    if kind != ('D' if lo > 1e-9 else 'R' if lo > -1e-9 else 'U'): return 'arcs down or not: not as the kind says'
    ang = lambda d: math.atan2(d[1], d[0])
    for x in range(n):
        ring = [out[x, 'r'][2], out[x, 'l'][2], tuple(-c for c in into[x, 'l'][2]), tuple(-c for c in into[x, 'r'][2])]
        turn = [(ang(ring[(i + 1) % 4]) - ang(ring[i])) % (2 * math.pi) for i in range(4)]
        if min(turn) < 1e-6 or abs(sum(turn) - 2 * math.pi) > 1e-6: return 'order round a stitch'
    # holes: below stitch x, between its two arcs: left border goes down on the right sides ... until both meet
    total = 0
    for x in range(n):
        L = [out[x, 'l']]; R = [out[x, 'r']]
        while L[-1][1] != 'l': L.append(out[L[-1][0], 'r'])        # arriving on the right side of a stitch: go on by its right arc
        while R[-1][1] != 'r': R.append(out[R[-1][0], 'l'])
        if L[-1][0] != R[-1][0]: return 'a hole does not close'
        poly = [d for _, _, d in R] + [tuple(-c for c in d) for _, _, d in reversed(L)]; total += len(poly)
        if abs(sum(p[0] for p in poly)) > 1e-6 or abs(sum(p[1] for p in poly)) > 1e-6: return 'a hole does not close'
        if len(poly) < 3: return 'a hole with two sides'
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            if p[0] * q[1] - p[1] * q[0] <= 1e-9: return 'a hole is not convex'
    return 'good' if total == 4 * n else 'sides'

if __name__ == '__main__':
    from collections import Counter
    for n in range(1, int(sys.argv[2]) + 1):
        cl = brute(n)[4]; res = Counter()
        for c in cl:
            arcs, m, xy, u, v, kind, way = drawing(decode(c), n); res[kind, way, check(arcs, n, xy, u, v, kind)] += 1
        print(n, len(cl), dict(res), flush=True)
