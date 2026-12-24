"""Can the arcs of a ground be given GroundForge's steps at all? Every arc gets a step so that the order at every stitch is right and
every hole closes; the tile, of whatever size, would follow from that. So "none" holds for all tiles.
    python3 steps.py N"""
import sys, math
from draw import *
GF = [(1, 0), (1, 1), (1, -1), (0, 1), (0, -1), (2, 0), (0, 2), (0, -2)]
def holes(arcs, n):
    """Every hole as {arc: +1 on its right border, -1 on its left border}."""
    out = {(a, s): (i, w, t) for i, (a, w, s, t, X, Y) in enumerate(arcs)}; hs = []
    for x in range(n):
        h = {}
        for first, turn, sign in (('l', 'r', -1), ('r', 'l', 1)):
            i, w, t = out[x, first]; h[i] = h.get(i, 0) + sign
            while t != first: i, w, t = out[w, turn]; h[i] = h.get(i, 0) + sign
        hs.append(h)
    return hs
def assignment(arcs, n, steps):
    ang = lambda d: math.atan2(d[0], d[1])
    outs = {(a, s): i for i, (a, w, s, t, X, Y) in enumerate(arcs)}; ins = {(w, t): i for i, (a, w, s, t, X, Y) in enumerate(arcs)}
    hs = holes(arcs, n); order, seen = [], set()
    for h in sorted(hs, key=len):
        for i in h:
            if i not in seen: seen.add(i); order.append(i)
    order += [i for i in range(len(arcs)) if i not in seen]
    done_at = {}
    for h in hs: done_at.setdefault(max(order.index(i) for i in h), []).append(h)
    vec = {}; count = [0]
    def ok(i, d):
        a, w, s, t, X, Y = arcs[i]
        j = outs[a, 'r' if s == 'l' else 'l']
        if j in vec and not (ang(d) > ang(vec[j]) + 1e-9 if s == 'l' else ang(d) < ang(vec[j]) - 1e-9): return False
        j = ins[w, 'r' if t == 'l' else 'l']
        if j in vec and not (ang(d) < ang(vec[j]) - 1e-9 if t == 'l' else ang(d) > ang(vec[j]) + 1e-9): return False
        for x, side, mine, other in ((a, s, d, ins), (w, t, d, outs)):       # level arcs in and out on the same side of a stitch
            for tt in 'lr':
                j = other[x, tt]
                if j in vec and vec[j][0] == 0 == d[0] and vec[j][1] * d[1] < 0: return False
        return True
    def go(k):
        count[0] += 1
        if k == len(order): return dict(vec)
        i = order[k]
        for d in steps:
            if not ok(i, d): continue
            vec[i] = d
            if all(sum(q * vec[j][0] for j, q in h.items()) == 0 == sum(q * vec[j][1] for j, q in h.items()) for h in done_at.get(k, ())):
                r = go(k + 1)
                if r: return r
            del vec[i]
        return None
    return go(0), count[0]
if __name__ == '__main__':
    n = int(sys.argv[1]); more = GF + [(2, 1), (2, -1), (1, 2), (1, -2)]
    for i, c in enumerate(brute(n)[4], 1):
        arcs, m = lifted(decode(c), n); k = kind_of(arcs, n); r, tried = assignment(arcs, n, GF)
        if r is None: print(f'{n}.{i} {k}: no steps, {tried} tried', '| with knight steps too:', 'yes' if assignment(arcs, n, more)[0] else 'no', flush=True)
