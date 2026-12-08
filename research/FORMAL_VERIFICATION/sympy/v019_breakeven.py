"""V019 (T4): pareggio energetico dei messaggi brevi (Lean: Pgdproofs/BreakEven.lean).
Forma asintotica nota (Chandar-Tchamkerten-Tse 2013); qui versione a blocco finito certificata.
E(B) = n*lam*(n, L(B)), L(B) = (B + B_be) log 2, B_be = log2(2M/eps); 4L <= E <= 4L + 2n.
Confronto con 014_search_price/t4_lunghezza.py (Monte Carlo del modello: da B=1 a B=12 E_b scende di 9,67 dB)."""
import numpy as np
def E(n,L): return 2*L+np.sqrt(4*L**2+8*n*L)
nb=6
for M in (2001*11*200,2001*11*20000):
    for eps in (.1,1e-3):
        Bbe=np.log2(2*M/eps)
        for K in (1,16):
            n=nb*K; L=lambda B:(B+Bbe)*np.log(2)
            r=E(n,L(32))/E(n,L(2)); bound=(32+Bbe)/(2+Bbe)*(1+n/(2*L(32)))
            assert 4*L(2)<=E(n,L(2))<=4*L(2)+2*n and r<=bound+1e-12
            eb1=10*np.log10(E(n,L(1))/1); eb12=10*np.log10(E(n,L(12))/12)
            print(f'M={M:.2e} eps={eps:g} K={K:2d}: B_be={Bbe:5.1f} bit | E(32)/E(2) = {10*np.log10(r):5.2f} dB (limite V019c {10*np.log10(bound):5.2f} dB, '
                  f'bit x16 costano {10*np.log10(r):.2f} dB) | E_b da B=1 a 12: -{eb1-eb12:.2f} dB')
print('Monte Carlo (t4_lunghezza.py, M=2001*11*200, eps=0,1, K=1): da B=1 a B=12 E_b scende 9,67 dB')
Bbe=np.log2(2*2001*11*200/.1); n=6
print(f'limite certificato stesso caso: E_b(1)/E_b(12) = {10*np.log10(E(n,(1+Bbe)*np.log(2))/(E(n,(12+Bbe)*np.log(2))/12)):.2f} dB; '
      f'previsione 10log10((1+B_be)/(1+B_be/12)) = {10*np.log10((1+Bbe)/(1+Bbe/12)):.2f} dB')
print('energia per bit asintotica certificata 4 log 2 =',round(4*np.log(2),3),'(nat; = 4x il limite ln2 di -1,59 dB: prezzo di Chernoff/unione, +6,02 dB)')
