"""Iter. 13 (H10): probabilita' di aggancio del voto multi-registrazione (eqlong.vote) in funzione di pilota p, registrazioni K, SNR S.
Previsione (aggancio non coerente fra registrazioni, deflessione ∝ sqrt(K)): il successo dipende da x = p*S*sqrt(K);
soglia stimata dall'iter. 7 (profondo 15%, K=8: ok a -27 dB, no a -28 dB): x* ≈ 7,5e-4 (-31,2 dB).
Griglia: SNR = x*/(p*sqrt(K)) * 10^(o/10), o in {-4,-2,0,+2} dB. Successo: profilo giusto e frequenza entro 0,3 Hz in >= meta' delle registrazioni.
Uso: python run_acq.py <cartella-codice pgd_next> <out.jsonl>"""
import sys, os, json, time, numpy as np
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
XS=7.5e-4
def jobs():
    N=images.names(); J=[]
    for p in(.30,.15):
        for K in(2,4,8):
            for o in(-4,-2,0,2):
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
    t=time.time(); r=dict(j)
    try:
        if j.get('noise'):
            ws=[np.random.default_rng(j['seed']*100+k).standard_normal(int(64*12000)) for k in range(j['K'])]; true=-1
        else:
            x=M2.transmit_deep(images.load(j['img']),pilot=j['p']); true={.30:6,.15:7}[j['p']]
            ws=[channels.apply(x,j['snr'],j['seed']*100+k,cfo=14.-1.3*k,ppm=20.) for k in range(j['K'])]
        jj,B,T=Q.vote(None,ws); fr=[B[k][jj][1] for k in range(len(ws))]
        okf=sum(abs(fr[k]-(14.-1.3*k))<.3 for k in range(len(ws)))
        Ts=sorted(T[Q.PROFS],reverse=True)
        r.update(prof=int(jj),ok=bool(jj==true and okf*2>=len(ws)),okf=int(okf),T=float(Ts[0]),T2=float(Ts[1]))
    except Exception:
        import traceback; r.update(err=traceback.format_exc()[-300:])
    r['sec']=round(time.time()-t,1); return r
if __name__=='__main__':
    run.job=job; run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
