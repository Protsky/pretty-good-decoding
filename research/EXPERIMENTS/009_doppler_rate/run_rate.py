"""Iter. 9 (H16): curva di rottura del ricevitore al variare della velocita' del Doppler (Hz/s).
Profili mono -10 e -20 con 3 dB di margine (SNR = target+3), cfo iniziale 14 Hz, deriva di clock 20 ppm, 6 semi per punto.
Previsione (V006): degrado da ~1e-3 Hz/s (coerenza su 60 s), aggancio a blocchi da 7,5 s in crisi verso ~0,05 Hz/s.
Uso: python run_rate.py <cartella-codice> <out.jsonl>"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
RATES=(0.,.0003,.001,.003,.01,.03,.1,.3,1.)
def jobs():
    N=images.names(); J=[]
    for t in(-10,-20):
        for dr in RATES:
            for s in range(6): J.append(dict(id=f'mono{t}_r{dr}_{s}',tag=f'mono{t}_r{dr}',img=N[s%len(N)],seed=4000+s,target=t,mono=True,snr=t+3.,drate=dr))
    return J
if __name__=='__main__': run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
