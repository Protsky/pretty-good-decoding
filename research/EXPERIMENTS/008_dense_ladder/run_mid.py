"""Iter. 8: i profili mono intermedi (-17.5, -12.5, -7.5, -2.5) decodificano alla soglia prevista da setp?
Uso: python run_mid.py <code_mid> <out.jsonl>"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
def jobs():
    N=images.names(); J=[]
    for t in(-17.5,-12.5,-7.5,-2.5):
        for s in range(12):
            J.append(dict(id=f'mono{t}_at_{s}',tag=f'mono{t}_at',img=N[s%len(N)],seed=1000+s,target=t,mono=True,snr=t))
            J.append(dict(id=f'mono{t}_m05_{s}',tag=f'mono{t}_m05',img=N[s%len(N)],seed=1000+s,target=t,mono=True,snr=t-.5))
    for s in range(6): J.append(dict(id=f'rumore_{s}',tag='rumore',noise_only=True,seed=1000+s,target=0))
    return J
if __name__=='__main__': run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
