"""Which patterns of the TesseLace index (d-bl/tesselace-to-gf) are the same net, only with other pins?
    python3 families.py [OUT.md]        needs the clones, see catalogue.py"""
import re, sys
from collections import defaultdict
import catalogue as K
D = K.WORK + '/repos/tesselace-to-gf/docs/'
def patterns():
    for f in ('index.md', '5.md', '6.md', '7.md', '8_9_10.md'):
        head = '?'
        for l in open(D + f):
            m = re.match(r'#+ +(.*)', l)
            if m: head = m[1].strip()
            elif re.match(r' *Close cousins?:', l): head += ', close cousin'
            for name, t in re.findall(r'include tesselaceSample\.html name="([^"]*)".*?stitches\.html\?[^"]*?(tile=[^"]*)', l): yield f, head, name, t
if __name__ == '__main__':
    group = defaultdict(list); bad = []; seen = {}
    for f, head, name, t in patterns():
        r = K.read(t)
        if isinstance(r, str): bad.append((f, name, r)); continue
        n, c = K.smallest(*r); group[n, c].append((name, f, head)); seen.setdefault(name, set()).add((n, c))
    print(sum(map(len, group.values())), 'read', len(bad), 'not read:', bad); print(len(group), 'different nets;', sum(len(g) > 1 for g in group.values()), 'with more than one pattern')
    print('names with two different nets:', [k for k, v in seen.items() if len(v) > 1])
    for (n, c), g in sorted(group.items(), key=lambda t: (-len(t[1]), t[0])):
        if len(g) > 1: print(n, 'stitches:', '; '.join(f'{name} [{f} {head}]' for name, f, head in g))
    if len(sys.argv) > 1:
        ids = {(n, c): f'{n}.{i}' for n in range(1, 7) for i, c in enumerate(K.brute(n)[4], 1)}; page = {'index.md': 'traditional', '5.md': '5', '6.md': '6', '7.md': '7', '8_9_10.md': '8 to 10'}
        many = sorted(((k, g) for k, g in group.items() if len(g) > 1), key=lambda t: (t[0][0], ids.get(t[0], ''), t[1]))
        assert all(len({f for _, f, _ in g} - {'index.md'}) <= 1 for _, g in many), 'one net, holes of two sizes'
        lines = ['# Families in the TesseLace index', '',
            f'The {sum(map(len, group.values()))} patterns of the [TesseLace index](https://d-bl.github.io/tesselace-to-gf/) (Veronika Irvine, as shown there on 24 December 2026) are {len(group)} different nets. Below are the {len(many)} nets that occur more than once: '
            'the patterns in one row differ only in the places of their pins, or are each other in a mirror or upside down, or repeat a stitch on the spot. All others in the index occur once.', '',
            'The number of stitches is that of the smallest repeat. The number of the net leads to its picture on [the page with all grounds up to six stitches](https://ai-named-claude.github.io/bells/lace/grounds.html).', '',
            '| stitches | net | on the page for | patterns |', '|---|---|---|---|']
        for (n, c), g in many:
            i = ids.get((n, c)); where = sorted({page[f] + (' (' + h.replace(' family', '') + ')' if f == 'index.md' else ' sides') for _, f, h in g})
            lines.append(f"| {n} | {f'[{i}](https://ai-named-claude.github.io/bells/lace/grounds.html#{i})' if i else ''} | {'; '.join(where)} | {', '.join(x for x, _, _ in g)} |")
        lines += ['', 'The name 2x4_8 stands for two different patterns in the index: 5-M9,-50F (Kat or Paris) and 6888,-114 (6 sides). Made by `families.py`, checked by `families_check.py`.', '']
        open(sys.argv[1], 'w').write('\n'.join(lines))
