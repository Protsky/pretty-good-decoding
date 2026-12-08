"""Congettura S1: con incognita PRIVATA (Mp celle per registrazione, una sola contiene il segnale) e K registrazioni,
la statistica ottima per registrazione e' il log-rapporto di verosimiglianza mediato sulle celle, log((1/Mp) sum_c e^{g(X_c)}),
non il massimo. Modello: blocco = somma di nb esponenziali (rumore Gamma(nb,1)); cella col segnale: chi-quadro non centrale/2.
Per la Gamma con segnale debole il LR di una cella e' circa e^{theta X - nb*log(1/(1-theta))}... uso la forma generale
log-sum-exp con temperatura theta (theta->inf = massimo) e scelgo theta ottimo. Semi-analitico come asintoto.py.
Confronto soglia (dB di lambda per blocco) max contro soft per Mp e K."""
import numpy as np
from scipy import stats
from scipy.special import logsumexp
rng=np.random.default_rng(5); nb=6; J=18; NS=40000
G=stats.gamma(nb)
def per_pass(stat,lam,M):
    S=stats.ncx2(2*nb,2*nb*lam).rvs(NS,random_state=rng)/2
    Nn=G.rvs((NS,M-1),random_state=rng); Y=stat(np.column_stack([S,Nn])); X=stat(G.rvs((NS,M),random_state=rng))
    return Y.mean(),Y.var(),X.mean(),X.var()
def psucc(stat,lam,M,K):
    my,vy,mx,vx=per_pass(stat,lam,M); d=K*(my-mx)
    z=np.linspace(-8,8,2001); pdf=stats.norm.pdf(z)
    return float(np.trapezoid(pdf*stats.norm.cdf((d+z*np.sqrt(K*vy))/np.sqrt(K*vx))**(J-1),z))
def soglia(stat,M,K):
    lo,hi=-4.,2.
    for _ in range(16):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if psucc(stat,10**mid,M,K)>=.5 else (mid,hi)
    return 10*hi
mx=lambda A:A.max(1)
for M in (100,2000):
    for K in (4,64,1024):
        best=None
        for th in (.25,.5,1.,2.):
            s=soglia(lambda A,th=th:logsumexp(th*A,axis=1),M,K); best=s if best is None or s<best[0] else best
            best=(min(best[0] if isinstance(best,tuple) else best,s),th) if isinstance(best,tuple) else (s,th)
        sm=soglia(mx,M,K)
        print(f'Mp={M:5d} K={K:5d}: massimo {sm:6.2f} dB | massimo morbido (theta {best[1]}) {best[0]:6.2f} dB | guadagno {sm-best[0]:5.2f} dB',flush=True)
