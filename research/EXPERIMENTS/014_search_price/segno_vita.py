"""H25 (prima stima, solo modello T1): soglia di 'segno di vita' se tutta la potenza va nella firma (p=1, J messaggi = profili).
C/N0 [dB-Hz] = S [dB in 2500 Hz] + 10 log10(2500). Ricevitore B (tempi noti) e A (oggi), trama da 59,7 s."""
import numpy as np, teoria as Tm
M=2e4*2.2e4
for K in (1,4,16):
    out=[]
    for mod in 'AB':
        lo,hi=-50.,-20.
        for _ in range(12):
            mid=(lo+hi)/2; ok=Tm.p_success(mid,1.,K,M,mod,1200)>=.5; lo,hi=(lo,mid) if ok else (mid,hi)
        out.append(f'{mod}: S {hi:.2f} dB, C/N0 {hi+10*np.log10(2500):.2f} dB-Hz')
    print(f'K={K}:',' | '.join(out),flush=True)
