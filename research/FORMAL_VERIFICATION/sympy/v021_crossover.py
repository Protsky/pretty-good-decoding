"""V021: crossover del ricevitore separato (Lean: Pgdproofs/Crossover.lean).
Modello di 014_search_price/asintoto.py: nb = 6 blocchi, J = 18, soglia 50%, momenti per registrazione da Monte Carlo,
somma normale. lam = E_blk/N0 per blocco (dB).
1) q = P(cella del segnale e' il massimo | lam = 0) = 1/Mp (scambiabilita'), Monte Carlo.
2) Regime a piccolo segnale (V021b/c): Delta ~ delta*q, delta = nb*lam -> lam_ss(K) = A/sqrt(K), A = z*sigma*Mp/nb,
   sigma = std(Y - X) per registrazione a lam ~ 0, z = margine standardizzato per il 50% contro J-1 = 17 profili.
3) Regime a segnale grande (V014e): lam_ls(K) = lam1 - kappa*ln K, fit sulle soglie a K = 1..16.
4) Finestra del crossover (V021d): K_c in [(A/lam1)^2, (2A/lam1)^2]; confronto con il punto in cui la pendenza della soglia
   semi-analitica passa da ~log a ~1,5 dB per raddoppio."""
import numpy as np
from scipy import stats
rng=np.random.default_rng(21); nb=6; J=18; NS=100000; G=stats.gamma(nb)
def mom(lam,M):
    S=stats.ncx2(2*nb,2*nb*lam).rvs(NS,random_state=rng)/2 if lam>0 else G.rvs(NS,random_state=rng)
    Nm=G.ppf(rng.uniform(size=NS)**(1/max(M-1,1))) if M>1 else np.zeros(NS)
    Y=np.maximum(S,Nm); X=G.ppf(rng.uniform(size=NS)**(1/M)); return Y.mean(),Y.var(),X.mean(),X.var()
z_=np.linspace(-8,8,4001); pdf=stats.norm.pdf(z_)
def psucc(lam,M,K):
    my,vy,mx,vx=mom(lam,M); d=K*(my-mx)
    return float(np.trapezoid(pdf*stats.norm.cdf((d+z_*np.sqrt(K*vy))/np.sqrt(K*vx))**(J-1),z_))
def soglia(M,K):
    lo,hi=-8.,3.
    for _ in range(22):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if psucc(10**mid,M,K)>=.5 else (mid,hi)
    return 10**hi
# z: margine (in unita' di sigma_X*sqrt(K)) per il 50% contro 17 rivali, a varianze uguali: mediana del massimo di 17 normali
zmed=stats.norm.ppf(.5**(1/(J-1)))*np.sqrt(2)
print('--- 1) q = P(cella del segnale massimo | lam=0)')
for M in (10,1000):
    S=G.rvs((50000,),random_state=rng); N=G.ppf(rng.uniform(size=50000)**(1/(M-1)))
    print(f'Mp={M:5d}: q MC = {np.mean(S>=N):.5f}   1/Mp = {1/M:.5f}')
print('--- 2-4) regimi e crossover')
for M in (10,1000,1e6):
    _,vy,_,vx=mom(0.,M); sig=np.sqrt(vy+vx); A=zmed*sig*M/nb
    Ks=[4**i for i in range(0,9)]; th=[soglia(M,K) for K in Ks]
    lk=np.log(Ks[:3]); p=np.polyfit(lk,th[:3],1); kap,l1=-p[0],p[1]
    lo,hi=(A/l1)**2,(2*A/l1)**2
    sl=[10*np.log10(th[i]/th[i+1])/2 for i in range(len(Ks)-1)]
    print(f'Mp={M:8.0e}: sigma={sig:.3f} A={A:.3g} lam1={l1:.3f} kappa={kap:.3f} | finestra K_c in [{lo:.3g}, {hi:.3g}]'
          f' (valida se <= e^(lam1/(2kappa)) = {np.exp(l1/(2*kap)) if kap>0 else np.inf:.3g})')
    print('   soglia (dB) K=4^0..4^8: '+' '.join(f'{10*np.log10(t):6.2f}' for t in th))
    print('   pendenza per raddoppio: '+' '.join(f'{s:5.2f}' for s in sl),flush=True)
print('Nota: lam_ss = A/sqrt(K) e lam_ls = lam1 - kappa ln K sono le due leggi; la soglia vera ~ min delle due.')
