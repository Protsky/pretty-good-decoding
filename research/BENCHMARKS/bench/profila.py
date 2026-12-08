"""Profilo del ricevitore su un caso profondo (8 registrazioni) o mono. Uso: python profila.py <cartella-codice> [deep|mono] [passaggi]"""
import sys, os, cProfile, pstats, time
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bench import run
kind=sys.argv[2] if len(sys.argv)>2 else 'deep'; K=int(sys.argv[3]) if len(sys.argv)>3 else 8
j=dict(id='p',tag='p',img='astronaut',seed=2001,deep=True,passes=K,snr=-26.,target=-25) if kind=='deep' else dict(id='p',tag='p',img='astronaut',seed=1000,target=-20,mono=True,snr=-20)
run.job(dict(j,passes=1) if kind=='deep' else j)   # riscaldamento (compilazione numba)
t=time.time(); pr=cProfile.Profile(); pr.enable(); r=run.job(j); pr.disable()
print(r, 'secondi', round(time.time()-t,1))
pstats.Stats(pr).sort_stats('cumulative').print_stats(25)
pstats.Stats(pr).sort_stats('tottime').print_stats(20)
