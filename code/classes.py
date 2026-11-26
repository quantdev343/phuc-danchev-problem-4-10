"""Enumerate similarity classes of M_d(F_2) via primary rational canonical form.
A class = multiset of elementary divisors f^e (f monic irreducible over F_2)."""
import numpy as np
from sympy import Poly, symbols, GF
from sympy.polys.galoistools import gf_irreducible_p
from sympy.polys.domains import ZZ

x = symbols('x')


def irreducibles(maxdeg):
    out = []
    for d in range(1, maxdeg + 1):
        for low in range(2 ** d):
            coeffs = [1] + [(low >> (d - 1 - i)) & 1 for i in range(d)]  # high->low
            if gf_irreducible_p(coeffs, 2, ZZ):
                out.append(tuple(coeffs))
    return out


def pmul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            r[i + j] ^= u & v
    return tuple(r)


def ppow(f, e):
    r = (1,)
    for _ in range(e):
        r = pmul(r, f)
    return r


def partitions(n, mx=None):
    if mx is None:
        mx = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, mx), 0, -1):
        for p in partitions(n - k, k):
            yield (k,) + p


def classes(d):
    irr = irreducibles(d)

    def rec(rem, idx):
        if rem == 0:
            yield []
            return
        if idx == len(irr):
            return
        f = irr[idx]
        df = len(f) - 1
        for m in range(rem // df + 1):
            for part in partitions(m):
                for rest in rec(rem - m * df, idx + 1):
                    yield [(f, e) for e in part] + rest
    return list(rec(d, 0))


def companion(g):
    """g high->low coeffs, monic. Companion with ones on subdiagonal, last column = coeffs."""
    n = len(g) - 1
    M = np.zeros((n, n), dtype=np.int64)
    for i in range(1, n):
        M[i, i - 1] = 1
    low = list(reversed(g))  # low->high
    for i in range(n):
        M[i, n - 1] = low[i] % 2
    return M


def rep(cls):
    blocks = [companion(ppow(f, e)) for f, e in cls]
    n = sum(b.shape[0] for b in blocks)
    A = np.zeros((n, n), dtype=np.int64)
    o = 0
    for b in blocks:
        k = b.shape[0]
        A[o:o + k, o:o + k] = b
        o += k
    return A


def pstr(f):
    d = len(f) - 1
    terms = []
    for i, c in enumerate(f):
        p = d - i
        if c:
            terms.append('1' if p == 0 else ('x' if p == 1 else f'x^{p}'))
    return '+'.join(terms)


def cstr(cls):
    return ' (+) '.join(f'[{pstr(f)}]^{e}' if e > 1 else f'[{pstr(f)}]' for f, e in cls)


def gf_count(d, q=2):
    # number of similarity classes of M_n(F_q): prod_{r>=1} 1/(1-q x^r)
    # (= sum over partitions lambda of n of q^{#parts})
    c = [1] + [0] * d
    for r in range(1, d + 1):
        # multiply by 1/(1-q x^r) = sum q^k x^{rk}
        nc = c[:]
        for i in range(r, d + 1):
            nc[i] = c[i] + q * nc[i - r]
        c = nc
    return c
