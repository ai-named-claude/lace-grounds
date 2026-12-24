"""How many different nets of lines do the grounds have, if nobody says in which direction the pairs run? python3 lines.py N
Two unrolled nets are the same if one can be laid on the other stitch by stitch so that all holes have equal sizes (also in a mirror)."""
import sys
from count import *
def corners(nxt, n):
    """ring[v]: the four arc ends round v (out left, out right, in right, in left), each with (neighbour, its end there); hole[v][i]: sides of the hole between end i and i + 1."""
    P = {('o', 'l'): 0, ('o', 'r'): 1, ('i', 'r'): 2, ('i', 'l'): 3}; ring = [[None] * 4 for _ in range(n)]; hole = [[0] * 4 for _ in range(n)]
    for (v, s), (w, t) in nxt.items(): a, b = P['o', s], P['i', t]; ring[v][a] = (w, b); ring[w][b] = (v, a)
    for v in range(n):
        for i in range(4):
            k, x, j = 0, v, i                           # leave along end j, at the other end turn to the next one on the same side
            while True:
                x, j = ring[x][j]; j = (j - 1) % 4; k += 1
                if (x, j) == (v, i): break
                assert k <= 4 * n
            hole[v][i] = k                              # it comes back at end i + 1, so it is the hole between i and i + 1
    return ring, hole
def same(A, B):
    (ra, ha), (rb, hb) = A, B
    for s in (1, -1):
        for b0 in range(len(rb)):
            for r in range(4):
                done = {(0, b0, r)}; todo = [(0, b0, r)]; ok = True
                while todo and ok:
                    v, b, q = todo.pop()
                    for i in range(4):
                        k = (q + s * i) % 4
                        if ha[v][i] != hb[b][k if s == 1 else (k - 1) % 4]: ok = False; break
                        (w, j), (x, l) = ra[v][i], rb[b][k]; t = (w, x, (l - s * j) % 4)
                        if t not in done: done.add(t); todo.append(t)
                if ok: return True
    return False
if __name__ == '__main__':
    kinds = []
    for n in range(1, int(sys.argv[1]) + 1):
        for i, c in enumerate(brute(n)[4], 1):
            A = corners(decode(c), n)
            for K in kinds:
                if same(A, K[0]): K[1].append(f'{n}.{i}'); break
            else: kinds.append((A, [f'{n}.{i}']))
    print(sum(len(k[1]) for k in kinds), 'grounds,', len(kinds), 'nets of lines'); print('; '.join(' '.join(k[1]) for k in kinds if len(k[1]) > 1))
