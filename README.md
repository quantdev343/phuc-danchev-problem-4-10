# $M_7(\mathbb F_2) \ne \mathcal T_7$: the smallest open case of Phuc–Danchev, Problem 4.10

**Source.** Problem 4.10 of Dang Vo Phuc and Peter V. Danchev, *A cubic obstruction to sums of tripotent and square-zero matrices*, [arXiv:2611.24594](https://arxiv.org/abs/2611.24594).

**Definition (quoted from the paper's LaTeX, eq. (2.1)).**

$$\mathcal T_d=\lbrace T+N:T,N\in\mathrm M_d(\mathbb F_2),\ T^3=T,\ N^2=0 \rbrace .$$

**What the paper proves.**
- $\mathrm M_d(\mathbb F_2)=\mathcal T_d$ for $d\in\lbrace 1,2,4,5 \rbrace$.
- $\mathrm M_d(\mathbb F_2)\neq\mathcal T_d$ whenever $3\mid d$. The obstruction is $C^{\oplus r}$, with $C$ the companion matrix of $p(x)=x^3+x^2+1$.
- The authors note that this obstruction needs $p(A)=0$, which "cannot hold over $\mathbb F_2$ when $3\nmid d$".

**Problem 4.10.**

> Determine all integers $d\geq7$ with $3\nmid d$ for which
> $$\mathrm M_d(\mathbb F_2)=\mathcal T_d.$$
> In particular, determine which orders $d=8n+4$, with $n\geq2$ and $n\not\equiv1\pmod3$, satisfy this equality.

## Result

> **Theorem (computer-proved).** $\mathrm M_7(\mathbb F_2)\neq\mathcal T_7$. More precisely, $\mathrm M_7(\mathbb F_2)$ has 350 similarity classes, and $A\notin\mathcal T_7$ exactly for the two classes
> $$A \sim C\oplus C\oplus[0] \qquad\text{and}\qquad A\sim C\oplus C\oplus[1],\qquad C = C(x^3+x^2+1).$$

So $d=7$, the smallest case of Problem 4.10, is **not** one of the orders with equality. The same computation gives the full classification for every $d\le 7$:

| $d$ | classes | failing classes |
|---|---|---|
| 1 | 2 | none |
| 2 | 6 | none |
| 3 | 14 | $C$ |
| 4 | 34 | none |
| 5 | 74 | none |
| 6 | 166 | $C\oplus C$ **only** |
| 7 | 350 | $C\oplus C\oplus[0]$ and $C\oplus C\oplus[1]$ |

- The rows $d\le 5$, the $d=3$ criterion and the failure of $C\oplus C$ at $d=6$ reproduce the paper.
- **New at $d=6$:** $C\oplus C$ is the *only* failing class. This bears on the paper's Problem 4.11 (classification by elementary divisors).
- **The $d=7$ examples are not covered by the cubic obstruction.** Here $p(A)\ne 0$: it is a rank-1 idempotent. Compare the paper's remark that $C\oplus[0]\in\mathcal T_4$. Adding a $1\times 1$ block rescues $C$, but it does not rescue $C\oplus C$.

## The two matrices

$C$ has ones on the subdiagonal and last column $(1,0,1)^{\mathsf T}$, the coefficients of $x^3+x^2+1$ from low to high. This is the paper's convention.

$$C=\begin{pmatrix}0&0&1\\1&0&0\\0&1&1\end{pmatrix},\qquad A_\varepsilon = C\oplus C\oplus[\varepsilon]\in \mathrm M_7(\mathbb F_2),\ \varepsilon\in\lbrace 0,1 \rbrace .$$

The files are [`cert/d7_CC0.matrix.txt`](cert/d7_CC0.matrix.txt) and [`cert/d7_CC1.matrix.txt`](cert/d7_CC1.matrix.txt).

**What you can check by hand:**
- $\chi_C = x^3+x^2+1$, so $\chi_{A_\varepsilon}=(x^3+x^2+1)^2(x+\varepsilon)$.
- $T_7$ is closed under similarity: $PAP^{-1}=PTP^{-1}+PNP^{-1}$.
- So testing one representative per class is enough.

The claim that no $T$ with $T^3=T$ makes $(A_\varepsilon+T)^2=0$ is the computer-proved part.

## How it was verified

**1. Encoding** ([`code/enc.py`](code/enc.py)).
- Unknowns are the entries of $T$ and of $S=T^2$.
- Constraints: $S=T\cdot T$, $T\cdot S=T$ and $(A+T)^2=0$ over $\mathbb F_2$.
- Products use Tseitin AND gates. Parities are split into XOR pieces of at most 4 literals.
- At $d=7$: 1421 variables and 6419 clauses.

**2. Validation of the encoding** ([`code/validate.py`](code/validate.py), output in [`results/out_validate.txt`](results/out_validate.txt)).
- **$d=3$, exact brute force:** 163 tripotents and 22 square-zero matrices, giving 488 members out of 512. The SAT answer agrees on all 512 matrices.
- **$d=7$, not over-constrained:** 300 random valid pairs $(T,N)$ are all accepted. 300 single-entry perturbations are all judged correctly.

**3. Full scan** ([`code/classes.py`](code/classes.py) and [`code/run_all.py`](code/run_all.py), output in [`results/out_d1to7.txt`](results/out_d1to7.txt)).
- There is one representative $\bigoplus C(f^e)$ per multiset of elementary divisors.
- The counts match the generating function $\prod_r 1/(1-2x^r)$, and the representatives are pairwise non-similar (by rank invariants).
- **SAT classes:** every witness $(T,N)$ is re-checked by matrix multiplication.
- **UNSAT classes:** each is confirmed by two solvers, CaDiCaL 1.5.3 and Glucose 4, both via PySAT.

**4. Certificates** ([`cert/`](cert/)). DIMACS CNFs and DRUP proofs for every UNSAT instance: $C$ (and the paper's own $3\times 3$ matrix), $C\oplus C$, $C\oplus C\oplus[0]$ and $C\oplus C\oplus[1]$.
- Proofs come from CaDiCaL 1.5.3 (`Cadical153` in python-sat 1.9.dev25, `with_proof=True`).
- The large proofs are gzipped: about 8 MB each, 32 MB uncompressed.
- All were checked with [drat-trim](https://github.com/marijnheule/drat-trim), version `drat-trim.c` from master, sha256 `d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee`.

| Instance | drat-trim | Clauses in core | Lemmas in core |
|---|---|---|---|
| `d7_CC0` | `s VERIFIED` | 6347 / 6419 | 205890 |
| `d7_CC1` | `s VERIFIED` | 6367 / 6419 | 195336 |
| `d6_CC`, `d3_C`, `d3_Cpaper` | `s VERIFIED` | | |

- The logs are `cert/*.drattrim.log`.
- drat-trim also prints harmless "duplicate literal" warnings, caused by Tseitin clauses for $t_{ii}\cdot t_{ii}$. We removed them from the stored logs.
- **Negative controls** (not included): the checker rejects a mismatched proof, a truncated proof, and a $d=7$ proof run against a satisfiable neighbouring CNF.

**To check the certificates:**

```sh
git clone https://github.com/marijnheule/drat-trim && (cd drat-trim && make)
cd cert
sha256sum -c <(grep -v '^#' sha256.txt) --ignore-missing
gunzip -k d7_CC0.cadical153.drat.gz d7_CC1.cadical153.drat.gz
../drat-trim/drat-trim d7_CC0.cnf d7_CC0.cadical153.drat   # expect: s VERIFIED (~15 s)
../drat-trim/drat-trim d7_CC1.cnf d7_CC1.cadical153.drat   # expect: s VERIFIED
sha256sum d7_CC0.cadical153.drat d7_CC1.cadical153.drat     # compare with sha256.txt
```

**To regenerate everything** (Python 3 with `numpy`, `sympy` and `python-sat`):

```sh
cd code
python validate.py          # encoding validation, ~5 s
python run_all.py 7         # full scan d = 1..7, ~2-4 min
python proofs.py ../regen   # CNFs + DRUP proofs for the UNSAT instances, ~40 s
```

With python-sat 1.9.dev25, `proofs.py` reproduced the CNFs and proofs byte for byte: their sha256 sums match `cert/sha256.txt`. Other solver versions will give different, equally checkable proofs.

**What you have to trust:** that the CNF says what it should (sections 1–2 above, and the short `enc.py`), and drat-trim.

## What a human proof gives (partial)

**There is no complete human proof yet.** The $d=7$ result rests on the checked certificates. The paper's sandwich identities (Lemma 2.1) do go part of the way.

Write $A=C\oplus C\oplus[\varepsilon]=t+u$ with $t^3=t$ and $u^2=0$, and put $e:=p(A)$.
- $e$ is the rank-1 idempotent onto $L=\ker(A+\varepsilon)$, along $W=\ker p(A)$, which has dimension 6.
- $e$ commutes with $A$.
- Set $X=uAu$, $Y=uA^2u$, $Z=uAuAu$ and $f=ueu$. One gets $Y=X+Z+f$ and $(A^3+A)u=AX+Y$.

**If $ueu=0$, the paper's argument goes through.**
1. $X=Y=Z=0$, so $(A^3+A)u=0$.
2. Therefore $\operatorname{im}u\subseteq L$.
3. Then $(A^3+A)(1+e)=0$, which is impossible because $A^3+A$ is invertible on $W\ne0$.

**Partial lemma.** Every decomposition of $C\oplus C\oplus[\varepsilon]$ must have $N e N\neq 0$. Equivalently, $N$ does not kill the $\varepsilon$-eigenvector, and $\operatorname{im}N\not\subseteq W$.

The remaining case $ueu\ne0$ is not handled. Any proof of it must use $\dim W=6$, because $C\oplus[\varepsilon]\in\mathcal T_4$. As a consistency check, [`code/partial_lemma_check.py`](code/partial_lemma_check.py) enumerates all decompositions of $C\oplus[\varepsilon]$ in $\mathrm M_4$. There are 7 for each $\varepsilon$, and every one has $NeN\ne0$.

## Scope

- This settles only $d=7$ in Problem 4.10. We did not try $d = 8, 10, 11, \dots$; the SAT approach should reach a few more orders.
- At $d=7$ it gives a complete answer to the paper's Problem 4.11, by computer.

---

curated by myself and claude opus 5.5
