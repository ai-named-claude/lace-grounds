"""Reads the pattern links of the GroundForge collections (d-bl on GitHub) and brings every pair diagram into the normal form of count.py.
    python3 catalogue.py N       which of the prime grounds with up to N stitches are there?
Needs clones of github.com/d-bl/ GroundForge, MAE-gf, tesselace-to-gf and gw-lace-to-gf in the folder LACE_WORK/repos, writes LACE_WORK/found.json."""
import re, sys, os, math
from collections import defaultdict, Counter
from count import *
WORK = os.environ.get('LACE_WORK', '.')
SRC = {'0': ((-1, 1), (0, 1)), '1': ((-1, 0), (0, 1)), '2': ((-1, -1), (0, 1)), '3': ((0, -1), (0, 1)), '4': ((-1, 0), (-1, 1)),
 '5': ((-1, -1), (-1, 1)), '6': ((0, -1), (-1, 1)), '7': ((-1, -1), (-1, 0)), '8': ((0, -1), (-1, 0)), '9': ((0, -1), (-1, -1)),
 'A': ((-2, 0), (0, 1)), 'B': ((-2, 0), (-1, 1)), 'C': ((-1, -1), (-2, 0)), 'D': ((0, -1), (-2, 0)), 'E': ((-1, 1), (0, 2)),
 'F': ((-1, 0), (0, 2)), 'G': ((-2, 0), (0, 2)), 'H': ((-1, -1), (0, 2)), 'I': ((0, -1), (0, 2)), 'J': ((0, -2), (0, 1)),
 'K': ((0, -2), (0, 2)), 'L': ((0, -2), (-1, 1)), 'M': ((0, -2), (-1, 0)), 'N': ((0, -2), (-2, 0)), 'O': ((0, -2), (-1, -1)),
 'V': ((0, -1),), 'W': ((-1, -1),), 'X': ((-1, 0),), 'Y': ((-1, 1),), 'Z': ((0, 1),)}
SRC.update({c: SRC[d] * 2 for c, d in zip('PQRST', 'VWXYZ')})

def links(repos):
    out = defaultdict(set)
    for d, _, fs in os.walk(repos):
        if '/.git' in d: continue
        for f in fs:
            if f.rsplit('.', 1)[-1] in ('md', 'html', 'js', 'svg', 'csv', 'txt') and os.path.getsize(os.path.join(d, f)) < 3e6:
                for l in re.findall(r'tile=[^"\'\s)<>\\]+', open(os.path.join(d, f), errors='replace').read()):
                    out[l.replace('&amp;', '&')].add(os.path.relpath(os.path.join(d, f), repos))
    return out

def read(link):
    """-> (nxt, n) of the repeat as it is drawn, doubled stitches and bends taken out; or a reason why not."""
    p = dict(x.split('=', 1) for x in link.split('&') if '=' in x)
    rows = [r for r in re.split(r'[^-0-9A-Za-z]+', p['tile'].upper()) if r]
    if len({len(r) for r in rows}) != 1: return 'lines of different length'
    h, w = len(rows), len(rows[0])
    try: a = (int(p['shiftRowsSW']), int(p['shiftColsSW'])); b = (int(p['shiftRowsSE']), int(p['shiftColsSE']))
    except (KeyError, ValueError): return 'no shifts given'
    det = a[0] * b[1] - a[1] * b[0]
    if det == 0: return 'shifts parallel'
    def name(r, c):                                  # class of a cell modulo the two shifts
        x, y = r * b[1] - c * b[0], a[0] * c - a[1] * r; i, j = x // det, y // det
        return r - i * a[0] - j * b[0], c - i * a[1] - j * b[1]
    cell = {}
    for r in range(h):
        for c in range(w):
            k = name(r, c)
            if cell.setdefault(k, rows[r][c]) != rows[r][c]: return 'tiles overlap and disagree'
    if len(cell) != abs(det): return 'gaps between the tiles'
    cell = {k: x for k, x in cell.items() if x != '-'}
    if any(x not in SRC for x in cell.values()): return 'unknown letter'
    ang = lambda dr, dc: math.atan2(abs(dr), dc)    # pi = from the left, 0 = from the right
    into, out = defaultdict(list), defaultdict(list)
    for k, x in cell.items():
        for e, (dr, dc) in enumerate(SRC[x]):
            s = name(k[0] + dr, k[1] + dc)
            if s not in cell: return 'an arc comes from an empty cell'
            arc = (k, e); into[k].append((-ang(dr, dc), e, arc)); out[s].append((-ang(-dr, -dc), e, arc))
    side_in, side_out = {}, {}
    for k in cell:
        if len(into[k]) != len(out[k]): return 'not as many pairs in as out'
        for side, table in ((side_in, into), (side_out, out)):
            t = sorted(table[k])
            if len(t) == 2:
                if t[0][0] == t[1][0] and t[0][2][0] != t[1][2][0]: return 'two arcs in the same direction'
                side[t[0][2]] = (k, 'l'); side[t[1][2]] = (k, 'r')
            else: side[t[0][2]] = (k, '1')
    nxt = {side_out[x]: side_in[x] for x in side_in}
    nxt = {k: v for k, v in nxt.items()}
    for k in [k for k in nxt if k[1] == '1']:        # bends: one pair in, one out
        target = nxt.pop(k)
        if target == k: return 'a loose pair'
        src = next(x for x, y in nxt.items() if y == k); nxt[src] = target
    return tidy(nxt)

