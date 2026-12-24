"""Theorem 3 (c): every ground of kind R can be drawn with its level rows level and every other arc going down.
The construction of the proof, done for every ground of kind R with up to N stitches: heights with drop 0 on the rows and at least 1 elsewhere,
springs of strength 1/drop (1 on the rows), rest position. Checked: the heights come out again, no crossings, convex holes, nothing goes up.

    python3 levelrows.py N [FROM]"""
import sys
from collections import Counter
from draw import *

if __name__ == '__main__':
    for n in range(int(sys.argv[2]) if len(sys.argv) > 2 else 1, int(sys.argv[1]) + 1):
        res = Counter(); kinds = Counter()
        for c in brute(n)[4]:
            arcs, m = lifted(decode(c), n); k = kind_of(arcs, n); kinds[k] += 1
            if k == 'R': new, xy, u, v, drop = level_rows(arcs, n); res[check(new, n, xy, u, v, 'R')] += 1
        print(n, dict(kinds), 'kind R drawn:', dict(res), flush=True)
