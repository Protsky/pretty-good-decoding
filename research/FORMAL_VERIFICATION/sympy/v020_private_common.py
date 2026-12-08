"""V020 (C1g): incertezza comune Mc + privata Mp (Lean: Pgdproofs/PrivateCommon.lean).
1) Soglia privata t_p = log(Mp/log(1/eta)): controllo (1-e^{-t_p})^Mp <= eta e Monte Carlo P(max di Mp esponenziali < t_p).
2) Limite superiore certificato (V020d/e): celle comuni sbagliate con mgf della somma dei massimi <= G^K, G = Mp(1-theta)^{-n}
   (V020c + indipendenza); segnale: somma di nK blocchi N(1+lam, v = 1+2lam), coda inferiore exp(-nK s^2/(2v)) <= eps/2 (V012a).
   Soglia tau = nK(1+lam-s). Minimo lam certificato su theta, s. n = 6 blocchi per registrazione, eps = 0,1.
   Mostra: al crescere di K il limite converge a un valore fissato da Mp (log G per registrazione), Mc pesa solo log Mc/K.
3) Confronto con il Monte Carlo del modello (TEOREMI_CANDIDATI.md, C1g: guadagno K=1->64 8,1 / 4,5 / 3,1 dB per Mp = 2 / 100 / 2e4,
   differenza fra Mc = 1e3 e 1e6 <= 0,1 dB)."""
import numpy as np
rng=np.random.default_rng(20)
print('--- 1) soglia dei valori estremi della parte privata (eta = 0,05)')
eta=.05
for Mp in (2,100,20000):
    if np.log(1/eta)>Mp: print(f'Mp={Mp}: log(1/eta) > Mp, soglia non definita'); continue
    tp=np.log(Mp/np.log(1/eta)); b=(1-np.exp(-tp))**Mp; mc=np.mean(rng.exponential(size=(20000,Mp)).max(1)<tp)
    print(f'Mp={Mp:6d}: t_p = {tp:.3f}  (1-e^-t)^Mp = {b:.4f} <= eta: {b<=eta+1e-12}   P(max<t_p) MC = {mc:.4f}')
n=6; eps=.1
def lam_up(Mp,Mc,K):
    best=np.inf
    for th in np.linspace(.02,.98,97):
        logG=np.log(Mp)-n*np.log(1-th)
        # trova lam minimo con s scelto per il segnale: s tale che exp(-nK s^2/(2(1+2lam))) = eps/2
        for lam in np.linspace(.01,60,6000):
            v=1+2*lam; s=np.sqrt(2*v*np.log(2/eps)/(n*K)); tau=n*K*(1+lam-s)
            if tau>0 and th*tau>=np.log(2*Mc/eps)+K*logG: best=min(best,lam); break
    return best
print('--- 2) limite superiore certificato (E_blk/N0 per blocco, dB)')
for Mp in (2,100,20000):
    for Mc in (1e3,1e6):
        r=[lam_up(Mp,Mc,K) for K in (1,4,16,64,256)]
        print(f'Mp={Mp:6d} Mc={Mc:7.0e}: K=1,4,16,64,256 -> '+' '.join(f'{10*np.log10(x):6.2f}' for x in r)+f'  | guadagno 1->64 {10*np.log10(r[0]/r[3]):5.2f} dB',flush=True)
print('Lettura: il limite certificato converge (K grande) a un valore che dipende da Mp, non da Mc; Mc pesa log Mc/K.')
print('MC del modello (C1g): guadagno 1->64 = 8,1 / 4,5 / 3,1 dB (Mp = 2 / 100 / 2e4), Mc 1e3 vs 1e6 <= 0,1 dB.')
