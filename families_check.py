"""Checks families.py by another way: reads the original TesseLace templates (docs/tl/*/NAME.txt: where each stitch lies and where its two pairs go)
instead of the GroundForge links, and compares nets by laying one onto the other, not by a normal form. Shares no code with catalogue.py and count.py.
    python3 families_check.py"""
import os, re, math, sys
from collections import defaultdict
import families                                         # only for the grouping that is to be checked
D = families.K.WORK + '/repos/tesselace-to-gf/docs/tl/'
def template(path):
    lines = open(path).read().split('\n'); H, W = map(int, lines[0].split('\t')[1:3]); V = {}
    for t in re.findall(r'\[([-\d,]+)\]', '\n'.join(lines[1:])):
        q = list(map(int, t.split(','))); assert len(q) == 6, t; V[q[0] % W, q[1] % H] = [(q[2] - q[0], q[3] - q[1]), (q[4] - q[0], q[5] - q[1])]
    return V, W, H
def halfarcs(V, W, H):
    """Round every stitch, clockwise from the left: a list of (neighbour, its place in the neighbour's list, going out?)."""
    ends = defaultdict(list)
    for v, ds in V.items():
        for i, (dx, dy) in enumerate(ds):
            w = ((v[0] + dx) % W, (v[1] + dy) % H); assert w in V, 'an arc to nowhere'; e = (v, i)
            ends[v].append((math.atan2(dy, dx), e, 1)); ends[w].append((math.atan2(-dy, -dx), e, 0))
    ring = {v: [(e, o) for a, e, o in sorted(l)] for v, l in ends.items()}; at = {(e, o): (v, i) for v, l in ring.items() for i, (e, o) in enumerate(l)}
    assert all(len(l) == 4 for l in ring.values())
    for v, l in ends.items(): assert len({round(a, 9) for a, _, _ in l}) == 4, ('two arcs in one direction', v)
    return {v: [(at[e, 1 - o], o) for e, o in l] for v, l in ring.items()}
def same(A, B):
    """Is it the same net when both are unrolled? Lay one stitch of A onto one of B and go along the arcs: every arc must meet an arc of the same direction.
    A stitch of A may come to lie on several of B (if B's drawing shows the net more than once), so the pairs are collected, not a map."""
    a0 = next(iter(A))
    for s in (1, -1):                                   # -1: in a mirror
        for turn in (0, 1):                             # 1: all arcs reversed, that is upside down
            for b0 in B:
                for r in range(4):
                    done = {(a0, b0, r)}; todo = [(a0, b0, r)]; ok = True
                    while todo and ok:
                        v, b, r0 = todo.pop()
                        for i in range(4):
                            (w, j), o = A[v][i]; (x, k), p = B[b][(r0 + s * i) % 4]
                            if (o ^ turn) != p: ok = False; break
                            t = (w, x, (k - s * j) % 4)
                            if t not in done: done.add(t); todo.append(t)
                    if ok: return True
    return False
if __name__ == '__main__':
    files = defaultdict(list)
    for d, _, fs in os.walk(D):
        for f in fs:
            if f.endswith('.txt'): files[f[:-4], os.path.basename(d)].append(os.path.join(d, f))
    net = {}; what = defaultdict(list); skipped = []
    text = {(n, p): t for f in ('index.md', '5.md', '6.md', '7.md', '8_9_10.md') for n, p, t in re.findall(r'name="([^"]*)" path="([^"]*)".*?(tile=[^"]*)', open(families.D + f).read())}
    for (name, path), t in text.items():
        if (name, path) not in files: skipped.append((name, path)); continue
        try: net[name, path] = halfarcs(*template(files[name, path][0]))
        except AssertionError as e: skipped.append((name, path, str(e))); continue
    group = {k: families.K.smallest(*families.K.read(text[k])) for k in net}
    yes = no = 0; wrong = []
    keys = sorted(net)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            one = same(net[a], net[b]); two = group[a] == group[b]
            if one and not two: wrong.append((a, b, 'only here'))
            if two and not one: wrong.append((a, b, 'only there'))
            yes += one; no += not one
    print(len(net), 'templates read,', len(skipped), 'not:', skipped[:12]); print('pairs the same', yes, 'different', no, 'disagreements', len(wrong), wrong[:12])
