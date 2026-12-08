"""H26: costo d'energia di J messaggi nella firma (p=1, segno di vita con stato): J=2 (1 bit) ... 4096 (12 bit).
Modello B (tempi noti, K registrazioni) e A. Soglia 90% in C/N0 (dB-Hz) e energia per bit."""
import numpy as np, teoria as Tm
M=2e4*2.2e4
for K in (1,16):
    for J in ((2,18,64,4096) if K==1 else (2,18,64,1024)):
        Tm.J=J; r=[]
        for mod in 'AB':
            lo,hi=-55.,-20.
            for _ in range(12):
                mid=(lo+hi)/2; ok=Tm.p_success(mid,1.,K,M,mod,1000)>=.9; lo,hi=(lo,mid) if ok else (mid,hi)
            cn0=hi+10*np.log10(2500); ebn0=cn0+10*np.log10(59.7*K/np.log2(J))
            r.append(f'{mod}: C/N0 {cn0:6.2f} dB-Hz Eb/N0 {ebn0:5.2f} dB')
        print(f'K={K:2d} J={J:5d} ({np.log2(J):4.1f} bit):',' | '.join(r),flush=True)
