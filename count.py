"""How many bobbin lace grounds are there with n stitches in the repeat? Two ways of counting.

A ground (Irvine and Ruskey 2014, Biedl and Irvine 2017): a digraph with two arcs in and two out at every vertex, embedded in a torus,
every face with at least 3 sides, no contractible directed circuit. Its arcs fall into circuits that touch and never cross
(Lemma 2 there). These are m parallel closed curves in a ring, and every vertex is a contact of two neighbours. So a ground is:
a ring of m curves, a_i >= 1 contacts between curve i and curve i+1, for each curve the cyclic order of its contacts to the left and right.

1. formula(): rooted grounds by a transfer matrix, then Mednykh's formula for the symmetries (only translations keep the direction).
2. brute(): all of them listed as permutations of the arcs and compared. Also up to mirror image and upside down.

    python3 count.py formula N
    python3 count.py brute N
"""
import sys
from fractions import Fraction
from itertools import combinations
from math import comb

def sigma(n): return sum(d for d in range(1, n + 1) if n % d == 0)
def divisors(n): return [d for d in range(1, n + 1) if n % d == 0]

def rooted_all(N):
    """R[n]: grounds with n contacts and one contact marked, faces with 2 sides allowed."""
    R = [0] * (N + 1)
    for a0 in range(1, N + 1):                          # contacts in the marked column
        # way[a][n]: ways after some curves, a contacts in the last column, n contacts used
        way = {(a0, a0): 1}
        while way:
            new = {}
            for (a, n), w in way.items():
                R[n] += w * a0 * comb(a + a0 - 1, a0) if False else 0
                for b in range(1, N - n + 1):
                    new[b, n + b] = new.get((b, n + b), 0) + w * comb(a + b - 1, b)
            # closing the ring: the next column is the marked one again (its contacts are counted already), a0 rotations
            for (a, n), w in way.items(): R[n] += w * comb(a + a0 - 1, a0) * a0
            way = new
    return R

def reduced(R):
    """Rooted grounds without faces of 2 sides. Every ground comes from one of these by repeating stitches: x -> x / (1 - x)."""
    N = len(R) - 1
    U = [Fraction(0)] + [Fraction(R[n], n) for n in range(1, N + 1)]    # sum over grounds of 1 / symmetries
    out = [0] * (N + 1)
    for n in range(1, N + 1):                           # coefficient of x^n in U(x / (1 + x))
        u = sum(U[k] * (-1) ** (n - k) * comb(n - 1, k - 1) for k in range(1, n + 1)); out[n] = u * n; assert out[n].denominator == 1
    return [int(x) for x in out]

def prime(B):
    """Grounds whose repeat cannot be cut into smaller repeats, not rooted: a repeat of index k has sigma(k) forms."""
    N = len(B) - 1; P = [0] * (N + 1)
    for n in range(1, N + 1):
        P[n] = B[n] - sum(P[d] * sigma(n // d) for d in divisors(n) if d < n)
    for n in range(1, N + 1): assert P[n] % n == 0
    return [P[n] // n if n else 0 for n in range(N + 1)]

def formula(N):
    R = rooted_all(N); B = reduced(R); return R, B, prime(B)

# ---------- the second way ----------
def compositions(n):
    if n == 0: yield (); return
    for a in range(1, n + 1):
        for r in compositions(n - a): yield (a,) + r

def grounds(n):
    """All grounds with n contacts, each at least once: (L, R), the next stitch down the left and the right arc,
    with the side (0 = arrives as left arc... ) at which it arrives."""
    for a in compositions(n):
        m = len(a); start = [sum(a[:i]) for i in range(m)]
        # curve i touches column i-1 on its left side and column i on its right side
        def curves(i, nxt):
            if i == m: yield dict(nxt); return
            l, r = a[i - 1], a[i]; L0, R0 = start[i - 1], start[i]
            for where in combinations(range(l + r), l):
                for shift in range(l if i == 0 else 1):         # the ring is closed at curve 0 with any rotation
                    if i and 0 not in where[:1]: continue       # curve i begins with contact 0 of the column on its left
                    seq = []; x = 0; y = 0
                    for p in range(l + r):
                        if p in where: seq.append((L0 + (x + shift) % l, 'r')); x += 1
                        else: seq.append((R0 + y, 'l')); y += 1
                    # a contact with the column on the left leaves it by its right arc, and so on
                    new = dict(nxt)
                    for p in range(l + r): new[seq[p]] = seq[(p + 1) % (l + r)]
                    yield from curves(i + 1, new)
        yield from curves(0, {})

def canon(nxt, n):
    """Smallest code of the ground over all marked stitches."""
    best = None
    for root in range(n):
        num, order, code = {root: 0}, [root], []
        for v in order:
            for s in 'lr':
                w, t = nxt[v, s]
                if w not in num: num[w] = len(num); order.append(w)
                code.append((num[w], t))
        if len(order) < n:                                  # reached only by going back as well: not possible in a torus, checked
            return None
        c = tuple(code)
        if best is None or c < best: best = c
    return best

def mirror(nxt): f = {'l': 'r', 'r': 'l'}; return {(v, f[s]): (w, f[t]) for (v, s), (w, t) in nxt.items()}
def upside(nxt): return {(w, t): (v, s) for (v, s), (w, t) in nxt.items()}
def decode(c): return {(i // 2, 'lr'[i % 2]): x for i, x in enumerate(c)}

def digon(nxt, n): return any(nxt[v, 'l'][0] == nxt[v, 'r'][0] and nxt[v, 'l'][1] == 'l' and nxt[v, 'r'][1] == 'r' and False for v in range(n))
def has_digon(nxt, n):
    """A face with 2 sides: both arcs of a stitch go to the same next stitch, the left one arriving left, and nothing in between."""
    for v in range(n):
        (a, s), (b, t) = nxt[v, 'l'], nxt[v, 'r']
        if a == b and s == 'l' and t == 'r': return True
    return False
def symmetries(c, n):
    nxt = decode(c); k = 0
    for root in range(n):
        num, order, code = {root: 0}, [root], []
        for v in order:
            for s in 'lr':
                w, t = nxt[v, s]
                if w not in num: num[w] = len(num); order.append(w)
                code.append((num[w], t))
        k += tuple(code) == c
    return k

def brute(n):
    seen = set()
    for nxt in grounds(n):
        c = canon(nxt, n); assert c is not None
        seen.add(c)
    good = [c for c in seen if not has_digon(decode(c), n)]
    rooted_a = sum(n // symmetries(c, n) for c in seen); rooted_b = sum(n // symmetries(c, n) for c in good)
    pr = [c for c in good if symmetries(c, n) == 1]
    classes = {min(canon(x, n) for x in (y, mirror(y), upside(y), upside(mirror(y)))) for y in map(decode, pr)}
    return rooted_a, rooted_b, len(good), len(pr), sorted(classes)

if __name__ == '__main__':
    N = int(sys.argv[2])
    if sys.argv[1] == 'formula':
        R, B, P = formula(N)
        print(' n  rooted, digons allowed | rooted | prime grounds')
        for n in range(1, N + 1): print(f'{n:2} {R[n]:>14} {B[n]:>14} {P[n]:>12}')
    else:
        for n in range(1, N + 1):
            a, b, g, p, cl = brute(n); print(f'n={n}: rooted {a}, without digons {b}, grounds {g}, prime {p}, up to mirror and upside down {len(cl)}', flush=True)
