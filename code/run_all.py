import sys, time
import numpy as np
from pysat.solvers import Solver
sys.path.insert(0, __file__.rsplit('\\', 1)[0] if '\\' in __file__ else '.')
from enc import build, extract, check_witness
from classes import classes, rep, cstr, gf_count, irreducibles, ppow, companion


def matpoly(f, A):
    n = A.shape[0]
    R = np.zeros_like(A)
    for c in f:  # Horner, high->low
        R = (R @ A) % 2
        if c:
            R = (R + np.eye(n, dtype=np.int64)) % 2
    return R


def rank2(M):
    M = M.copy() % 2
    r = 0
    rows, cols = M.shape
    for c in range(cols):
        piv = [i for i in range(r, rows) if M[i, c]]
        if not piv:
            continue
        M[[r, piv[0]]] = M[[piv[0], r]]
        for i in range(rows):
            if i != r and M[i, c]:
                M[i] ^= M[r]
        r += 1
    return r


def invariant(A, irr):
    n = A.shape[0]
    inv = []
    for f in irr:
        F = matpoly(f, A)
        P = np.eye(n, dtype=np.int64)
        for k in range(1, n + 1):
            P = (P @ F) % 2
            inv.append(rank2(P))
    return tuple(inv)


def solve(A, name='cadical153'):
    e, t = build(A)
    with Solver(name=name, bootstrap_with=e.cls) as s:
        r = s.solve()
        if r:
            T, N = extract(s.get_model(), t, A)
            assert check_witness(A, T, N), 'bad witness!'
            return True, (T, N)
    return False, None


if __name__ == '__main__':
    dmax = int(sys.argv[1])
    gfc = gf_count(dmax)
    for d in range(1, dmax + 1):
        t0 = time.time()
        cl = classes(d)
        irr = irreducibles(d)
        A_list = [rep(c) for c in cl]
        invs = set(invariant(A, irr) for A in A_list)
        assert all(A.shape == (d, d) for A in A_list)
        fails = []
        for c, A in zip(cl, A_list):
            ok, _ = solve(A)
            if not ok:
                ok2, _ = solve(A, 'glucose4')
                assert not ok2
                fails.append(cstr(c))
        print(f'd={d}: classes={len(cl)} distinct_invariants={len(invs)} genfun={gfc[d]} '
              f'fails={len(fails)} time={time.time()-t0:.1f}s', flush=True)
        for f in fails:
            print('   FAIL:', f, flush=True)
