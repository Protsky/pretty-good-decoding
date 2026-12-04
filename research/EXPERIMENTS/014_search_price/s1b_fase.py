"""S1b: diagramma di fase del test 'somma dei massimi per blocco' (K blocchi, M celle gaussiane, 1 cella col segnale mu).
Previsione: per K = M^alpha, alpha<2, soglia mu ~ (1 - sqrt(alpha/2)) * sqrt(2 ln M); per alpha>2, mu^2 ~ M^2/K (a meno di log).
Semi-analitico esatto per blocco: F_Y(y)=Phi(y-mu)*Phi(y)^(M-1), F_X(y)=Phi(y)^M -> momenti per integrazione numerica;
somma su K blocchi normale; due ipotesi (giusto contro un profilo sbagliato, J=2) e soglia al 75%."""
import numpy as np
from scipy import stats
y=np.linspace(-6,12,60001); dy=y[1]-y[0]
def mom(mu,M):
    lF=stats.norm.logcdf(y); FY=np.exp(stats.norm.logcdf(y-mu)+(M-1)*lF); FX=np.exp(M*lF)
    def mv(F):
        f=np.gradient(F,dy); m=np.sum(y*f)*dy; return m,np.sum((y-m)**2*f)*dy
    return mv(FY),mv(FX)
def p(mu,M,K):
    (my,vy),(mx,vx)=mom(mu,M); return stats.norm.cdf(K*(my-mx)/np.sqrt(K*(vy+vx)))
def soglia(M,K):
    lo,hi=0.,8.
    for _ in range(40):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if p(mid,M,K)>=.75 else (mid,hi)
    return hi
for M in (1e3,1e5,1e7):
    L=np.sqrt(2*np.log(M)); out=[]
    for a in (.25,.5,1.,1.5,2.,2.5):
        K=M**a; mu=soglia(M,K); pred=(1-np.sqrt(a/2))*L if a<2 else np.sqrt(M**2/K)
        out.append(f'a={a}: mu {mu:.3f} (prev. {pred:.3f}, mu/sqrt(2lnM) {mu/L:.3f})')
    print(f'M={M:.0e}: '+' | '.join(out),flush=True)
