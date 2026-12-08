"""V014: controllo numerico del limite per il ricevitore separato (Lean: Pgdproofs/SeparateLimit.lean).
Modello: M = 1e6 celle di rumore per profilo e registrazione, n = 6 blocchi (somma di n Exp(1)), J = 18 profili;
blocco col segnale = |sqrt(lam)+Z|^2 (Z gaussiana complessa standard). K = 1..64 registrazioni.
1) V014c: E[(S-N)^+] (Monte Carlo) <= min_theta e^{-theta t} E[e^{theta S}]/(e theta) + t*eta, con N = massimo di M-1 celle,
   t = quantile eta di N (eta = 0,05), mgf vera del blocco non centrale (theta < 1).
2) Soglia al 50% del separato (massimo per registrazione, poi somma) e del congiunto (somma, poi massimo) contro K:
   il separato deve scendere ~ linearmente in log K (V014e), il congiunto ~ 1/sqrt(K) (V008d)."""
import numpy as np
from scipy import stats
rng=np.random.default_rng(14); M=1e6; n=6; J=18; G=stats.gamma(n)
def nmax(m,size): return G.ppf(rng.uniform(size=size)**(1/m))
def sig(lam,size):
    Z=(rng.standard_normal(size+(n,))+1j*rng.standard_normal(size+(n,)))/np.sqrt(2); return (np.abs(np.sqrt(lam)+Z)**2).sum(-1)
print('--- 1) eccesso atteso per registrazione contro il limite V014c (eta = 0,05)')
viol=0
for lam in (1.,2.,3.,4.,5.,6.):
    S=sig(lam,(200000,)); N=nmax(M-1,200000); mc=float(np.mean(np.maximum(S-N,0)))
    eta=.05; t=float(G.ppf((1-eta)**0 * 0+eta**(1/(M-1))) ) if False else float(np.quantile(N,eta))
    th=np.linspace(.01,.99,99); mgf=(np.exp(lam*th/(1-th))/(1-th))**n
    b=float(np.min(np.exp(-th*t)*mgf/(np.e*th)))+t*eta
    viol+=mc>b; print(f'lam={lam:3.1f}  E[(S-N)+] MC {mc:.3e}   limite {b:.3e}   (t={t:.2f}, segnale medio {n*(1+lam):.1f})')
print('violazioni:',viol)
def p_sep(lam,K,tr=3000):
    own=np.maximum(sig(lam,(tr,K)),nmax(M-1,(tr,K))).sum(1); oth=nmax(M,(tr,K,J-1)).sum(1).max(1); return np.mean(own>oth)
def p_joint(lam,K,tr=3000):
    s=sig(lam,(tr,K)).sum(1); oth=stats.gamma(n*K).ppf(rng.uniform(size=tr)**(1/(M*J))); return np.mean(s>oth)
def thr(f,K):
    lo,hi=0.,20.
    for _ in range(14):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if f(mid,K)>=.5 else (mid,hi)
    return hi
print('--- 2) soglia al 50% (energia per blocco lam, lineare e dB)')
Ks=(1,2,4,8,16,32,64); A=[];B=[]
for K in Ks:
    a=thr(p_sep,K); b=thr(p_joint,K); A.append(a); B.append(b)
    print(f'K={K:2d}  separato lam={a:.3f} ({10*np.log10(a):5.2f} dB)   congiunto lam={b:.3f} ({10*np.log10(b):5.2f} dB)',flush=True)
lk=np.log(Ks); pa=np.polyfit(lk,A,1); pb=np.polyfit(np.log(Ks),np.log(B),1)
print(f'separato: lam ~ {pa[1]:.3f} {pa[0]:+.3f}*ln K (residuo max {np.max(np.abs(np.polyval(pa,lk)-A)):.3f})  -> lineare in log K')
print(f'congiunto: lam ~ K^{pb[0]:.3f}  (legge sqrt: -0,5)')
