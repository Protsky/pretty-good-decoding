"""Iter. 14 (H23) decodifica completa: profili profondi con K=8 registrazioni, ricevitore pgd_next con e senza
informazione laterale (istante d'inizio e scarto di frequenza relativo noti, come dalle effemeridi).
Stessi semi della 012 C / 007 (2000+s). ARM=noto|base. Uso: ARM=.. python run_dec.py <cartella code di 014> <out.jsonl>"""
import sys, os, numpy as np
here=os.path.dirname(os.path.abspath(__file__)); code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(here,'..','..','BENCHMARKS'))
from bench import images, run
def jobs():
    N=images.names(); J=[]
    for p,snrs in((.15,(-28.,-29.,-30.)),(.30,(-29.,-30.,-31.))):
        for s_ in snrs:
            for s in range(6): J.append(dict(id=f'p{p}_{s_}_{s}',tag=f'p{p}_{s_}',img=N[s%len(N)],seed=2000+s,deep=True,passes=8,snr=s_,target=-25,pilot=p))
    return J
def job3(j):
    import modem2 as M2, eqlong as Q
    if not hasattr(M2,'_td'): M2._td=M2.transmit_deep
    p=j['pilot']; M2.transmit_deep=lambda im,papr=None: M2._td(im,papr,pilot=p)
    K=j['passes']
    Q.SIDE=([int(np.random.default_rng(j['seed']*100+k).uniform(.5,4)*12000) for k in range(K)],[-1.3*k for k in range(K)]) if os.environ.get('ARM')=='noto' else None
    r=run.job(j); r['arm']=os.environ.get('ARM'); return r
if __name__=='__main__':
    run.job=job3; run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
