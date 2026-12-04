"""V017: rapporto fra SNR richiesto con aggancio separato e congiunto (Lean: Pgdproofs/PassCap.lean), numeri del progetto.
Congiunto: S*_joint(K) = (a sqrt K + b)/K, a = 1,54e-4, b = 1,18e-2 (014_search_price/c2_numeri.py, S lineare in 2500 Hz).
Separato: soglia d'aggancio dal fit di V014 (M = 1e6, n = 6 blocchi, J = 18): lam_sep(K) ~ 3,755 - 0,430 ln K, con lam = energia
del pilota per blocco E_blk/N0. Conversione dichiarata (modello T1): E_blk/N0 = p*S*2500*T/nb, T = 59,7 s, nb = 6, quindi
S >= lam/(p*2500*T/nb): lam1' = 3,755*nb/(2500 T), kappa' = 0,430*nb/(2500 T).
Con il vincolo dei dati b/((1-p)K), il minimo su p di max(thr/p, b/((1-p)K)) vale thr + b/K (stessa algebra di V009)."""
import numpy as np
a,b=1.54e-4,1.18e-2; T=59.7; nb=6; u=nb/(2500*T)
l1,k=3.755*u,.430*u
print(f"lam1' = {l1:.3e}, kappa' = {k:.3e}  (a = {a:.3e}: al K=1 le due soglie d'aggancio coincidono entro {10*np.log10(l1/a):+.2f} dB)")
print(f"regime dell'ipotesi lineare in log K: K < e^(lam1/kappa) = {np.exp(3.755/.430):.0f}; garanzia sqrt K (V017d) fino a e^(lam1/(2 kappa)) = {np.exp(3.755/.86):.0f}")
print(' K   S_joint(dB)  S_sep(dB)  guadagno(dB)  limite V017c(dB)  limite V017d(dB)')
for K in (1,2,4,8,16,32,64,128,256,1024):
    thr=l1-k*np.log(K); Sj=(a*np.sqrt(K)+b)/K; Ss=thr+b/K
    c=thr*K/(a*np.sqrt(K)+b); d=(l1/2)*np.sqrt(K)/(a+b) if K<=np.exp(3.755/.86) else np.nan
    print(f'{K:4d}   {10*np.log10(Sj):7.2f}    {10*np.log10(Ss):7.2f}     {10*np.log10(Ss/Sj):5.2f}        {10*np.log10(c):6.2f}          {10*np.log10(d) if d==d else float("nan"):6.2f}')
print('Nota: per le immagini (b grande) il guadagno resta piccolo finche\' domina il vincolo dei dati b/K; cresce quando la soglia')
print('d\'aggancio domina (K grande o messaggi brevi, b piccolo). Le cifre del separato vengono da un fit Monte Carlo (V014), non da un teorema.')