def tidy(nxt):
    """Take out doubled stitches; check that it is a torus and hangs together."""
    while True:
        d = next((v for v, s in nxt if s == 'l' and nxt[v, 'l'][0] == nxt[v, 'r'][0] and nxt[v, 'l'][1] == 'l' and nxt[v, 'r'][1] == 'r'), None)
        if d is None: break
        w = nxt[d, 'l'][0]
        if w == d: return 'only one stitch, over and over'
        nxt[d, 'l'] = nxt.pop((w, 'l')); nxt[d, 'r'] = nxt.pop((w, 'r'))
    names = {v: i for i, v in enumerate(sorted({v for v, s in nxt}))}; n = len(names)
    if not n: return 'empty'
    nxt = {(names[v], s): (names[w], t) for (v, s), (w, t) in nxt.items()}
    # faces: one below every stitch when no directed circuit is contractible; the sides must add up to 4 n
    total = 0
    for x in range(n):
        for first, turn in (('l', 'r'), ('r', 'l')):
            w, t = nxt[x, first]; total += 1; k = 0
            while t != first:
                w, t = nxt[w, turn]; total += 1; k += 1
                if k > 4 * n: return 'a hole that never closes'
    if total != 4 * n: return 'not on a torus'
    seen, todo = {0}, [0]
    while todo:
        v = todo.pop()
        for (a, _), (b, _) in nxt.items():
            for x, y in ((a, b), (b, a)):
                if x == v and y not in seen: seen.add(y); todo.append(y)
    if len(seen) < n: return 'falls apart into layers or strips'
    return nxt, n

def smallest(nxt, n):
    """The smallest repeat, up to mirror image and upside down."""
    codes = {}
    for root in range(n):
        num, order, code = {root: 0}, [root], []
        for v in order:
            for s in 'lr':
                w, t = nxt[v, s]
                if w not in num: num[w] = len(num); order.append(w)
                code.append((num[w], t))
        codes[root] = tuple(code)
    kinds = {c: i for i, c in enumerate(dict.fromkeys(codes.values()))}         # same code = moved onto each other by a translation
    q = {(kinds[codes[v]], s): (kinds[codes[w]], t) for (v, s), (w, t) in nxt.items()}; n = len(kinds)
    return n, min(canon(x, n) for x in (q, mirror(q), upside(q), upside(mirror(q))))

if __name__ == '__main__':
    L = links(WORK + '/repos'); bad = Counter(); found = defaultdict(list)
    for l, where in L.items():
        r = read(l)
        if isinstance(r, str): bad[r] += 1; continue
        found[smallest(*r)].append((l, sorted(where)))
    print(len(L), 'links;', sum(map(len, found.values())), 'read, not read:', dict(bad))
    print('different grounds:', len(found), 'by number of stitches', dict(sorted(Counter(n for n, c in found).items())))
    for n in range(1, int(sys.argv[1]) + 1):
        cl = brute(n)[4]; have = [i for i, c in enumerate(cl, 1) if (n, c) in found]
        print(f'{n} stitches: {len(have)} of {len(cl)} are in the collections: {have}'); assert {c for m, c in found if m == n} <= set(cl)
    import json; json.dump([[n, c, v] for (n, c), v in found.items()], open(WORK + '/found.json', 'w'))
