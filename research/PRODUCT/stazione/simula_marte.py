"""Simulatore di passaggio: un orbiter marziano (fittizio, "ARES-PGD") scatta un'immagine ogni tanto e la trasmette con PGD.
Produce un lungo WAV a 12 kHz come quello che uscirebbe dal ricevitore SSB/SDR, piu' un manifesto JSON con la "verita'"
(usato solo per la verifica finale, mai dal ricevitore).

Uso: python simula_marte.py [--immagini 6] [--intervallo 90] [--seme 7] [--out passaggio_marte.wav]
Ogni trasmissione dura ~60 s; fra una e l'altra c'e' solo rumore. L'SNR segue la geometria dell'orbita (sale e scende),
la frequenza deriva lentamente (Doppler residuo <= 0,002 Hz/s, entro cio' che il ricevitore attuale regge)."""
import os, sys, json, argparse, numpy as np
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(os.path.join(H,'..','..','..'))
sys.path.insert(0,os.path.join(R,'pgd')); sys.path.append(os.path.join(R,'research','BENCHMARKS'))
import modem as Mo, modem2 as M2, channel as C
from bench import images
FS=Mo.FS
SCENE=['nasa/mars_5_14_20_MGS_M.png','nasa/mars_5_17_40_MGS_M.png','nasa/mars_6_30_50_MGS_M.png','nasa/moon_5_14_20_LRO_W.png',
       'nasa/gibs_sahara_2025-07-12.png','nasa/gibs_alpi_2025-07-12.png','nasa/gibs_mare_2025-07-12.png','nasa/gibs_australia_2025-07-12.png']
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--immagini',type=int,default=6); ap.add_argument('--intervallo',type=float,default=90.)
    ap.add_argument('--seme',type=int,default=7); ap.add_argument('--out',default=os.path.join(H,'dati','passaggio_marte.wav'))
    a=ap.parse_args(); rng=np.random.default_rng(a.seme); os.makedirs(os.path.dirname(a.out),exist_ok=True)
    n=a.immagini; start0=8.; total=start0+n*a.intervallo+10.
    y=np.zeros(int(total*FS)); man=dict(fs=FS,durata_s=total,orbiter='ARES-PGD (fittizio)',trasmissioni=[])
    # profilo dell'orbita: SNR (in 2500 Hz) piu' alto a meta' passaggio
    for k in range(n):
        ph=(k+.5)/n; snr=-14.+8.*np.sin(np.pi*ph)+rng.normal(0,.4)        # da circa -14 a -6 dB
        target=-10 if snr>-9.5 else -15                                    # il veicolo sceglie il profilo dal bilancio previsto
        nome=SCENE[k%len(SCENE)]; im=images.load(nome)
        x=M2.transmit(im,target,5,True)                                     # potenza ~1
        t0=start0+k*a.intervallo+rng.uniform(-3,3); i0=int(t0*FS)
        f0=14.+.0015*(t0)+rng.normal(0,.3)                                   # deriva lenta di frequenza
        z=C.analytic(x)*np.exp(2j*np.pi*(f0*np.arange(len(x))/FS+.5*.0015*(np.arange(len(x))/FS)**2))
        amp=np.sqrt(10**(snr/10)*2500/(FS/2))                               # rumore a densita' unitaria su FS/2
        seg=np.real(z)*amp; y[i0:i0+len(seg)]+=seg[:len(y)-i0]
        man['trasmissioni'].append(dict(k=k,immagine=nome,inizio_s=round(t0,2),durata_s=round(len(x)/FS,2),snr_db=round(float(snr),2),profilo=target,offset_hz=round(float(f0),2)))
        print(f'immagine {k+1}/{n}: {os.path.basename(nome):28s} t={t0:6.1f} s  SNR {snr:+5.1f} dB  profilo {target}')
    y+=rng.standard_normal(len(y))                                          # rumore del ricevitore, sempre presente
    wavfile.write(a.out,FS,(y/np.abs(y).max()*.9*32767).astype(np.int16))
    json.dump(man,open(os.path.splitext(a.out)[0]+'.json','w'),indent=1)
    print(f'scritto {a.out}: {total/60:.1f} minuti')
if __name__=='__main__': main()
