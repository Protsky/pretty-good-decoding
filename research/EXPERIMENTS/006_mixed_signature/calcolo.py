"""Iter. 6 — C003 (firma del pilota mista: 30 chip noti + 30 chip dati) contro i concorrenti equi.
Analitico: nessun modem eseguito. Uso: python calcolo.py
Modello: profilo profondo, pilota al 30% della potenza, 60 chip BPSK per passaggio (uno per periodo),
SNR riferito a 2500 Hz, durata T = 480*280/2250 s, K = 8 passaggi, payload utile 824 bit (misura v4).
"""
import numpy as np
from scipy.stats import norm
gx,gw=np.polynomial.hermite_e.hermegauss(200); gw=gw/gw.sum()
def biawgn(s):                      # s = SNR reale per chip (= 2 Es/N0), uscita (C,V) in bit
    sig=1/np.sqrt(s); y=1+sig*gx; i=1-np.log2(1+np.exp(-2*y/sig**2)); C=(gw*i).sum(); return C,(gw*(i-C)**2).sum()
def na_bits(n,s,eps=1e-2):          # approssimazione normale PPV 2010, bit trasportabili in n chip
    C,V=biawgn(s); return min(float(n),max(0.,n*C-np.sqrt(n*V)*norm.isf(eps)+.5*np.log2(n)))   # mai oltre 1 bit/chip
T=480*280/2250; K=8; ap=.30; PAY=824; NCH=60
print('== C003: firma mista contro concorrenti (bit utili in piu rispetto a 824 bit di payload) ==')
for snr in(-27,-28):
    EpN0=ap*10**(snr/10)*2500*T; EsN0=EpN0/NCH; EdN0=(1-ap)*10**(snr/10)*2500*T
    ebn0_main=K*EdN0/PAY                             # Eb/N0 effettivo a cui lavora oggi il codice principale
    # (a) stessa trasmissione registrata K volte: la firma e identica in tutti i passaggi -> 30 chip, SNR sommato
    a=na_bits(30,2*K*EsN0)
    # (b) K trasmissioni distinte, firma diversa per trasmissione: 30 chip per passaggio, SNR per passaggio,
    #     ogni passaggio decodificato da solo (serve un CRC proprio: qui ignorato -> limite superiore)
    b=K*na_bits(30,2*EsN0)
    # (c) concorrente banale: la stessa energia (meta del pilota = 15%) va al codice principale,
    #     allo stesso Eb/N0 operativo -> bit in proporzione all'energia
    c=PAY*(ap/2)/(1-ap)
    print(f'SNR {snr} dB: Ep/N0 per passaggio {10*np.log10(EpN0):.1f} dB, per chip {10*np.log10(EsN0):.1f} dB, Eb/N0 operativo del codice principale {10*np.log10(ebn0_main):+.2f} dB')
    print(f'   (a) stessa trasmissione x{K}: {a:6.1f} bit -> {100*a/PAY:+5.1f}%')
    print(f'   (b) {K} trasmissioni con firme diverse: {b:6.1f} bit -> {100*b/PAY:+5.1f}%  (Eb/N0 equivalente dei chip dati {10*np.log10(K*30*EsN0/b):+.2f} dB)')
    print(f'   (c) 15% di potenza al codice principale: {c:6.1f} bit -> {100*c/PAY:+5.1f}%')
    print( '   aggancio: (a),(b),(c) perdono tutti 3,0 dB di energia nota per l aggancio coerente')
