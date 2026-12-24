"""All nets of lace.json in one picture: python3 poster.py OUT.svg [COLUMNS]"""
import sys, json, math
G = json.load(open('lace.json')); C = int(sys.argv[2]) if len(sys.argv) > 2 else 12; S, GAP, UNITS = 150, 22, 5.6; k = S / UNITS; out = []
W = C * (S + GAP) + GAP; H = math.ceil(len(G) / C) * (S + GAP + 20) + GAP
for i, g in enumerate(G):
    x0, y0 = GAP + i % C * (S + GAP), GAP + i // C * (S + GAP + 20); n = g['n']; u, v = g['u'], g['v']
    cx, cy = (sum(p[j] for p in g['p']) / n - UNITS / 2 for j in (0, 1)); p = [(x - cx, y - cy) for x, y in g['p']]; line, dot = [], []
    X = math.ceil(2 * UNITS / u[0]) + 4
    for a in range(-X, X + 1):
        mid = -a * u[1] / v[1]; Y = math.ceil(2 * UNITS / v[1]) + 1
        for b in range(math.floor(mid) - Y, math.ceil(mid) + Y + 1):
            ox, oy = a * u[0] + b * v[0], a * u[1] + b * v[1]
            for s, w, x, y, _ in g['a']:
                q = (p[s][0] + ox, p[s][1] + oy); r = (p[w][0] + ox + x * u[0] + y * v[0], p[w][1] + oy + x * u[1] + y * v[1])
                if max(q[0], r[0]) > 0 and min(q[0], r[0]) < UNITS and max(q[1], r[1]) > 0 and min(q[1], r[1]) < UNITS: line.append(f'M{q[0]*k:.1f} {q[1]*k:.1f}L{r[0]*k:.1f} {r[1]*k:.1f}')
            for x, y in p:
                if -.1 < x + ox < UNITS + .1 and -.1 < y + oy < UNITS + .1: dot.append(f'<circle cx="{(x+ox)*k:.1f}" cy="{(y+oy)*k:.1f}" r="2.6"/>')
    assert len(dot) >= 15, g['id']
    out.append(f'<svg x="{x0}" y="{y0}" width="{S}" height="{S}" viewBox="0 0 {S} {S}"><path d="{"".join(line)}" stroke="#444" stroke-width="1.5" fill="none"/><g fill="#1f6f8b">{"".join(dot)}</g></svg>'
               f'<text x="{x0+S/2}" y="{y0+S+17}" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#666">{g["id"]}</text>')
open(sys.argv[1], 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>{"".join(out)}</svg>')
