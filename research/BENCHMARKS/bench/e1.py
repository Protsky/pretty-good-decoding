"""E1: baseline. Uso: python -m bench.e1 <cartella-codice> <out.jsonl>"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bench import images, run
def jobs():
  N=images.names(); J=[]
  def add(tag,**k):
    for s in range(int(os.environ.get("NSEED","48"))): J.append(dict(id=f'{tag}_{s}',tag=tag,img=N[s%len(N)],seed=1000+s,**k))
  for t in(-20,-10,0):
      add(f'mono{t}_at',target=t,mono=True,snr=t); add(f'mono{t}_m05',target=t,mono=True,snr=t-.5)
  add('strati0_at',target=0,snr=0.); add('strati0_m5',target=0,snr=-5.)
  add('fadmp_strati0',target=0,snr=2.,kind='f1487_mp')
  add('rumore',noise_only=True,target=0)
  return J
if __name__=='__main__':
  run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
