"""Everything the page needs, as lace.json: python3 data.py N   (after catalogue.py)"""
import sys, json, math, os
from draw import *
import catalogue as K
from returning import returning
N = int(sys.argv[1]); tiles = json.load(open('tiles.json')); found = {}
for n, c, v in json.load(open(K.WORK + '/found.json')):
    found[n, tuple(tuple(x) for x in c)] = v
FAMILY = {'1.1': 'Diamond', '3.2': 'Bias', '3.3': 'Kat or Paris'}
def names():
    """Family names as in the headings of the TesseLace index, where a heading belongs to one ground."""
    import re
    from collections import defaultdict
    fam = defaultdict(set); head = '?'
    for l in open(K.WORK + '/repos/tesselace-to-gf/docs/index.md'):
        m = re.match(r'#+ +(.*)', l)
        if m: head = m[1].strip()
        for t in re.findall(r'stitches\.html\?[^"]*?(tile=[^"]*)', l):
            r = K.read(t)
            if not isinstance(r, str): fam[head].add(K.smallest(*r))
    return fam
def diamond(nxt, n, arcs):
    """The net of the returning stitches: along every curve from one of them to the next. [from, to, repeats across, repeats down]"""
    back = returning(nxt, n)[0]; step = {(a, s): (w, t, X, Y) for a, w, s, t, X, Y in arcs}; out = []
    for v in sorted(back):
        for s in 'lr':
            w, t, X, Y = step[v, s]
            while w not in back: w, t, x, y = step[w, t]; X += x; Y += y
            assert s != t; out.append([v, w, X, Y])          # left the stitch on one side, reaches the next one on the other: a diamond
    return out
def together(arcs, xy, u, v):
    """Every stitch in the copy nearest to stitch 0; the arcs count their repeats accordingly. Every arc keeps its length and direction."""
    near = []; det = u[0] * v[1] - u[1] * v[0]
    for x, y in xy:
        dx, dy = xy[0][0] - x, xy[0][1] - y; i0, j0 = round((dx * v[1] - dy * v[0]) / det), round((dy * u[0] - dx * u[1]) / det)
        near.append(min(((i, j) for i in range(i0 - 2, i0 + 3) for j in range(j0 - 2, j0 + 3)), key=lambda t: (t[0] * u[0] + t[1] * v[0] - dx) ** 2 + (t[0] * u[1] + t[1] * v[1] - dy) ** 2))
    new = [(x + i * u[0] + j * v[0], y + i * u[1] + j * v[1]) for (x, y), (i, j) in zip(xy, near)]
    arc2 = [(a, w, s, t, X - near[w][0] + near[a][0], Y - near[w][1] + near[a][1]) for a, w, s, t, X, Y in arcs]
    assert all(abs(p[k] - q[k]) < 1e-9 for p, q in zip(vectors(arcs, xy, u, v), vectors(arc2, new, u, v)) for k in (0, 1))
    return arc2, new
out = []; fam = names()
for n in range(1, N + 1):
    for i, c in enumerate(brute(n)[4], 1):
        nxt = decode(c); arcs, m, xy, u, v, kind, way = drawing(nxt, n); assert check(arcs, n, xy, u, v, kind) == 'good'
        f = (n / (u[0] * v[1] - u[1] * v[0])) ** 0.5; xy, u, v = [(x * f, y * f) for x, y in xy], (u[0] * f, u[1] * f), (v[0] * f, v[1] * f)       # one square unit for each stitch
        arcs, xy = together(arcs, xy, u, v); assert check(arcs, n, xy, u, v, kind) == 'good'
        which = {(a, s): k for k, cu in enumerate(curves(nxt, n)) for a, s in cu}
        q = [canon(x, n) for x in (nxt, mirror(nxt), upside(nxt), upside(mirror(nxt)))]
        sides = []
        for x in range(n):
            k = 0
            for first, turn in (('l', 'r'), ('r', 'l')):
                w, t = nxt[x, first]; k += 1
                while t != first: w, t = nxt[w, turn]; k += 1
            sides.append(k)
        links = [l for l, _ in found.get((n, c), [])]
        heads = [h for h, s in fam.items() if (n, c) in s]
        out.append(dict(id=f'{n}.{i}', n=n, m=m, kind=kind, u=u, v=v, p=xy, a=[[a, w, X, Y, which[a, s]] for a, w, s, t, X, Y in arcs],
                        holes=sorted(sides), dia=diamond(nxt, n, arcs), mirror=q[0] == q[1], flip=q[0] == q[2], turn=q[0] == q[3], tile=tiles[f'{n}.{i}'], known=len(links), family=heads))
json.dump(out, open('lace.json', 'w'), separators=(',', ':'))
from collections import Counter
print(len(out), Counter((g['n'], g['kind']) for g in out), 'not in the collections', sum(not g['known'] for g in out), 'of these with a tile', sum(1 for g in out if not g['known'] and g['tile']))
print([(g['id'], g['family']) for g in out if g['family']]); print('known without tile', [g['id'] for g in out if g['known'] and not g['tile']])
print('all symmetric ways', Counter((g['mirror'], g['flip'], g['turn']) for g in out))
