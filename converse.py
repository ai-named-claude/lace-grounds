"""Theorem 1, tested both ways. No ring of curves is assumed for the complete list (independent.py joins the arcs in all ways).
    python3 converse.py N
A. every ground of the complete list: parent by the curve = top of the hole on the left (found from the face itself); the claims of steps 2, 3;
   the criterion for holes with 2 sides of step 5, 'not the last child'; and a wrong one (next stitch of the column has the same parent), which must fail.
B. the converse of step 4, built from m, j, shift and all lists of trees: valid, returning stitches as given, all different, and
   exactly the complete list again (codes with a returning stitch as root).
"""
import sys
from collections import Counter, defaultdict
from itertools import permutations, product
from independent import structure, faces, connected, classes, zero_trail, directed_face

def T(n, k):
    r = {0: 1}
    for _ in range(n):
        s = Counter()
        for a, x in r.items():
            for d in (-1, 0, 1): s[a + d] += x
        r = s
    return r[k]
sigma = lambda k: sum(d for d in range(1, k + 1) if k % d == 0)

# positions of independent.py, clockwise: out out in in. Clockwise from out: taking 0 = first out, 1 = second out, 2 = first in, 3 = second in.
# Seen with the arcs out downwards, clockwise order is right out, left out, left in, right in. So 0 = r out, 1 = l out, 2 = l in, 3 = r in.
def to_nxt(arcs):
    O = {0: 'r', 1: 'l'}; I = {2: 'l', 3: 'r'}
    return {(a, O[p]): (b, I[q]) for (a, p), (b, q) in arcs}

def analyse(arcs, fs, n):
    """tops from the faces: a face as independent.py walks it is a list of (arc, sign); corners between successive darts"""
    other = {}
    for a, b in arcs: other[a] = b; other[b] = a
    face_of = {}; seen = set(); k = 0
    for d in other:
        if d in seen: continue
        x = d
        while x not in seen: seen.add(x); (v, p) = other[x]; face_of[v, p, (p + 1) % 4] = k; x = (v, (p + 1) % 4)      # the corner between p and p+1 at v
        k += 1
    top = defaultdict(list)
    for (v, p, q), f in face_of.items():
        if (p, q) == (0, 1): top[f].append(v)
    assert all(len(top[f]) == 1 for f in range(k)) and k == n, 'not one top for each hole'
    par_face = {v: top[face_of[v, 1, 2]][0] for v in range(n)}                       # hole on the left: between l out and l in
    size = Counter(face_of.values()); below = {v: size[face_of[v, 0, 1]] for v in range(n)}
    return par_face, below

def code(nxt, root):
    num, order, c = {root: 0}, [root], []
    for v in order:
        for s in 'lr':
            w, t = nxt[v, s]
            if w not in num: num[w] = len(num); order.append(w)
            c.append((num[w], t))
    return tuple(c), len(order)

def curves(nxt):
    seen, out = set(), []
    for x in nxt:
        if x in seen: continue
        c = []
        while x not in seen: seen.add(x); c.append(x); x = nxt[x]
        out.append(c)
    return out

def returning(par, n):
    s = set(range(n))
    while True:
        t = {par[v] for v in s}
        if t == s: return s
        s = t

def lists(size, memo={}):
    """all ordered lists of trees with this many stitches; a tree = list of its children"""
    if size not in memo:
        memo[size] = [()] if size == 0 else [((kids,) + rest) for a in range(size) for kids in lists(a) for rest in lists(size - 1 - a)]
    return memo[size]

def pairs(size): return [(b, a) for x in range(size + 1) for b in lists(x) for a in lists(size - x)]

def fillings(k, extra):
    if k == 1: yield from ((p,) for p in pairs(extra)); return
    for x in range(extra + 1):
        for p in pairs(x):
            for r in fillings(k - 1, extra - x): yield (p,) + r

