"""Consistency check for the partial human argument (README, "What a human proof gives").

For A = C (+) [eps] in M_4(F_2), C = companion of p(x) = x^3+x^2+1, list ALL
decompositions A = T + N with T^3 = T, N^2 = 0 (brute force over all 2^16 matrices T),
and check that every one satisfies N e N != 0, where e = p(A).
"""
import itertools
import numpy as np
from classes import companion

C = companion((1, 1, 0, 1))
I4 = np.eye(4, dtype=np.int64)
for eps in (0, 1):
    A = np.zeros((4, 4), dtype=np.int64)
    A[:3, :3] = C
    A[3, 3] = eps
    e = (A @ A @ A + A @ A + I4) % 2          # p(A)
    assert ((e @ e) % 2 == e).all()           # e is idempotent (rank 1, onto ker(A+eps))
    n_dec = n_zero = 0
    for bits in itertools.product((0, 1), repeat=16):
        T = np.array(bits, dtype=np.int64).reshape(4, 4)
        if not ((T @ T @ T) % 2 == T).all():
            continue
        N = (A + T) % 2
        if not ((N @ N) % 2 == 0).all():
            continue
        n_dec += 1
        n_zero += int(((N @ e @ N) % 2 == 0).all())
    print(f"C(+)[{eps}] in M_4: #decompositions={n_dec}, #with N e N = 0: {n_zero}")
