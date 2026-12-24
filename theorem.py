"""The formula against the transfer matrix (count.py), also for a fixed number m of circuits.

  marked grounds with n stitches and m circuits     B(n, m) = sum over j >= 1 of j T(n, m j)
  all marked grounds with n stitches                B(n)    = sum over k of sigma(k) T(n, k)
  T(n, k) = coefficient of q^k in (q + 1 + 1/q)^n

Proof. Take m circuits in a ring, a_i contacts between circuit i and i+1. Circuit i+1 can mix its a contacts on the left with b on the
right in C(a+b-1, b) ways, once the first left one is marked. On power series the matrix C(a+b-1, b) x^a (a, b >= 1) is f(s) -> f(x/(1-s)),
constants left out. This is composition with a map that has a fixed point s0 = x/(1-s0) and there the slope q = x/(1-s0)^2, so
its eigenvalues are q, q^2, q^3, ... and the trace of its m-th power is q^m/(1-q^m), where x = q/(1+q)^2. Going round the ring counts
every ground m times over its circuits, so the sum over grounds of x^n / (number of symmetries) is
(1/m) q^m/(1-q^m) for m circuits, and -log((1-q)(1-q^2)(1-q^3)...) = sum of sigma(k)/k q^k for all together.
Doubling stitches means x = y/(1+y); without holes of two sides the variable is y = q/(1+q+q^2). Marking a stitch is y d/dy, and
Lagrange's inversion gives [y^n] y d/dy (q^k/k) = T(n, k).
"""
from count import *
def T(n):
    row = [1]
    for _ in range(n): row = [sum(row[i - d] for d in (0, 1, 2) if 0 <= i - d < len(row)) for i in range(len(row) + 2)]
    return lambda k: row[n + k] if k <= n else 0
def by_circuits(N):
    """R[m][n] with the transfer matrix, m circuits; weights 1/m and a marked stitch put in afterwards."""
    M = [[comb(a + b - 1, b) if a + b else 0 for b in range(N + 1)] for a in range(N + 1)]; out = {}
    for m in range(1, N + 1):
        tr = [0] * (N + 1)
        for a0 in range(1, N + 1):
            way = {(a0, a0): 1}
            for _ in range(m - 1):
                new = {}
                for (a, n), w in way.items():
                    for b in range(1, N - n + 1): new[b, n + b] = new.get((b, n + b), 0) + w * M[a][b]
                way = new
            for (a, n), w in way.items(): tr[n] += w * M[a][a0]
        U = [Fraction(t, m) for t in tr]
        B = [n * sum(U[k] * (-1) ** (n - k) * comb(n - 1, k - 1) for k in range(1, n + 1)) for n in range(N + 1)]
        out[m] = B
    return out
if __name__ == '__main__':
    N = 40; R, B, P = formula(N); ok = True
    for n in range(1, N + 1): t = T(n); ok &= B[n] == sum(sigma(k) * t(k) for k in range(1, n + 1))
    print('all grounds, n up to', N, ok)
    N = 16; C = by_circuits(N)
    print('by circuits, n up to', N, all(C[m][n] == sum(j * T(n)(m * j) for j in range(1, n // m + 1)) for m in range(1, N + 1) for n in range(1, N + 1)))
    print('prime grounds:', P[1:21])
