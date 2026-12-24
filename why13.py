import steps
from steps import *
from fractions import Fraction as F
from collections import Counter
def every(arcs, n):
    """All assignments: assignment() with the return replaced by a list."""
    out = []; src = open('steps.py').read().split("if __name__")[0].replace("if k == len(order): return dict(vec)", "if k == len(order): OUT.append(dict(vec)); return None")
    env = {'OUT': out}; exec(src, env); env['assignment'](arcs, n, GF); return out
c = brute(6)[4][12]; arcs, m = lifted(decode(c), 6); sols = every(arcs, 6); print('assignments', len(sols)); res = Counter()
for vec in sols:
    # positions along a tree, then the two translations from the remaining arcs: X u + Y v = known
    pos = {0: ((0, 0), 0, 0)}                      # place, X, Y of the lifted copy that was reached
    ch = True
    while ch:
        ch = False
        for i, (a, w, s, t, X, Y) in enumerate(arcs):
            d = vec[i]
            if a in pos and w not in pos: (r, q), x, y = pos[a]; pos[w] = ((r + d[0], q + d[1]), x + X, y + Y); ch = True
            elif w in pos and a not in pos: (r, q), x, y = pos[w]; pos[a] = ((r - d[0], q - d[1]), x - X, y - Y); ch = True
    eq = []
    for i, (a, w, s, t, X, Y) in enumerate(arcs):
        (r, q), x, y = pos[a]; (r2, q2), x2, y2 = pos[w]; d = vec[i]
        k = (x + X - x2, y + Y - y2); g = (r + d[0] - r2, q + d[1] - q2)
        if k != (0, 0): eq.append((k, g))
        else: assert g == (0, 0)
    (a1, b1), g1 = eq[0]; (a2, b2), g2 = next(e for e in eq if e[0][0] * b1 != e[0][1] * a1); D = a1 * b2 - a2 * b1
    u = tuple(F(g1[j] * b2 - g2[j] * b1, D) for j in (0, 1)); v = tuple(F(a1 * g2[j] - a2 * g1[j], D) for j in (0, 1))
    area = u[1] * v[0] - u[0] * v[1]; cells = set()
    for (r, q), x, y in pos.values():
        p = (r - x * u[0] - y * v[0], q - x * u[1] - y * v[1]); X = (p[0] * v[1] - p[1] * v[0]) / (u[0] * v[1] - u[1] * v[0]); Y = (u[0] * p[1] - u[1] * p[0]) / (u[0] * v[1] - u[1] * v[0])
        cells.add((X % 1, Y % 1))
    res[str(area), len(cells), str(u), str(v)] += 1
for k, v in res.most_common(12): print(v, 'x area', k[0], 'different cells', k[1], 'u', k[2], 'v', k[3])
