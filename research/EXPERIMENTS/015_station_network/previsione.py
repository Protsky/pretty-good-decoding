"""Previsione T1 per 015 (prima dei dati): soglia al 50% del modello per i tre bracci, pilota 30%, N stazioni.
priv_sep: incognite private, frequenza ±20 Hz in piu' -> M per stazione come oggi (±60 Hz gia' coperti), ricevitore separato (A).
com_sep: stesse incognite ma ricevitore separato (A).  com_joint: congiunto con tempi noti (B, M ridotto a 200 ritardi)."""
import sys, os, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','014_search_price')); import teoria as Tm
Mfull=2001*11*2e4; Mknown=2001*11*200
def soglia(f):
    lo,hi=-45.,-15.
    for _ in range(12):
        mid=(lo+hi)/2; lo,hi=(lo,mid) if f(mid)>=.5 else (mid,hi)
    return hi
for N in (2,4,8,16):
    a=soglia(lambda s:Tm.p_success(s,.3,N,Mfull,'A',1200)); b=soglia(lambda s:Tm.p_success(s,.3,N,Mknown,'B',1200))
    pred=10*np.log10(7.5e-4/(.3*np.sqrt(N)))
    print(f'N={N:2d}: separato {a:6.2f} dB (o={a-pred:+.1f}) | congiunto {b:6.2f} dB (o={b-pred:+.1f})  [griglia o=0 a {pred:.2f} dB]',flush=True)
