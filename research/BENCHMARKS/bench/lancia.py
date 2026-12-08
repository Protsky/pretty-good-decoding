"""Lancia piu' esperimenti in parallelo senza sovraccaricare la CPU.
Ogni processo di lavoro usa 1 thread (OpenBLAS/numba/ricevitore) e priorita' bassa, cosi' il PC resta usabile.
Uso: python lancia.py <runner.py> <cartella-codice> <out.jsonl> <processi>[g] [...]   (suffisso g: quei processi usano anche la GPU)
I runner riprendono saltando gli id gia' presenti nel file di uscita.
Misura del 4/12/2026 (Ryzen 7 9800X3D): senza questi limiti 20 processi aprivano ~32 thread ciascuno (OpenBLAS usa tutti i core).
REGOLA GPU (4/12/2026 sera): al massimo ~5 processi 'g' in totale. Ogni processo GPU tiene un contesto CUDA anche mentre aspetta
in coda; con 11 processi la memoria della GTX 1080 Ti (condivisa con altri programmi) era piena e la GPU rallentava ~10x:
riducendo da 11 a 5 processi le prove completate in 5 minuti sono passate da 28 a 269."""
import os, subprocess, sys
a=sys.argv[1:]
if not a or len(a)%4: sys.exit(__doc__)
env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1', CIRRUS_TH='1')
flags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0)
P=[]
for i in range(0,len(a),4):
    run,code,out,n=a[i:i+4]; gpu=n.endswith('g'); n=n.rstrip('g')    # "3g" = 3 processi che usano anche la GPU
    e=dict(env,PROCS=n,PGD_GPU='1' if gpu else '0')
    err=open(os.path.splitext(out)[0]+'_err.txt','a')
    P.append((out,subprocess.Popen([sys.executable,run,code,out],env=e,stderr=err,creationflags=flags)))
    print('avviato',run,'->',out,'processi',n,flush=True)
for out,p in P: print('finito',out,'codice',p.wait(),flush=True)
