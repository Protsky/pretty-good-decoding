"""Iter. 11 (H20b): robustezza ai difetti di una catena radio reale, senza hardware.
Rumore di fase (Wiener, larghezza di riga phn Hz) e quantizzazione dell'ADC (qbits, AGC con 4 sigma di margine).
Previsione: con una stima coerente su ~60 s la varianza di fase accumulata e' 2*pi*phn*T, quindi senza inseguimento della fase
il degrado inizia gia' verso phn ~ 1e-3 Hz; la quantizzazione a 8 bit (RTL-SDR) non deve costare quasi nulla.
Profili mono -10 e -20 con 3 dB di margine, 6 semi per punto. Uso: python run_rf.py <cartella-codice> <out.jsonl>"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
def jobs():
    N=images.names(); J=[]
    for t in(-10,-20):
        for ph in(0.,.001,.01,.1,1.):
            for s in range(6): J.append(dict(id=f'mono{t}_phn{ph}_{s}',tag=f'mono{t}_phn{ph}',img=N[s%len(N)],seed=6000+s,target=t,mono=True,snr=t+3.,phn=ph))
        for qb in(8,6,4):
            for s in range(6): J.append(dict(id=f'mono{t}_q{qb}_{s}',tag=f'mono{t}_q{qb}',img=N[s%len(N)],seed=6000+s,target=t,mono=True,snr=t+3.,qbits=qb))
    return J
if __name__=='__main__': run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
