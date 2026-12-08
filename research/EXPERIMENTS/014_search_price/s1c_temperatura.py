"""S1c: famiglia di statistiche per blocco S_theta = (1/theta) log sum_j exp(theta X_j) (energia libera del Random Energy Model).
theta -> inf: massimo (S1b, fase congelata); theta = mu: log-verosimiglianza di Jin 2004 (fase ad alta temperatura).
Frontiera di rivelazione (rho = mu^2 / 2 ln M) in funzione di c = theta / sqrt(2 ln M), per K = M^alpha.
Monte Carlo per blocco (momenti), somma su K normale, soglia 75% fra H1 e H0."""
import numpy as np
from scipy import stats
from scipy.special import logsumexp
M=10**4; L=np.sqrt(2*np.log(M)); NB=3000; rng=np.random.default_rng(11)
Z0=rng.standard_normal((NB,M)); Z1=rng.standard_normal((NB,M))           # rumore riusato (stessi campioni per ogni mu)
def mom(mu,th):
    X1=Z1.copy(); X1[:,0]+=mu
    f=(lambda A:A.max(1)) if th is None else (lambda A:logsumexp(th*A,axis=1)/th)
    a=f(X1); b=f(Z0); return a.mean(),a.var(),b.mean(),b.var()
def soglia(alpha,c,rel):
    K=M**alpha; lo,hi=0.,1.3
    for _ in range(18):
        x=(lo+hi)/2; mu=x*L; th=None if c is None else (c*L if not rel else c*mu)
        my,vy,mx,vx=mom(mu,th); ok=stats.norm.cdf(K*(my-mx)/np.sqrt(K*(vy+vx)))>=.75
        lo,hi=(lo,x) if ok else (x,hi)
    return hi**2
print('M=1e4: rho alla soglia (mu^2/2lnM). c = theta/sqrt(2lnM); "theta=mu" = statistica di Jin.')
for alpha in (.25,.5,.75):
    row=[f'max {soglia(alpha,None,False):.3f}']
    for c in (2.,1.,.5,.25): row.append(f'c={c}: {soglia(alpha,c,False):.3f}')
    row.append(f'theta=mu: {soglia(alpha,1.,True):.3f}')
    print(f'alpha={alpha}: '+' | '.join(row)+f' || teoria: max {(1-np.sqrt(alpha/2))**2:.3f}, ottimo {(np.sqrt(1+alpha)-np.sqrt(alpha))**2 if alpha<=1/3 else (1-alpha)/2:.3f}',flush=True)
