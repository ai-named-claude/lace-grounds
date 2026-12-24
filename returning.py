"""Why the formula has the form it has. From every stitch go to the top of the hole on its left, from there again, and so on.
The repeat is finite, so in the end the way runs in a circle. Call the stitches on such circles returning.
Claim: the number of grounds with n stitches, one of them marked, of which exactly k are returning, is sigma(k) * T(n, k);
and sigma(k) * C(2n, n - k), if holes with 2 sides are allowed.
    python3 returning.py N"""
import sys
from collections import Counter
from count import *

def T(n, k):
    r = {0: 1}
    for _ in range(n):
        s = Counter()
        for a, x in r.items():
            for d in (-1, 0, 1): s[a + d] += x
        r = s
    return r[k]

def returning(nxt, n):
    back = {x: v for v, x in nxt.items()}; up = {}
    for v in range(n):
        x, s = back[v, 'l']                              # up along the left arc, until a stitch is left by its right arc: the top of the hole
        while s == 'l': x, s = back[x, 'l']
        up[v] = x
    left = set(range(n))
    while True:
        new = {up[v] for v in left}
        if new == left: return left, up
        left = new

def steps_of_the_proof(nxt, n):
    """-> (m, j, k). Checks what the proof says about one ground."""
    from draw import curves
    back, up = returning(nxt, n); cs = curves(nxt, n); m = len(cs); child = {v: [] for v in range(n)}
    for c in cs:                                            # one curve: (stitch, 'r') = stitch on its left side, 'l' = on its right side
        k = next(i for i, (v, s) in enumerate(c) if s == 'r'); run = c[k:] + c[:k]
        for v, s in run:
            if s == 'r': u = v
            else: assert up[v] == u, 'not the last stitch on the left side before it'; child[u].append(v)      # in the order of work
        thin = [s for v, s in run if v in back]; assert thin == ['r', 'l'] * (len(thin) // 2), 'the returning stitches do not take turns left and right'
        assert len(thin) == 2 * len(back) // m, 'not equally many returning stitches in each column'
    assert all(sum(w in back for w in child[u]) == (u in back) for u in range(n)), 'not exactly one returning child'
    for u in range(n):                                      # a hole with 2 sides hangs below u exactly if u has no child and is not the last child
        two = nxt[u, 'l'] == (nxt[u, 'r'][0], 'l') and nxt[u, 'r'][1] == 'r'
        assert two == (not child[u] and child[up[u]][-1] != u), 'holes with 2 sides'
    return m, len(back) // m, len(back)

if __name__ == '__main__':
    for n in range(1, int(sys.argv[1]) + 1):
        seen = {canon(x, n) for x in grounds(n)}; a, b = Counter(), Counter()
        for c in seen:
            m, j, k = steps_of_the_proof(decode(c), n); x = n // symmetries(c, n); a[m, j] += x          # so many different ways to mark a stitch
            if not has_digon(decode(c), n): b[m, j] += x
        pairs = [(m, k // m) for k in range(1, n + 1) for m in divisors(k)]
        A = {(m, j): j * comb(2 * n, n - m * j) for m, j in pairs}; B = {(m, j): j * T(n, m * j) for m, j in pairs}
        by = lambda t: [sum(x for (m, j), x in t.items() if m * j == k) for k in range(1, n + 1)]
        print(n, by(b), 'and with 2-sided holes', by(a), 'as claimed, also for every number of curves' if a == A and b == B else f'NOT AS CLAIMED {A} {B}', flush=True)
