"""Congettura T4 (lunghezza di pareggio): per un messaggio di B bit nella firma, con M celle di ricerca, l'energia per bit
E_b(B) e' dominata dal prezzo della ricerca finche' B < B_be = log2(M/eps). Previsione: E_b(B)/E_b(inf) ~ 1 + B_be/B.
Verifica 1: Monte Carlo del modello B (teoria.py) per B = 1..12 (J = 2^B), soglia 90%.
Verifica 2: forma chiusa dal limite d'unione (V012d/V013): lambda* = (2L/n)(1+sqrt(1+2n/L)), L = ln(2*M*2^B/eps)."""
import numpy as np, teoria as Tm
M=2001*11*200; nb=6; T=59.7; eps=.1
def mc(B,K=1):
    Tm.J=2**B; lo,hi=-50.,-15.
    for _ in range(11):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if Tm.p_success(mid,1.,K,M,'B',800)>=.9 else (mid,hi)
    return hi+10*np.log10(2500)+10*np.log10(T*K/B)          # Eb/N0 in dB
def ub(B,K=1):
    n=nb*K; L=np.log(2*M/eps)+B*np.log(2); lam=(2*L/n)*(1+np.sqrt(1+2*n/L)); return 10*np.log10(lam*nb*K/B)
Bbe=np.log2(M/eps); print(f'B_be = log2(M/eps) = {Bbe:.1f} bit')
for B in (1,2,4,6,8,12):
    print(f'B={B:3d}: Eb/N0 Monte Carlo {mc(B):6.2f} dB | limite d unione {ub(B):6.2f} dB | previsione 10log10(1+B_be/B) = {10*np.log10(1+Bbe/B):5.2f} dB sopra l asintoto',flush=True)
for B in (16,32,64,128,1024): print(f'B={B:5d}: limite d unione {ub(B):6.2f} dB',flush=True)
