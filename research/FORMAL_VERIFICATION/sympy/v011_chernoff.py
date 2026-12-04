"""V011: controllo numerico della coda di Chernoff per somme di esponenziali (Lean: Pgdproofs/ChernoffTail.lean).
1) E[e^{tX}] = 1/(1-t) per X ~ Exp(1) (simbolico); 2) Monte Carlo della coda P(S_n >= n(1+d)) contro exp(-n(d - log(1+d)))
e contro la coda esatta della Gamma(n,1)."""
import numpy as np, sympy as sp
from scipy import stats
x,t=sp.symbols('x t',real=True)
mgf=sp.integrate(sp.exp(t*x)*sp.exp(-x),(x,0,sp.oo),conds='none')
print('E[e^{tX}] simbolico:',sp.simplify(mgf),'| uguale a 1/(1-t):',sp.simplify(mgf-1/(1-t))==0)
rng=np.random.default_rng(11); viol=0; rows=[]
for n in (1,3,6,20,60):
    S=rng.exponential(size=(200000,n)).sum(1)
    for d in (.1,.3,.5,1.,2.):
        mc=float(np.mean(S>=n*(1+d))); ex=float(stats.gamma(n).sf(n*(1+d))); b=float(np.exp(-n*(d-np.log1p(d))))
        viol+=ex>b*(1+1e-12); rows.append((n,d,mc,ex,b))
for n,d,mc,ex,b in rows: print(f'n={n:2d} d={d:3.1f}  MC {mc:.2e}  esatta {ex:.2e}  limite {b:.2e}  rapporto esatta/limite {ex/b:.3f}')
print('violazioni (coda esatta > limite):',viol,'su',len(rows))
