"""Iter. 15 (H17): rete di N stazioni che ascoltano la stessa trasmissione (profilo profondo pgd_next, pilota 30%).
Bracci (env ARM):
 priv_sep  oscillatori/orologi propri: frequenza 14 + U(-20,20) Hz, ppm U(-30,30), ritardo proprio; ricevitore separato
           (aggancio per stazione, somma delle metriche per profilo, come eqlong.vote)
 com_sep   riferimento comune (GPS): ppm 20 per tutti, scarto di frequenza relativo noto (14 - 1,3 k), istante noto;
           stessi segnali di com_joint, ricevitore separato
 com_joint stessi segnali, ricevitore congiunto con tempi e scarti noti (014_search_price/jacq.joint_known)
Successo: profilo giusto e (separato) frequenza di ogni stazione entro 0,3 Hz in almeno meta' delle stazioni,
(congiunto) frequenza comune entro 0,3 Hz.
Uso: ARM=<priv_sep|priv_soft|com_sep|com_joint> python run_net.py <cartella-codice pgd_next> <out.jsonl>"""
import sys, os, time, numpy as np
here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(here,'..','014_search_price'))
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(here,'..','..','BENCHMARKS'))
from bench import images, run
XS=7.5e-4; P=.30
def jobs():
    N=images.names(); J=[]
    for K in (2,4,8):
        for o in (-4,-8,-2,-6,-10,0):         # -8,-10: la previsione T1 mette il congiunto a -6,6...-7,9 dB (previsione.py)
            snr=10*np.log10(XS/(P*np.sqrt(K)))+o
            for s in range(12): J.append(dict(id=f'N{K}_o{o}_{s}',tag=f'N{K}_o{o}',img=N[s%len(N)],seed=7000+s,K=K,o=o,snr=round(float(snr),3)))
    return J
def station(j,k,arm):
    """parametri della stazione k: (cfo, ppm)"""
    if arm=='priv_sep':
        r=np.random.default_rng(j['seed']*100+k+500000); return 14.+r.uniform(-20,20), r.uniform(-30,30)
    return 14.-1.3*k, 20.
def job(j):
    from bench import images, channels
    import modem2 as M2, gacq
    if os.environ.get('PGD_GPU')=='1':
        from bench import gacq_gpu; gacq_gpu.install()
    t=time.time(); r=dict(j); K=j['K']; arm=os.environ.get('ARM','com_joint'); r['arm']=arm
    try:
        x=M2.transmit_deep(images.load(j['img']),pilot=P); true=6
        par=[station(j,k,arm) for k in range(K)]
        ws=[channels.apply(x,j['snr'],j['seed']*100+k,cfo=c,ppm=p) for k,(c,p) in enumerate(par)]
        if arm=='com_joint':
            import jacq
            tags=[int(np.random.default_rng(j['seed']*100+k).uniform(.5,4)*12000) for k in range(K)]   # istante noto
            g=jacq.joint_known(ws,tags,[-1.3*k for k in range(K)])
            r.update(prof=int(g['prof']),ok=bool(g['prof']==true and abs(g['f']-14.)<.3),f=g['f'],T=g['T'],T2=g['T2'])
        elif arm=='priv_soft':                                   # S1: massimo morbido per stazione, poi somma
            import eqlong as Q, softacq
            L=sum(softacq.lse(w,Q.PROFS) for w in ws)               # (theta, J)
            dec=[int(Q.PROFS[i]) for i in L.argmax(1)]
            r.update(prof_theta={str(t):d for t,d in zip(softacq.THETAS,dec)},ok_theta={str(t):bool(d==true) for t,d in zip(softacq.THETAS,dec)},ok=bool(dec[1]==true))
        else:
            import eqlong as Q
            T=np.zeros(M2.NCOV)-1e9; B=[]
            for w in ws:
                g=gacq.gacq_fast(w,tuple(Q.PROFS)); B.append(g)
                for jj in Q.PROFS: T[jj]=(0 if T[jj]<-1e8 else T[jj])+g[jj][0]
            jj=int(T.argmax()); okf=sum(abs(B[k][jj][1]-par[k][0])<.3 for k in range(K)); Ts=sorted(T[Q.PROFS],reverse=True)
            r.update(prof=jj,ok=bool(jj==true and okf*2>=K),okf=int(okf),T=float(Ts[0]),T2=float(Ts[1]))
    except Exception:
        import traceback; r.update(err=traceback.format_exc()[-400:])
    r['sec']=round(time.time()-t,1); return r
if __name__=='__main__':
    run.job=job; run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
