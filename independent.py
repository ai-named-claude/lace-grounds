"""Independent count, not using the ring of curves: all pairings of out-darts with in-darts, any rotation type at a vertex.
Conditions tested directly: connected, Euler characteristic 0, faces >= 3 sides, no closed directed trail of class 0.
Labelled structures / (n-1)! = marked grounds."""
import sys
from itertools import permutations, product
from math import factorial
sys.setrecursionlimit(10000)

def structure(types, perm, n):
    """dart = (v, pos) pos 0..3 clockwise. type 0: out out in in; type 1: out in out in. returns arcs[(tail dart, head dart)]"""
    outs = [(v, p) for v in range(n) for p in ((0, 1) if types[v] == 0 else (0, 2))]
    ins = [(v, p) for v in range(n) for p in ((2, 3) if types[v] == 0 else (1, 3))]
    return [(outs[i], ins[perm[i]]) for i in range(2 * n)]

def faces(arcs, n):
    other = {}
    for i, (a, b) in enumerate(arcs): other[a] = (b, i, 1); other[b] = (a, i, -1)
    seen, fs = set(), []
    for d in other:
        if d in seen: continue
        f, x = [], d
        while x not in seen:
            seen.add(x); (v, p), i, s = other[x]; f.append((i, s)); x = (v, (p + 1) % 4)
        fs.append(f)
    return fs

def connected(arcs, n):
    adj = [[] for _ in range(n)]
    for (a, _), (b, _) in arcs: adj[a].append(b); adj[b].append(a)
    s, t = {0}, [0]
    while t:
        for w in adj[t.pop()]:
            if w not in s: s.add(w); t.append(w)
    return len(s) == n

def classes(arcs, fs, n):
    """a class in Z^2 for every arc, by tree and cotree (needs a torus)"""
    A = len(arcs); tree, s = set(), {0}; ch = True
    while ch:
        ch = False
        for i, ((a, _), (b, _)) in enumerate(arcs):
            if (a in s) != (b in s): tree.add(i); s |= {a, b}; ch = True
    left = {}
    for k, f in enumerate(fs):
        for i, sg in f: left.setdefault(i, []).append(k)
    co, s, ch = set(), {0}, True
    while ch:
        ch = False
        for i in range(A):
            if i in tree or i in co: continue
            a, b = left[i]
            if (a in s) != (b in s): co.add(i); s |= {a, b}; ch = True
    rest = [i for i in range(A) if i not in tree and i not in co]; assert len(rest) == 2 and len(s) == len(fs)
    c = {i: (0, 0) for i in tree}; c[rest[0]] = (1, 0); c[rest[1]] = (0, 1)
    todo = set(co)
    while todo:
        for f in fs:
            un = {i for i, sg in f if i not in c}
            if len(un) == 1:
                j = un.pop(); m = sum(sg for i, sg in f if i == j); assert abs(m) == 1
                X = sum(sg * c[i][0] for i, sg in f if i != j); Y = sum(sg * c[i][1] for i, sg in f if i != j)
                c[j] = (-X * m, -Y * m); todo.discard(j)
    for f in fs: assert sum(sg * c[i][0] for i, sg in f) == 0 == sum(sg * c[i][1] for i, sg in f)
    return [c[i] for i in range(A)]

def zero_trail(arcs, cl, n):
    """closed directed trail (no arc twice) of class 0?"""
    go = [[] for _ in range(n)]
    for i, ((a, _), (b, _)) in enumerate(arcs): go[a].append((i, b))
    def walk(root, v, X, Y, used):
        for i, w in go[v]:
            if used >> i & 1: continue
            x, y = X + cl[i][0], Y + cl[i][1]
            if w == root and x == 0 == y: return True
            if walk(root, w, x, y, used | 1 << i): return True
        return False
    return any(walk(r, r, 0, 0, 0) for r in range(n))

def directed_face(fs): return any(len({s for i, s in f}) == 1 for f in fs)

if __name__ == '__main__':
    N = int(sys.argv[1]); alt = len(sys.argv) > 2
    for n in range(1, N + 1):
        good = goodalt = digon = dis = 0
        for types in (product((0, 1), repeat=n) if alt else [(0,) * n]):
            for perm in permutations(range(2 * n)):
                arcs = structure(types, perm, n); fs = faces(arcs, n)
                if len(fs) != n or not connected(arcs, n): continue
                if directed_face(fs): bad1 = True
                else: bad1 = False
                small = min(map(len, fs)) < 3
                if n <= 4:
                    cl = classes(arcs, fs, n); bad2 = zero_trail(arcs, cl, n)
                    if bad1 != bad2: dis += 1
                    bad1 = bad2
                if bad1: continue
                if any(types): goodalt += 1
                else:
                    digon += 1; good += not small
        f = factorial(n - 1)
        print(n, 'marked, 2-sided holes allowed', digon / f, 'marked', good / f, 'with an alternating stitch', goodalt, 'Lemma 1 disagreements', dis, flush=True)
