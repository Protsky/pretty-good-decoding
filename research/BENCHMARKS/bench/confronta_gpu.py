"""Validazione: gacq_fast e gacq_grid su CPU (codice di base) contro GPU (gacq_gpu) sugli stessi segnali.
Uso: python confronta_gpu.py <cartella-codice>"""
import sys, os, time, numpy as np
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bench import images, channels, gacq_gpu
import modem2 as M2, gacq
casi=[]
for s,(snr,deep) in enumerate([(-20,False),(-24,False),(-26,True),(-28,True),(-10,False)]):
    im=images.load(images.names()[s]); x=M2.transmit_deep(im) if deep else M2.transmit(im,-20,5,True)
    casi.append((f'{"deep" if deep else "mono"}{snr}',channels.apply(x,snr,7000+s,'awgn',cfo=14.,ppm=20.)))
w0=np.random.default_rng(1).standard_normal(12000*64); casi.append(('rumore',w0))
ok=True
for nome,w in casi:
    t=time.time(); a=gacq.gacq_fast(w,tuple(M2.PROFS),threads=14); tc=time.time()-t
    t=time.time(); b=gacq_gpu.gacq_fast(w,tuple(M2.PROFS)); tg=time.time()-t
    ja=max(a,key=lambda k:a[k][0]); jb=max(b,key=lambda k:b[k][0])
    rel=max(abs(a[j][0]-b[j][0])/a[j][0] for j in a); same=all(a[j][1:]==b[j][1:] for j in a)
    print(f'{nome:8s} fast: CPU {tc:6.1f} s  GPU {tg:6.1f} s  profilo {ja}/{jb}  (f,ppm,ritardo) uguali per tutti i profili: {same}  max diff. rel. valore {rel:.1e}')
    if ja!=jb or a[ja][1:]!=b[jb][1:]: ok=False; print('   DIVERSO', a[ja], b[jb])
for nome,w in casi[2:4]:
    t=time.time(); fa,pa,Va,Da=gacq.gacq_grid(w,tuple(M2.PROFS),threads=14); tc=time.time()-t
    t=time.time(); fb,pb,Vb,Db=gacq_gpu.gacq_grid(w,tuple(M2.PROFS)); tg=time.time()-t
    rel=float(np.max(np.abs(Va-Vb)/np.maximum(Va,1e-9))); dd=float(np.mean(Da!=Db)); am=(np.unravel_index(Va.argmax(),Va.shape),np.unravel_index(Vb.argmax(),Vb.shape))
    print(f'{nome:8s} grid: CPU {tc:6.1f} s  GPU {tg:6.1f} s  max diff. rel. {rel:.1e}  ritardi diversi {100*dd:.3f}%  massimo {am[0]} / {am[1]}')
    if am[0]!=am[1]: ok=False
print('ESITO', 'UGUALE' if ok else 'DIVERSO')
