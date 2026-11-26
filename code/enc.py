"""Independent SAT encoding of  A = T + N, T^3 = T, N^2 = 0 over F_2.

Encoding (deliberately different from the earlier trip.py):
  * primary variables t[i][j] (entries of T) and s[i][j] (entries of S = T^2);
  * constraints  S = T*T,   T*S = T,   (A+T)*(A+T) = 0;
  * each F_2 inner product  sum_k x_ik y_kj  uses Tseitin AND vars, and the
    parity constraint  p_1 + ... + p_m + c = 0  is cut into pieces of at
    most 4 literals linked by fresh aux vars (each piece encoded by its
    2^(k-1) forbidden-parity clauses).
"""
import itertools
import numpy as np


class Enc:
    def __init__(self):
        self.nv = 0
        self.cls = []

    def new(self):
        self.nv += 1
        return self.nv

    def AND(self, a, b):
        # a, b are literals or Python bools (constants)
        if a is False or b is False:
            return False
        if a is True:
            return b
        if b is True:
            return a
        z = self.new()
        self.cls += [[-z, a], [-z, b], [z, -a, -b]]
        return z

    def xor_small(self, lits, parity):
        """sum(lits) = parity (mod 2), len(lits) <= 4, direct clauses."""
        k = len(lits)
        if k == 0:
            if parity:
                self.cls.append([])  # contradiction
            return
        for signs in itertools.product([0, 1], repeat=k):
            # forbid assignment where lit_i = signs[i] and parity of signs != parity
            if sum(signs) % 2 != parity:
                self.cls.append([(-l if s else l) for l, s in zip(lits, signs)])

    def xor_eq(self, terms, parity):
        """sum(terms) = parity, terms are literals or bools."""
        lits = []
        for t in terms:
            if t is True:
                parity ^= 1
            elif t is False:
                continue
            else:
                lits.append(t)
        while len(lits) > 4:
            a, b, c = lits[0], lits[1], lits[2]
            y = self.new()  # y = a+b+c
            self.xor_small([a, b, c, y], 0)
            lits = [y] + lits[3:]
        self.xor_small(lits, parity)


def lit_of(x, flip):
    """literal x xor constant flip"""
    if isinstance(x, bool):
        return x ^ bool(flip)
    return -x if flip else x


def build(A):
    A = np.asarray(A) % 2
    n = A.shape[0]
    e = Enc()
    t = [[e.new() for _ in range(n)] for _ in range(n)]
    s = [[e.new() for _ in range(n)] for _ in range(n)]
    Nl = [[lit_of(t[i][j], A[i, j]) for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(n):
            # S = T T
            e.xor_eq([e.AND(t[i][k], t[k][j]) for k in range(n)] + [s[i][j]], 0)
            # T S = T
            e.xor_eq([e.AND(t[i][k], s[k][j]) for k in range(n)] + [t[i][j]], 0)
            # N N = 0
            e.xor_eq([e.AND(Nl[i][k], Nl[k][j]) for k in range(n)], 0)
    return e, t


def extract(model, t, A):
    m = set(x for x in model if x > 0)
    n = len(t)
    T = np.array([[1 if t[i][j] in m else 0 for j in range(n)] for i in range(n)], dtype=np.int64)
    N = (np.asarray(A) + T) % 2
    return T, N


def check_witness(A, T, N):
    A = np.asarray(A) % 2
    ok = ((T + N) % 2 == A).all()
    ok &= ((T @ T @ T) % 2 == T % 2).all()
    ok &= ((N @ N) % 2 == 0).all()
    return bool(ok)


def write_dimacs(e, path):
    with open(path, "w", newline="\n") as f:  # LF on every OS, so sha256 sums are portable
        f.write(f"p cnf {e.nv} {len(e.cls)}\n")
        for c in e.cls:
            f.write(" ".join(map(str, c)) + " 0\n")
