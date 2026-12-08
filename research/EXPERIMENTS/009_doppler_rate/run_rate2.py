"""Iter. 9 fase 2: stessi lavori e semi di run_rate.py, ricevitore con ricerca della velocita' del Doppler (code/).
Uso: python run_rate2.py <cartella-codice> <out.jsonl>   (PGD_RMAX, PGD_RC: ampiezza e centro della ricerca in Hz/s)"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from bench import run
import run_rate
def job2(j):
    r=run.job(j); import rate; r['rate']=rate.last; r['rmax']=rate.RMAX; r['rc']=rate.RC; return r
if __name__=='__main__':
    run.job=job2; J=run_rate.jobs(); sel=os.environ.get('SEL')
    if sel: J=[j for j in J if any(j['tag']==t for t in sel.split(','))]
    run.run(J,sys.argv[2],procs=int(os.environ.get('PROCS','6')))
