"""Iter. 8b: profili -17,5 e -15 con margine continuo (code_mid2), a soglia e a -0,5 dB, 12 semi (stessi della baseline -15 in
010_ccsds_chain/res_pgd.jsonl). Uso: python run_mid2.py <code_mid2> <out.jsonl>"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
def jobs():
    N=images.names(); J=[]
    for t in(-17.5,-15):
        for s in range(12):
            J.append(dict(id=f'mono{t}_at_{s}',tag=f'mono{t}_at',img=N[s%len(N)],seed=1000+s,target=t,mono=True,snr=t))
            J.append(dict(id=f'mono{t}_m05_{s}',tag=f'mono{t}_m05',img=N[s%len(N)],seed=1000+s,target=t,mono=True,snr=t-.5))
    return J
if __name__=='__main__': run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
