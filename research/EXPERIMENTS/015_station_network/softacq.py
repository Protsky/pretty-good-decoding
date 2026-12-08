"""S1 sul ricevitore vero: 'massimo morbido' per registrazione. Per ogni profilo j calcola
L_j(theta) = log sum_{celle} exp(theta * v)  (v = metrica normalizzata di gacq: somma sui blocchi / media del rumore),
sommando su TUTTE le celle (frequenza x deriva di clock x ritardo) invece di prendere il massimo. theta grande -> massimo.
Stessi calcoli GPU di bench/gacq_gpu (_setup/_tables/_ppm); coda GPU in ordine d'arrivo."""
import numpy as np
THETAS=(0.3,0.6,0.9,3.0)
def lse(w,profs,fmax=60.,nb=6,fstep=.06,thetas=THETAS):
    from bench import gacq_gpu as GG
    cp,S=GG._setup(w,tuple(profs),fmax,None,0.,False); df=S['df']
    fh=GG.wait_slot()
    try:
        S['Yg']=cp.asarray(S['Y']); S['Rg']=cp.asarray(S['R'])
        step=max(1,int(round(fstep/df))); ks=np.arange(int(-fmax/df),int(fmax/df)+1,step)
        B=GG._batch(S,len(profs)); nd=S['nd']; J=len(profs)
        mx=cp.full((len(thetas),J),-cp.inf,cp.float64); acc=cp.zeros((len(thetas),J),cp.float64)
        for a in range(0,len(ks),B):
            ii=ks[a:a+B]; Tp,m,offs,mxo=GG._tables(cp,S,ii,nb)
            for r in offs:
                v=(GG._ppm(Tp,r,mxo,nd)/m[:,:,None].astype(cp.float32)).astype(cp.float64)   # (F,J,nd)
                for t,th in enumerate(thetas):
                    x=th*v; bm=x.max(axis=(0,2)); nm=cp.maximum(mx[t],bm)
                    acc[t]=acc[t]*cp.exp(mx[t]-nm)+cp.exp(x-nm[None,:,None]).sum(axis=(0,2)); mx[t]=nm
                del v
            del Tp
        out=cp.asnumpy(mx+cp.log(acc))                                                    # (theta,J)
    finally:
        cp.get_default_memory_pool().free_all_blocks(); cp.fft.config.get_plan_cache().clear(); GG._release(fh)
    return out
