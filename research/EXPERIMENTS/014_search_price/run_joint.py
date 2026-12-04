"""Iter. 14 (H23): aggancio congiunto con tempi noti contro eqlong.vote, stessi segnali e semi di 013 (id identici) piu'
punti piu' bassi (o = -6, -8 dB) per entrambi i bracci. Solo aggancio (prova surrogata H22).
Successo: profilo giusto e frequenza comune entro 0,3 Hz (congiunto); per vote come in 013.
Uso: ARM=<joint|vote> python run_joint.py <cartella-codice pgd_next> <out.jsonl>"""
import sys, os, time, numpy as np
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here)
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(here,'..','..','BENCHMARKS'))
from bench import images, run
XS=7.5e-4
def jobs():
    N=images.names(); J=[]
    for p in(.30,.15):
        for K in(2,4,8):
            for o in(-8,-6,-4,-2,0):
                snr=10*np.log10(XS/(p*np.sqrt(K)))+o
                for s in range(12): J.append(dict(id=f'p{p}_K{K}_o{o}_{s}',tag=f'p{p}_K{K}_o{o}',img=N[s%len(N)],seed=5000+s,p=p,K=K,o=o,snr=round(float(snr),3)))
    for K in(2,8):
        for s in range(6): J.append(dict(id=f'rumore_K{K}_{s}',tag=f'rumore_K{K}',seed=5100+s,K=K,noise=True,p=0,o=0,snr=0))
    return J
def job(j):
    from bench import images, channels
    import modem2 as M2, eqlong as Q
    if os.environ.get('PGD_GPU')=='1':
        from bench import gacq_gpu; gacq_gpu.install()
    t=time.time(); r=dict(j); K=j['K']
    try:
        if j.get('noise'):
            ws=[np.random.default_rng(j['seed']*100+k).standard_normal(int(64*12000)) for k in range(K)]; true=-1; tags=[24000]*K
        else:
            x=M2.transmit_deep(images.load(j['img']),pilot=j['p']); true={.30:6,.15:7}[j['p']]
            ws=[channels.apply(x,j['snr'],j['seed']*100+k,cfo=14.-1.3*k,ppm=20.) for k in range(K)]
            tags=[int(np.random.default_rng(j['seed']*100+k).uniform(.5,4)*12000) for k in range(K)]   # istante noto (effemeridi)
        if os.environ.get('ARM','joint')=='joint':
            import jacq; g=jacq.joint_known(ws,tags,[-1.3*k for k in range(K)])
            r.update(prof=int(g['prof']),ok=bool(g['prof']==true and abs(g['f']-14.)<.3),f=g['f'],T=g['T'],T2=g['T2'],v=g['v'])
        else:
            jj,B,T=Q.vote(None,ws); fr=[B[k][jj][1] for k in range(K)]
            okf=sum(abs(fr[k]-(14.-1.3*k))<.3 for k in range(K)); Ts=sorted(T[Q.PROFS],reverse=True)
            r.update(prof=int(jj),ok=bool(jj==true and okf*2>=K),okf=int(okf),T=float(Ts[0]),T2=float(Ts[1]))
    except Exception:
        import traceback; r.update(err=traceback.format_exc()[-400:])
    r['sec']=round(time.time()-t,1); return r
if __name__=='__main__':
    run.job=job; run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
