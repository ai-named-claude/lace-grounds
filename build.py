"""Puts the data into the page and checks the numbers in its text: python3 build.py OUT.html"""
import json, re, sys
from count import formula
G = json.load(open('lace.json')); t = open('page.html').read()
k = {x: sum(g['kind'] == x for g in G) for x in 'DRU'}; new = [g for g in G if not g['known']]
P = formula(20)[2]
for want in (f"that hang together. There are {len(G)}.", f"All down ({k['D']})", f"Level rows ({k['R']})", f"Somewhere up ({k['U']})", f"contain {len(G) - len(new)} of the {len(G)} nets. The other {len(new)} ",
             f"{sum(1 for g in new if g['tile'])} of these {len(new)} open", f"other {sum(1 for g in G if not g['tile'])} nets", f"{k['U']} of them are the ones that go up",
             ', '.join(map(str, P[1:11])), f'{P[20]:,}'):
    assert want in ' '.join(t.split()), want
assert sorted(g['id'] for g in G if not g['tile'] and g['kind'] != 'U') == ['6.13', '6.16']
assert t.count('/*DATA*/[]') == 1
open(sys.argv[1], 'w').write(t.replace('/*DATA*/[]', json.dumps(G, separators=(',', ':'))))
print('page written, all numbers in its text agree with the data')
