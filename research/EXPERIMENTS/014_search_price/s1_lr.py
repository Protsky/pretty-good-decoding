"""S1 con il rapporto di verosimiglianza ESATTO per cella (statistica ottima di Neyman-Pearson per incognita privata
uniforme): per registrazione T = log((1/Mp) sum_c f1(X_c)/f0(X_c)), f1 = chi2 non centrale/2 (lambda noto), f0 = Gamma(nb).
Confronto con il massimo. Pendenza per raddoppio di K. Semi-analitico (momenti + somma normale, J=18)."""
import numpy as np
from scipy import stats
from scipy.special import logsumexp
rng=np.random.default_rng(7); nb=6; J=18
G=stats.gamma(nb)
def draws(lam,M,NS):
    S=stats.ncx2(2*nb,2*nb*lam).rvs(NS,random_state=rng)/2
    A=np.column_stack([S,G.rvs((NS,M-1),random_state=rng)]); B=G.rvs((NS,M),random_state=rng); return A,B
def llr(A,lam):
    return logsumexp(stats.ncx2.logpdf(2*A,2*nb,2*nb*lam)+np.log(2)-G.logpdf(A),axis=1)
def mom(kind,lam,M):
    NS=max(4000,int(4e6/M)); A,B=draws(lam,M,NS)
    if kind=='max': Y,X=A.max(1),B.max(1)
    else: Y,X=llr(A,lam),llr(B,lam)
    return Y.mean(),Y.var(),X.mean(),X.var()
def psucc(kind,lam,M,K):
    my,vy,mx,vx=mom(kind,lam,M); d=K*(my-mx)
    z=np.linspace(-8,8,2001); pdf=stats.norm.pdf(z)
    return float(np.trapezoid(pdf*stats.norm.cdf((d+z*np.sqrt(K*vy))/np.sqrt(K*vx))**(J-1),z))
def soglia(kind,M,K):
    lo,hi=-4.,2.
    for _ in range(14):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if psucc(kind,10**mid,M,K)>=.5 else (mid,hi)
    return 10*hi
for M in (100,1000):
    pm=pl=None
    for K in (1,4,16,64,256,1024,4096):
        a,b=soglia('max',M,K),soglia('lr',M,K)
        sa='' if pm is None else f'({(pm-a)/2:+.2f}/rad)'; sb='' if pl is None else f'({(pl-b)/2:+.2f}/rad)'
        print(f'Mp={M:5d} K={K:5d}: massimo {a:6.2f} {sa:13s} | verosimiglianza {b:6.2f} {sb:13s} | guadagno {a-b:5.2f} dB',flush=True); pm,pl=a,b
