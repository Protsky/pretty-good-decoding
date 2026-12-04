"""Congettura C1: con incognite private per passaggio (ricevitore A) la soglia d'aggancio scende solo come ~log K;
con incognite comuni (B) come 1/sqrt(K) (1,5 dB per raddoppio). Monte Carlo veloce del modello di teoria.py fino a K=64."""
import numpy as np, teoria as Tm
M=2e4*2.2e4
for K in (1,2,4,8,16,32,64):
    r=[]
    for mod in 'AB':
        lo,hi=-45.,-20.
        for _ in range(12):                      # bisezione sulla soglia 50%
            mid=(lo+hi)/2; ok=Tm.p_success(mid,.15,K,M,mod,1200)>=.5
            lo,hi=(lo,mid) if ok else (mid,hi)
        r.append(hi)
    print(f'K={K:3d}  A {r[0]:7.2f} dB   B {r[1]:7.2f} dB   B-A {r[1]-r[0]:6.2f}',flush=True)
