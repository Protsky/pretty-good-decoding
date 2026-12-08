"""Iter. 8 — H6: perdita da granularita' della scala di profili (oggi passo 5 dB) e guadagno di una scala fitta.
Usa la regola di dimensionamento del codice baseline (modem2.setp, profili mono) con il target reso continuo.
Uso: python calcolo.py <cartella pgd>"""
import sys, os, numpy as np
sys.path.insert(0,os.path.abspath(sys.argv[1])); import modem2 as M2
from scipy.stats import chi2, ncx2
def B(t):                                   # byte utili del profilo mono progettato per il target t (dB)
    M2.TARGETS=[t]*8; return sum(M2.setp(8))
ts=np.round(np.arange(-20,5.01,.25),2); Bt=np.array([B(t) for t in ts])
print('target dB -> byte (mono):',', '.join(f'{t:+.0f}:{b}' for t,b in zip(ts,Bt) if t==int(t)))
# l'SNR vero (noto al trasmettitore con incertezza trascurabile, es. bilancio di collegamento) e' uniforme fra -20 e +5;
# con passo D si usa il gradino piu alto <= SNR. Rapporto medio fra byte ottenuti e byte con scala continua.
print('\n== Frazione media dei byte rispetto alla scala continua (SNR uniforme in [-20,+5] dB) ==')
for D in(5,2.5,2,1,.5):
    r=[]
    for s,b in zip(ts,Bt):
        st=-20+np.floor((s+20)/D+1e-9)*D; r.append(Bt[np.argmin(abs(ts-st))]/b)
    print(f'passo {D:4.1f} dB: {100*np.mean(r):5.1f}%  (peggiore {100*min(r):5.1f}%)  profili mono necessari: {int(25/D)+1}')
# costo nell'aggancio: piu firme -> piu ipotesi -> soglia piu alta a P_FA fissa (modello C001, 12 gdl)
print('\n== Costo dell aggancio: soglia a P_FA totale 1e-3, profilo -20 (pilota 10%), T=59.7 s ==')
T=480*280/2250; base=1200/.06*5*2250*2*11
for nprof in(13,26,52,104):
    thr=chi2.isf(1e-3/(base*nprof),12)
    for snr in(-24,-25,-26):
        lam=2*.10*10**(snr/10)*2500*T
        if snr==-24: out=[]
        out.append(f'{snr}: {ncx2.sf(thr,12,lam):.2f}')
    print(f'{nprof:4d} profili: P(rivelazione) '+'  '.join(out))
