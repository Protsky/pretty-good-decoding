"""Verifica della previsione C2: a K=8 con aggancio di oggi la frazione ottima di pilota e' ~10% (modello), non 15%.
Bracci: PGD_P7 = 0.15 / 0.10 / 0.07 (profilo profondo 7, stessa firma; byte 126 / 133 / 138). Stessi semi 2000+s.
Uso: PGD_P7=.. python run_pil.py <cartella code di 014> <out.jsonl>"""
import sys, os
here=os.path.dirname(os.path.abspath(__file__)); code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(here,'..','..','BENCHMARKS'))
from bench import images, run
def jobs():
    N=images.names(); J=[]
    for s_ in (-27.5,-28.):
        for s in range(8): J.append(dict(id=f'p7_{s_}_{s}',tag=f'p7_{s_}',img=N[s%len(N)],seed=2000+s,deep=True,passes=8,snr=s_,target=-25,pil=float(os.environ.get('PGD_P7','0.15'))))
    return J
def job3(j):
    import modem2 as M2
    if not hasattr(M2,'_td'): M2._td=M2.transmit_deep
    M2.transmit_deep=lambda im,papr=None: M2._td(im,papr,pilot=.15)      # profilo 7 (frazione da PGD_P7)
    return run.job(j)
if __name__=='__main__':
    run.job=job3; run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
