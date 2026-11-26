"""Write DIMACS + DRUP proofs for the UNSAT instances."""
import sys, time, os
import numpy as np
from pysat.solvers import Solver
from enc import build, write_dimacs
from classes import companion

OUT = sys.argv[1]
solver = sys.argv[2] if len(sys.argv) > 2 else 'cadical153'
os.makedirs(OUT, exist_ok=True)
C = companion((1, 1, 0, 1))  # x^3+x^2+1
Cpaper = np.array([[0, 0, 1], [0, 1, 1], [1, 1, 0]])


def bd(*bs):
    n = sum(b.shape[0] for b in bs)
    A = np.zeros((n, n), dtype=np.int64)
    o = 0
    for b in bs:
        k = b.shape[0]
        A[o:o + k, o:o + k] = b
        o += k
    return A


inst = {
    'd3_C': C,
    'd3_Cpaper': Cpaper,
    'd6_CC': bd(C, C),
    'd7_CC0': bd(C, C, np.array([[0]])),
    'd7_CC1': bd(C, C, np.array([[1]])),
}
for name, A in inst.items():
    e, t = build(A)
    cnf = os.path.join(OUT, name + '.cnf')
    write_dimacs(e, cnf)
    with open(os.path.join(OUT, name + '.matrix.txt'), 'w', newline='\n') as f:
        np.savetxt(f, A, fmt='%d')
    t0 = time.time()
    with Solver(name=solver, bootstrap_with=e.cls, with_proof=True) as s:
        r = s.solve()
        print(name, 'vars', e.nv, 'clauses', len(e.cls), 'SAT' if r else 'UNSAT',
              f'{time.time()-t0:.1f}s', flush=True)
        if not r:
            pr = s.get_proof()
            with open(os.path.join(OUT, f'{name}.{solver}.drat'), 'w', newline='\n') as f:
                for line in pr:
                    f.write(line.strip() + '\n')
            print('   proof lines', len(pr), flush=True)
