"""V015: controllo numerico dell'anti-concentrazione (Lean: Pgdproofs/AntiConc.lean).
1) Var(massimo di M esponenziali di media 1) = sum_{i<=M} 1/i^2 (Renyi; ipotesi sigma^2 > 0 in Lean).
2) Ricevitore separato, M = 1e4 celle, n = 6 blocchi, blocco col segnale |sqrt(lam)+Z|^2: per registrazione
   D_k = Y'_k - Y_k (profilo sbagliato meno giusto); D = sum_k D_k = -K*Delta + X. Limite V015d/e:
   se c = sqrt(K)*Delta/sigma <= 1/(2 sqrt(C)), P(D >= 0) >= (1/(2 sqrt C) - c)^2, con C = max(3, curtosi di D_k)
   (quarto momento della somma <= C K^2 sigma^4)."""
import numpy as np
from scipy import stats
rng=np.random.default_rng(15)
print('--- 1) varianza del massimo di M esponenziali')
for M in (10,100,1000,10000):
    E=rng.exponential(size=(20000,M)).max(1); print(f'M={M:5d}  Var MC {E.var():.4f}   sum 1/i^2 {np.sum(1/np.arange(1,M+1)**2):.4f}')
M=1e4; n=6; G=stats.gamma(n); T=400000
def nmax(m,size): return G.ppf(rng.uniform(size=size)**(1/m))
def sig(lam,size):
    Z=(rng.standard_normal(size+(n,))+1j*rng.standard_normal(size+(n,)))/np.sqrt(2); return (np.abs(np.sqrt(lam)+Z)**2).sum(-1)
print('--- 2) P(D >= 0) simulata contro il limite (per registrazione: Delta, sigma, curtosi da Monte Carlo)')
viol=0; nb=0
for lam in (.5,1.,1.5,2.):
    Dk=nmax(M,T)-np.maximum(sig(lam,(T,)),nmax(M-1,T)); Delta=-Dk.mean(); s=Dk.std(); kurt=np.mean((Dk-Dk.mean())**4)/s**4; C=max(3.,kurt)
    for K in (4,8,16,32,64):
        c=np.sqrt(K)*Delta/s; p0=(1/(2*np.sqrt(C))-c)**2 if c<=1/(2*np.sqrt(C)) else None
        D=(nmax(M,(20000,K))-np.maximum(sig(lam,(20000,K)),nmax(M-1,(20000,K)))).sum(1); pe=float(np.mean(D>=0))
        if p0 is not None: nb+=1; viol+=pe<p0
        print(f'lam={lam:3.1f} K={K:2d}  Delta={Delta:.4f} sigma={s:.3f} curtosi={kurt:.2f}  c={c:.3f}  P(D>=0) MC {pe:.3f}  limite {"-" if p0 is None else f"{p0:.4f}"}')
print('violazioni (MC < limite) dove il limite si applica:',viol,'su',nb)
