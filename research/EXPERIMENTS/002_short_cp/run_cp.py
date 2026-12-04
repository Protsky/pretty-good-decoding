"""Iter. 2: CP 8 contro 24, stessi semi e realizzazioni. Uso: python run_cp.py <cartella-codice> <out.jsonl>"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
def jobs():
    N=images.names(); J=[]
    def add(tag,n,**k):
        for s in range(n): J.append(dict(id=f'{tag}_{s}',tag=tag,img=N[s%len(N)],seed=1000+s,**k))
    for t in(-20,-10,0): add(f'mono{t}_at',24,target=t,mono=True,snr=t); add(f'mono{t}_m05',12,target=t,mono=True,snr=t-.5)
    add('fadmp_strati0',12,target=0,snr=2.,kind='f1487_mp'); add('fadmd_strati0',12,target=0,snr=3.,kind='f1487_md')
    add('rumore',6,noise_only=True,target=0)
    return J
if __name__=='__main__': run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
