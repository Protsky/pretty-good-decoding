"""Iter. 9 fase 2 (H16): ricerca della velocita' del Doppler (Hz/s) come ripiego del ricevitore base.
Il segnale ricevuto (reale, 12 kHz) viene "dechirpato": z -> z*exp(-j*pi*a*t^2) sul segnale analitico, poi parte reale.
La scelta di a non dipende dall'origine dei tempi (un errore d'origine diventa uno scarto di frequenza, gia' cercato dal ricevitore).
Griglia a due livelli (vedi Pgdproofs/DopplerRate.lean):
  grossa: passo DC=0,01 Hz/s su [RC-RMAX, RC+RMAX], aggancio non coerente a 20 blocchi da 3 s
          (perdita dentro il blocco con scarto <= DC/2: Var <= pi^2 DC^2 T^4/720 = 1,1e-4 rad^2 a T=3 s; il limite vero e' lo scarto di frequenza fra i blocchi, V007e);
  fine:   passo DF=0,002 Hz/s attorno ai 3 migliori, aggancio a 6 blocchi da 10 s (quello del ricevitore base):
          scarto residuo <= 0,001 Hz/s, sotto la tolleranza misurata del ricevitore base (0,003 Hz/s, iter. 9 fase 1).
Costo: (2*RMAX/DC+1) agganci grossi + <=15 fini."""
import os, numpy as np, channel as C, modem2 as M2, gacq
FS=12000; DC=.01; DF=.002
RMAX=float(os.environ.get('PGD_RMAX','0.1')); RC=float(os.environ.get('PGD_RC','0'))
last=None
def dechirp(w,a):
    if a==0: return w
    z=C.analytic(w); tt=np.arange(len(z))/FS; return np.real(z*np.exp(-1j*np.pi*a*tt**2))
def score(w,a,nb):
    g=gacq.gacq_fast(dechirp(w,a),tuple(M2.PROFS),nb=nb); return max(v[0] for v in g.values())
def estimate(w,rmax=None,rc=None,top=3):
    rmax=RMAX if rmax is None else rmax; rc=RC if rc is None else rc; m=int(round(rmax/DC))
    ac=rc+np.arange(-m,m+1)*DC; sc=np.array([score(w,a,20) for a in ac])
    cand=[ac[i] for i in np.argsort(-sc)[:top]]; seen={}
    for c in cand:
        for a in c+np.arange(-2,3)*DF:
            k=round(float(a),6)
            if k not in seen: seen[k]=score(w,k,6)
    a=max(seen,key=seen.get)
    return a,dict(a=a,fine=seen[a],coarse_best=float(ac[sc.argmax()]),coarse_q=float(sc.max()/np.median(sc)))

# ---- versione 2 (veloce): chirp centrato a meta' registrazione, passo di frequenza adattato ai blocchi, stadio fine in finestra stretta
# Idee: (1) con il dechirp centrato in tc la frequenza istantanea in tc non dipende da a: la frequenza trovata nello stadio
#   grosso vale anche per tutti i punti fini, quindi lo stadio fine cerca solo +-FW Hz invece di +-60 Hz.
# (2) con blocchi da 3 s (nb=20) un passo di 0,15 Hz lascia uno scarto <= 0,075 Hz: per V007d la varianza della fase lineare
#   e' pi^2 0,075^2 3^2 / 3 = 0,167, quindi per V007a la potenza coerente resta >= 0,83 (-0,8 dB); costa 2,5 volte meno.
FSC=float(os.environ.get('PGD_FSC','0.15')); FW=float(os.environ.get('PGD_FW','0.5'))
def dechirp_c(w,a,tc):
    if a==0: return w
    z=C.analytic(w); tt=np.arange(len(z))/FS-tc; return np.real(z*np.exp(-1j*np.pi*a*tt**2))
def score2(w,a,nb,tc,fstep=.06,fc=0.,fmax=60.):
    g=gacq.gacq_fast(dechirp_c(w,a,tc),tuple(M2.PROFS),nb=nb,fc=fc,fmax=fmax,fstep=fstep); j=max(g,key=lambda k:g[k][0]); return g[j][0],g[j][1]
def estimate2(w,rmax=None,rc=None,top=3):
    rmax=RMAX if rmax is None else rmax; rc=RC if rc is None else rc; m=int(round(rmax/DC)); tc=len(w)/FS/2
    ac=rc+np.arange(-m,m+1)*DC; r=[score2(w,a,20,tc,fstep=FSC) for a in ac]; sc=np.array([x[0] for x in r])
    seen={}
    for i in np.argsort(-sc)[:top]:
        for a in ac[i]+np.arange(-2,3)*DF:
            k=round(float(a),6)
            if k not in seen: seen[k]=score2(w,k,6,tc,fc=r[i][1],fmax=FW)
    a=max(seen,key=lambda k:seen[k][0])
    return a,dict(a=a,tc=tc,fine=seen[a][0],f=seen[a][1],coarse_best=float(ac[sc.argmax()]),coarse_q=float(sc.max()/np.median(sc)),v=2)
