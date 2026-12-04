"""Aggancio congiunto con tempi noti (H23, ricevitore 'B' di T1).
Ipotesi operativa: per ogni registrazione k il ricevitore conosce l'istante d'inizio trama entro +-margin (ora di trasmissione
pianificata + tempo di luce dalle effemeridi) e lo scarto di frequenza RELATIVO fra registrazioni (Doppler previsto); restano
incognite comuni la frequenza residua, la deriva di clock (ppm) e il profilo. Statistica: somma su tutte le registrazioni
delle metriche non coerenti normalizzate nella STESSA cella (frequenza, ppm, ritardo, profilo), poi massimo.
Rispetto a eqlong.vote (massimo per registrazione, poi somma) T1 prevede ~1,5 dB per raddoppio di K invece di ~0,3."""
import numpy as np, channel as C, modem as Mo, modem2 as M2
FS=12000; FRAME=Mo.NS*Mo.L*2*FS//(2*Mo.FB)
def segment(w,t0,fk,margin=.02):
    a=max(0,int(t0-margin*FS)); seg=w[a:a+FRAME+int(4*margin*FS)]
    if fk: z=C.analytic(seg); seg=np.real(z*np.exp(-2j*np.pi*fk*np.arange(len(z))/FS))
    return seg
def joint_known(ws,tags,fks,profs=None,fmax=60.,nb=6,margin=.02):
    from bench import gacq_gpu as GG
    profs=tuple(M2.PROFS) if profs is None else tuple(profs)
    segs=[segment(w,t,f,margin) for w,t,f in zip(ws,tags,fks)]; n=min(len(s) for s in segs); segs=[s[:n] for s in segs]
    import time
    SS=[GG._setup(s,profs,fmax,None,0.,False) for s in segs]          # preparazione su CPU prima di prendere il posto GPU
    cp=SS[0][0]; SS=[S for _,S in SS]
    fh=GG._slot()
    while fh is None: time.sleep(.05); fh=GG._slot()
    try:
        for S in SS: S['Yg']=cp.asarray(S['Y']); S['Rg']=cp.asarray(S['R'])
        df=SS[0]['df']; step=max(1,int(round(.06/df))); ks=np.arange(int(-fmax/df),int(fmax/df)+1,step)
        B=GG._batch(SS[0],len(profs)); best=(-1.,); nd=SS[0]['nd']; pps=SS[0]['pps']; allv=[]
        for a in range(0,len(ks),B):
            ii=ks[a:a+B]; tot=None
            for S in SS:
                s,m=GG._scores(cp,S,ii,nb); s=s/m[:,:,None,None]; tot=s if tot is None else tot+s
            flat=tot.reshape(len(ii),-1); i=int(flat.max(1).argmax()); v=float(flat[i].max()); idx=int(flat[i].argmax())
            jj,ip,d=np.unravel_index(idx,tot.shape[1:]); allv.append(cp.asnumpy(tot.max(axis=(2,3))))
            if v>best[0]: best=(v,profs[jj],float(ii[i]*df),float(pps[ip]),d/2.)
        V=np.concatenate(allv); pm=V.max(0)                       # per profilo: massimo su frequenze
        o=np.sort(pm)[::-1]
        return dict(v=best[0],prof=best[1],f=best[2],ppm=best[3],d=best[4],T=float(o[0]),T2=float(o[1]))
    finally:
        if fh is not None:
            import cupy as cp; cp.get_default_memory_pool().free_all_blocks(); cp.fft.config.get_plan_cache().clear(); GG._release(fh)
