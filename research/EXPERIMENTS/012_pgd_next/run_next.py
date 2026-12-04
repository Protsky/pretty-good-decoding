"""Iter. 12: prove di non regressione e di funzione della copia candidata research/PRODUCT/pgd_next.
Uso: SET=<A|B|C|D|E> python run_next.py <cartella-codice> <out.jsonl>
 A  griglia e1 (12 semi 1000..1011): mono -20/-10/0 a soglia e -0,5 dB, strati 0 a soglia e -5 dB, fading mp, solo rumore
    -> entrambi i bracci (pgd/ e pgd_next con PGD_RATE=0), confronto appaiato
 B  profili intermedi -17,5/-12,5/-7,5/-2,5 a soglia e -0,5 dB (stessi semi di 008: res_mid / res_mid2)
 C  profondi 8 registrazioni: 30% a -28 dB, 15% a -27 dB (stessi semi di 007: res_p30 / res_p15)
 D  modalita' PGD_CP=8: mono -20 a soglia e -0,5, mono 0 a soglia, solo rumore (stessi semi di 002: res_cp8)
 E  Doppler variabile con ricerca (PGD_RATE=1): mono -20 a 0,03 Hz/s, mono -10 a 0,1 Hz/s (stessi semi di 009)"""
import sys, os
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
def jobs(S):
    N=images.names(); J=[]
    def add(tag,n,seed0,**k):
        for s in range(n): J.append(dict(id=f'{tag}_{s}',tag=tag,img=N[s%len(N)],seed=seed0+s,**k))
    if S=='A':
        for t in(-20,-10,0): add(f'mono{t}_at',12,1000,target=t,mono=True,snr=t); add(f'mono{t}_m05',12,1000,target=t,mono=True,snr=t-.5)
        add('strati0_at',12,1000,target=0,snr=0.); add('strati0_m5',12,1000,target=0,snr=-5.); add('fadmp_strati0',12,1000,target=0,snr=2.,kind='f1487_mp')
        add('rumore',12,1000,noise_only=True,target=0)
    if S=='B':
        for t in(-17.5,-12.5,-7.5,-2.5): add(f'mono{t}_at',12,1000,target=t,mono=True,snr=t); add(f'mono{t}_m05',12,1000,target=t,mono=True,snr=t-.5)
    if S=='C':
        add('deep-28',12,2000,deep=True,passes=8,snr=-28.,target=-25,pilot=.30); add('deep15-27',12,2000,deep=True,passes=8,snr=-27.,target=-25,pilot=.15)
    if S=='D':
        add('mono-20_at',12,1000,target=-20,mono=True,snr=-20.); add('mono-20_m05',12,1000,target=-20,mono=True,snr=-20.5); add('mono0_at',12,1000,target=0,mono=True,snr=0.)
        add('rumore',6,1000,noise_only=True,target=0)
    if S=='E':
        for t,dr in((-20,.03),(-10,.1)):
            for s in range(6): J.append(dict(id=f'mono{t}_r{dr}_{s}',tag=f'mono{t}_r{dr}',img=N[s%len(N)],seed=4000+s,target=t,mono=True,snr=t+3.,drate=dr))
    return J
def job3(j):
    if j.get('pilot'):
        import modem2 as M2
        if not hasattr(M2,'_td'): M2._td=M2.transmit_deep
        p=j['pilot']; M2.transmit_deep=lambda im,papr=None: M2._td(im,papr,pilot=p)
    r=run.job(j)
    try:
        import rate; r['rate']=rate.last
    except ImportError: pass
    return r
if __name__=='__main__':
    run.job=job3; run.run(jobs(os.environ['SET']),sys.argv[2],procs=int(os.environ.get('PROCS','6')))
