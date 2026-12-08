"""Iter. 7 (H7): profilo profondo con pilota 15% (code_p15, 126 B) contro 30% (pgd/, 103 B), 8 registrazioni della stessa trasmissione.
Stessi semi e realizzazioni di rumore nei due bracci. Uso: python run_deep.py <cartella-codice> <out.jsonl>"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
def jobs():
    N=images.names(); J=[]
    for snr in(-26,-27,-28):
        for s in range(12): J.append(dict(id=f'deep{snr}_{s}',tag=f'deep{snr}',img=N[s%len(N)],seed=2000+s,deep=True,passes=8,snr=float(snr),target=-25))
    for s in range(6): J.append(dict(id=f'rumore_{s}',tag='rumore',noise_only=True,seed=3000+s,target=-25))
    return J
if __name__=='__main__': run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
