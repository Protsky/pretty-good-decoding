# T4: JM=2|4|16|64, T4=1 -> solo K=1, 12 semi, SNR -33..-39
"""H25/H26 misura: beacon con J=64 messaggi (6 bit) nella firma, tutta la potenza nel pilota. ARM=joint (tempi noti) | sep
(aggancio per registrazione, somma come eqlong.vote). Successo: messaggio giusto (e frequenza entro 0,3 Hz per il congiunto).
Uso: ARM=.. python run_beacon.py <cartella-codice pgd_next> <out.jsonl>"""
import sys, os, time, numpy as np
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here)
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(here,'..','..','BENCHMARKS'))
from bench import run
JM=int(os.environ.get('JM','64'))
def jobs():
    J=[]
    for K in ((1,) if os.environ.get('T4') else (1,4,8)):
        for s_ in ((-33.,-35.,-37.,-39.) if os.environ.get('T4') else (-35.,-37.,-39.,-33.,-41.)):
            for s in range(12 if os.environ.get('T4') else 8): J.append(dict(id=f'b{JM}_K{K}_{s_}_{s}',tag=f'b{JM}_K{K}_{s_}',seed=6000+s,K=K,snr=s_,J=JM,msg=int(np.random.default_rng(6000+s).integers(JM))))
    return J
def job(j):
    from bench import channels
    import beacon as Bc, gacq
    if os.environ.get('PGD_GPU')=='1':
        from bench import gacq_gpu; gacq_gpu.install()
    t=time.time(); r=dict(j); K=j['K']
    try:
        profs=Bc.use(j['J']); x=Bc.tx(j['msg'],j['J'])
        ws=[channels.apply(x,j['snr'],j['seed']*100+k,cfo=14.-1.3*k,ppm=20.) for k in range(K)]
        if os.environ.get('ARM','joint')=='joint':
            tags=[int(np.random.default_rng(j['seed']*100+k).uniform(.5,4)*12000) for k in range(K)]
            import jacq; g=jacq.joint_known(ws,tags,[-1.3*k for k in range(K)],profs)
            r.update(dec=int(g['prof']),ok=bool(g['prof']==j['msg'] and abs(g['f']-14.)<.3),T=g['T'],T2=g['T2'])
        else:
            T=np.zeros(len(profs))
            for w in ws:
                g=gacq.gacq_fast(w,tuple(profs))
                for m in profs: T[m]+=g[m][0]
            d=int(T.argmax()); s=np.sort(T)[::-1]; r.update(dec=d,ok=bool(d==j['msg']),T=float(s[0]),T2=float(s[1]))
    except Exception:
        import traceback; r.update(err=traceback.format_exc()[-400:])
    r['sec']=round(time.time()-t,1); return r
if __name__=='__main__':
    run.job=job; run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
