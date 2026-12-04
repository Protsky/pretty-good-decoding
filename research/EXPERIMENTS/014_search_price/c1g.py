"""Congettura C1g (generalizza C1): con incertezza comune Mc (cercata sulla somma) e privata Mp per registrazione
(massimo per registrazione prima di sommare), la soglia per registrazione scende con K fino a un pavimento fissato da Mp,
non da Mc. Monte Carlo del modello C (teoria.p_success_C), pilota 100%, soglia 50%."""
import numpy as np, teoria as Tm
def soglia(Md,Mc,K):
    lo,hi=-55.,-15.
    for _ in range(11):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if Tm.p_success_C(mid,1.,K,Md,Mc,800)>=.5 else (mid,hi)
    return hi
for Md in (2,100,2e4):
    for Mc in (1e3,1e6):
        r=[soglia(Md,Mc,K) for K in (1,4,16,64)]
        print(f'Mp={Md:8.0f} Mc={Mc:8.0e}: soglia K=1,4,16,64 = '+' '.join(f'{x:6.2f}' for x in r)+f' | guadagno 1->64 {r[0]-r[-1]:5.2f} dB',flush=True)
