"""A sheet with all prime grounds with up to N stitches: python3 sheet.py N OUT.html"""
import sys, math
from draw import *
HUE = ['#1f6f8b', '#c8553d', '#5b8c3e', '#7a4f9a', '#b8860b', '#444']
def picture(c, n, size=190, units=6.0, dot=2.4):
    nxt = decode(c); arcs, m, xy, u, v, kind, way = drawing(nxt, n); assert check(arcs, n, xy, u, v, kind) == 'good'
    k = size / units; out = []
    det = u[0] * v[1] - u[1] * v[0]; R = range(-14, 15)
    def inside(x, y, e=1.2): return -e < x < units + e and -e < y < units + e
    vec = vectors(arcs, xy, u, v); lines, dots = [], []
    for X in R:
        for Y in R:
            ox = X * u[0] + Y * v[0] + units / 2; oy = X * u[1] + Y * v[1] + units / 2
            for (a, w, s, t, _, _), d in zip(arcs, vec):
                x, y = xy[a][0] + ox, xy[a][1] + oy
                if inside(x, y) or inside(x + d[0], y + d[1]): lines.append(f'M{x*k:.1f} {y*k:.1f}l{d[0]*k:.1f} {d[1]*k:.1f}')
            for i in range(n):
                x, y = xy[i][0] + ox, xy[i][1] + oy
                if inside(x, y, .1): dots.append((x * k, y * k, i))
    s = f'<svg viewBox="0 0 {size} {size}" width="{size}" height="{size}"><path d="{"".join(lines)}" stroke="#555" stroke-width="1.3" fill="none"/>'
    s += ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot}" fill="{HUE[i]}"/>' for x, y, i in dots) + '</svg>'
    return s, m, kind
if __name__ == '__main__':
    N = int(sys.argv[1]); h = ['<!doctype html><meta charset="utf-8"><style>body{font:13px sans-serif;background:#fff}div{display:inline-block;margin:6px;text-align:center}svg{border:1px solid #ccc;display:block}</style>']
    for n in range(1, N + 1):
        for i, c in enumerate(brute(n)[4], 1):
            s, m, kind = picture(c, n); h.append(f'<div>{s}{n}.{i} &middot; {kind} &middot; {m} circuit{"s" * (m > 1)}</div>')
    open(sys.argv[2], 'w').write('\n'.join(h))
