import itertools, numpy as np
from pysat.solvers import Solver
from enc import build
rng=np.random.default_rng(1)
# (1) exact brute force at d=3: membership of every A vs SAT result
d=3
mats=[np.array(b,dtype=np.int64).reshape(d,d) for b in itertools.product([0,1],repeat=d*d)]
trip=[T for T in mats if ((T@T@T-T)%2==0).all()]
sqz=[N for N in mats if ((N@N)%2==0).all()]
member=set(((T+N)%2).tobytes() for T in trip for N in sqz)
bad=0
for A in mats:
    e,t=build(A)
    with Solver(name='minisat22',bootstrap_with=e.cls) as s: r=s.solve()
    bad+= (r != (A.tobytes() in member))
print('d=3 brute force: #tripotent',len(trip),'#sq0',len(sqz),'#members',len(member),'of',len(mats),'mismatches',bad)
# (2) d=7: random valid pairs, fix T by assumptions -> must be SAT; perturbed T -> must be UNSAT
def rinv(n):
    while True:
        P=rng.integers(0,2,(n,n))
        # invertibility over F2 via elimination
        M=P.copy(); r=0
        for c in range(n):
            pv=[i for i in range(r,n) if M[i,c]]
            if not pv: break
            M[[r,pv[0]]]=M[[pv[0],r]]
            for i in range(n):
                if i!=r and M[i,c]: M[i]^=M[r]
            r+=1
        if r==n: return P
def inv2(P):
    n=len(P); M=np.concatenate([P%2,np.eye(n,dtype=np.int64)],1)
    for c in range(n):
        pv=[i for i in range(c,n) if M[i,c]][0]; M[[c,pv]]=M[[pv,c]]
        for i in range(n):
            if i!=c and M[i,c]: M[i]^=M[c]
    return M[:,n:]
n=7; okc=0; negc=0
for it in range(300):
    # tripotent: blocks [0],[1],[[1,1],[0,1]]-type involution, conjugated
    D=np.zeros((n,n),dtype=np.int64); i=0
    while i<n:
        k=rng.integers(0,3)
        if k==2 and i+1<n: D[i,i]=D[i+1,i+1]=1; D[i,i+1]=1; i+=2
        else: D[i,i]=k%2; i+=1
    P=rinv(n); T=(P@D@inv2(P))%2
    assert ((T@T@T-T)%2==0).all()
    # square-zero: random rank-r map K -> with im in ker
    Q=rinv(n); r=rng.integers(0,4); N0=np.zeros((n,n),dtype=np.int64)
    N0[:r, n-r:]=rng.integers(0,2,(r,r)) if r else 0
    N=(Q@N0@inv2(Q))%2; assert ((N@N)%2==0).all()
    A=(T+N)%2; e,t=build(A)
    assum=[t[a][b] if T[a,b] else -t[a][b] for a in range(n) for b in range(n)]
    with Solver(name='minisat22',bootstrap_with=e.cls) as s:
        okc+= s.solve(assumptions=assum)
        # flip one random entry of T: then check SAT iff the flipped pair still valid
        a,b=rng.integers(0,n,2); T2=T.copy(); T2[a,b]^=1; N2=(A+T2)%2
        valid=((T2@T2@T2-T2)%2==0).all() and ((N2@N2)%2==0).all()
        assum2=[t[x][y] if T2[x,y] else -t[x][y] for x in range(n) for y in range(n)]
        negc+= (s.solve(assumptions=assum2)==valid)
print('d=7 random valid pairs accepted:',okc,'/300; perturbed pairs judged correctly:',negc,'/300')