def build(m, j, s, fill):
    ids = {(i, a): i * j + a for i in range(m) for a in range(j)}; kids = {}; col = {v: i for (i, a), v in ids.items()}; new = [m * j]
    def plant(tree, c):
        v = new[0]; new[0] += 1; col[v] = c % m; kids[v] = [plant(x, c + 1) for x in tree]; return v
    for (i, a), v in ids.items():
        b, f = fill[v]; r = ids[i + 1, a] if i < m - 1 else ids[0, (a + s) % j]
        kids[v] = [plant(x, i + 1) for x in b] + [r] + [plant(x, i + 1) for x in f]
    n = new[0]; order = [[ids[i, a] for a in range(j)] for i in range(m)]
    for _ in range(n + 1): order = [[w for u in order[i - 1] for w in kids[u] ] for i in range(m)]
    # is it stable, as cyclic orders?
    nxt_order = [[w for u in order[i - 1] for w in kids[u]] for i in range(m)]
    for x, y in zip(order, nxt_order):
        assert len(set(x)) == len(x) == len(y); r = y.index(x[0]); assert y[r:] + y[:r] == x, 'order not determined'
    nxt = {}
    for i in range(m):
        seq = []
        for u in order[i - 1]: seq.append((u, 'r')); seq += [(w, 'l') for w in kids[u]]
        for p in range(len(seq)): nxt[seq[p]] = seq[(p + 1) % len(seq)]
    assert len(nxt) == 2 * n and sorted(map(len, order)) == sorted(Counter(col.values()).values())
    return nxt, n, m * j

if __name__ == '__main__':
    for n in range(1, int(sys.argv[1]) + 1):
        full = {True: set(), False: set()}; printed_wrong = right_wrong = parent_wrong = struct = 0; first = None; ms = Counter()
        for perm in permutations(range(2 * n)):
            arcs = structure((0,) * n, perm, n); fs = faces(arcs, n)
            if len(fs) != n or not connected(arcs, n) or directed_face(fs): continue
            nxt = to_nxt(arcs); par_face, below = analyse(arcs, fs, n); cs = curves(nxt); m = len(cs); ms[m] += 1
            par, kids = {}, {v: [] for v in range(n)}
            colnext = {}
            for c in cs:
                k0 = next(i for i, (v, s) in enumerate(c) if s == 'r'); run = c[k0:] + c[:k0]
                for v, s in run:
                    if s == 'r': u = v
                    else: par[v] = u; kids[u].append(v)
                right = [v for v, s in run if s == 'l']
                for i, v in enumerate(right): colnext[v] = right[(i + 1) % len(right)]
            parent_wrong += par != par_face
            R = returning(par, n)
            for c in cs:                                                             # taking turns
                thin = [s for v, s in c if v in R]
                if any(thin[i] == thin[i - 1] for i in range(len(thin))): struct += 1
            struct += any(sum(w in R for w in kids[u]) != (u in R) for u in range(n)); struct += len(R) % m != 0
            for u in range(n):
                two = below[u] == 2
                if two != (not kids[u] and par[colnext[u]] == par[u]):
                    printed_wrong += 1
                    if first is None: first = (m, len(R), nxt, u)
                right_wrong += two != (not kids[u] and kids[par[u]][-1] != u)
            digon = min(map(len, fs)) == 2
            for r in R:
                c, l = code(nxt, r); assert l == n; full[digon].add((len(R), m, c))
        made = {True: set(), False: set()}; total = Counter(); bad = 0
        for k in range(1, n + 1):
            for m in range(1, k + 1):
                if k % m: continue
                for s in range(k // m):
                    for fill in fillings(k, n - k):
                        nxt, nn, kk = build(m, k // m, s, fill); assert nn == n
                        c, l = code(nxt, 0); bad += l != n
                        dig = any(nxt[v, 'l'] == (nxt[v, 'r'][0], 'l') and nxt[v, 'r'][1] == 'r' for v in range(n))
                        total[dig] += 1; made[dig].add((k, m, c))
        tk = Counter(k for k, m, c in made[False])
        print(f'n={n}: structures by curves {dict(ms)}; parent wrong {parent_wrong}, steps 2-3 wrong {struct}; the wrong criterion for 2-sided holes fails {printed_wrong}, "not last child" wrong {right_wrong}')
        print('   converse: built', dict(total), 'different', {d: len(x) for d, x in made.items()}, 'same as the complete list:', made == full, 'sigma T k/n', all(tk[k] * n == sigma(k) * T(n, k) * k for k in range(1, n + 1)), flush=True)
        if first and n < 4: print('   first failure of the wrong criterion: m, k, nxt, stitch =', first)
