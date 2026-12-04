"""V026: (P1) nel modello gaussiano (Lean: Pgdproofs/MaxSumTail.lean). Delta(mu) = E[max(mu+Z0,N)] - E[N'], N = max di M-1
gaussiane, N' = max di M (integrazione numerica delle f.d.r., come 014_search_price/s1b_fase.py).
Limite V026e: Delta <= mu*e^{-(1-x-eta)^2 ln M} + mu*e^{-(M-1) phi(t) t/(1+t^2)}, t = L(1-eta), L = sqrt(2 ln M), x = mu/L.
Controlli anche delle ipotesi: H-Mill (1-Phi(t) >= phi(t) t/(1+t^2)) e dominanza (M-1)phi t/(1+t^2) >= (1-x-eta)^2 ln M."""
import numpy as np
from scipy import stats
y=np.linspace(-8,14,200001); dy=y[1]-y[0]; lF=stats.norm.logcdf(y)
def mean_from_cdf(F): return y[-1]-np.sum(F)*dy - (y[0] if False else 0) + 0  # E = y_max - int F (supporto troncato)
def Delta(mu,M):
    FY=np.exp(stats.norm.logcdf(y-mu)+(M-1)*lF); FX=np.exp(M*lF)
    return (y[-1]-np.sum(FY)*dy)-(y[-1]-np.sum(FX)*dy)
viol=0; n=0
for M in (1e3,1e5):
    LM=np.log(M); L=np.sqrt(2*LM)
    print(f'--- M = {M:.0e}: L = sqrt(2 ln M) = {L:.3f}')
    for eta in (.1,.2):
        t=L*(1-eta); phi=stats.norm.pdf(t); q=stats.norm.sf(t); mill=phi*t/(1+t**2); A=(M-1)*mill
        print(f' eta={eta}: t={t:.3f}  H-Mill: 1-Phi(t)={q:.3e} >= {mill:.3e}: {q>=mill}  | (M-1)*phi*t/(1+t^2) = {A:.3g}')
        for x in (.2,.4,.6,.8):
            if x>1-eta: continue
            mu=x*L; D=Delta(mu,M); b=mu*np.exp(-(1-x-eta)**2*LM)+mu*np.exp(-A); dom=(1-x-eta)**2*LM<=A
            clean=2*L*np.exp(-(1-x-eta)**2*LM)
            n+=1; viol+=D>b*(1+1e-9)
            print(f'   x={x:.1f} mu={mu:.3f}: Delta={D:.4e}  limite V026e={b:.4e}  (rapporto {b/D if D>0 else np.inf:8.2f})'
                  f'  dominanza={dom}  limite pulito 2L e^(..)={clean:.3e}')
print('violazioni del limite V026e:',viol,'su',n)
