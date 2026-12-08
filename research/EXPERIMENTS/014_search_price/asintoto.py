"""Obiezione al limite 'log K' (C1/C1g): con Mp fisso e K -> infinito il ricevitore separato torna a sqrt(K) con una perdita
costante? Semi-analitico: per registrazione Y = max(S, N_{M-1}) (profilo giusto) e X = N_M (sbagliato), nb=6 blocchi;
media e varianza da 2e5 campioni; somma su K con approssimazione normale; J=18 profili; soglia 50% (caso 1/18).
Pendenza per raddoppio di K: 1,5 dB = legge sqrt(K)."""
import numpy as np
from scipy import stats
rng=np.random.default_rng(3); nb=6; J=18; NS=200000
G=stats.gamma(nb)
def mom(lam,M):
    S=stats.ncx2(2*nb,2*nb*lam).rvs(NS,random_state=rng)/2
    Nm=G.ppf(rng.uniform(size=NS)**(1/max(M-1,1))) if M>1 else np.zeros(NS)
    Y=np.maximum(S,Nm); X=G.ppf(rng.uniform(size=NS)**(1/M))
    return Y.mean(),Y.var(),X.mean(),X.var()
def psucc(lam,M,K):
    my,vy,mx,vx=mom(lam,M); d=K*(my-mx); s=np.sqrt(K*(vy+vx))
    z=np.linspace(-8,8,4001); pdf=stats.norm.pdf(z)              # P(Y_sum > max of J-1 X_sum)
    return float(np.trapezoid(pdf*stats.norm.cdf((d+z*np.sqrt(K*vy))/np.sqrt(K*vx))**(J-1),z))
def soglia(M,K):
    lo,hi=-8.,3.                                                  # log10 lambda
    for _ in range(30):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if psucc(10**mid,M,K)>=.5 else (mid,hi)
    return 10*hi                                                  # dB di lambda per blocco
for M in (1,10,1e3,1e6):
    prev=None; out=[]
    for K in (1,4,16,64,256,1024,4**6,4**8,4**10):
        s=soglia(M,K); out.append(f'K=4^{int(round(np.log(K)/np.log(4)))}:{s:6.2f}'+('' if prev is None else f'({(prev-s)/2:+.2f})')); prev=s
    print(f'Mp={M:7.0e}: '+' '.join(out),flush=True)
