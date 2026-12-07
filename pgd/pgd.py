#!/usr/bin/env python3
"""Pretty Good Decoding (pgd)
  pgd.py encode foto.jpg out.wav [--target -10] [--mono] [--papr 5]
  pgd.py encode video.mp4 out.wav --video [--target -10]      32 fotogrammi 128x128 (2 al s), modalita' mono
  pgd.py decode ric1.wav [ric2.wav ...] out.png|out.mp4        piu' WAV = passaggi sommati
  pgd.py sim foto.jpg|video.mp4 SNR prova.wav [--target -10] [--mono|--video] [--fading]   (SNR in 2500 Hz)
  --target: -20 -15 -10 -5 0 5, oppure -25 = profondo (pilota forte, per sommare passaggi)
  --freq HZ: in decode, scostamento atteso del segnale se l'oscillatore e' calibrato (ricerca +-2 Hz invece di +-60)
  --mono: tutta la potenza su un punto di lavoro (nessun margine sotto soglia)
  --turbo: codice turbo della versione 1 (per decodificare registrazioni vecchie); default: codice polare
"""
import sys, numpy as np, source as S, modem as Mo, modem2 as M2
from scipy.io import wavfile
from scipy.signal import resample_poly
from math import gcd
def rd(p):
    fs,w=wavfile.read(p); w=w.astype(float); w=w.mean(1) if w.ndim>1 else w
    g=gcd(fs,Mo.FS); w=resample_poly(w,Mo.FS//g,fs//g) if fs!=Mo.FS else w
    return w/(np.sqrt(np.mean(w**2))+1e-12)
def wr(p,w): wavfile.write(p,Mo.FS,(w/np.abs(w).max()*.9*32767).astype(np.int16))
def frames(p,fps=2,t0=0):
    """32 fotogrammi 128x128 dal video (ffmpeg)"""
    import subprocess
    cmd=['ffmpeg','-v','error','-ss',str(t0),'-i',p,'-vf',f"fps={fps},crop='min(iw,ih)':'min(iw,ih)',scale=128:128:flags=area,format=rgb24",'-frames:v','32','-f','rawvideo','-']
    b=np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.uint8).reshape(-1,128,128,3)
    if len(b)<32: b=np.concatenate([b,np.repeat(b[-1:],32-len(b),0)])
    return b
def main():
    a=sys.argv[1:]; o={'--papr':5.,'--target':-10.,'--freq':None}
    for k in o:
        if k in a: i=a.index(k); o[k]=float(a[i+1]); del a[i:i+2]
    if o['--freq'] is not None:
        import eqlong; eqlong.FC=o['--freq']
    fade='--fading' in a; mono='--mono' in a; video='--video' in a
    if '--turbo' in a: Mo.CODE='turbo'
    a=[x for x in a if x not in('--fading','--mono','--video','--turbo')]
    if video: mono=True
    if len(a)<3 or a[0] not in('encode','decode','sim') or int(o['--target']) not in M2.TARGETS[:6]+[-25]: sys.exit(__doc__)
    if a[0]=='decode':
        from PIL import Image
        import gaps
        im,n,al,rx,log,gi=gaps.receive_auto([rd(p) for p in a[1:-1]])
        if gi: print(f"modalita' buchi: {gi['segmenti']} tratti di audio ricomposti")
        for p,r in zip(a[1:-1],rx): print(f'{p}: profilo {('profondo' if r.j in(6,7) else M2.TARGETS[r.j%8]) if r.j in M2.PROFS else "?"} dB{" mono" if r.j>=8 else ""}, offset {r.sync[0]:+.2f} Hz'+(f', SNR {10*np.log10(r.snr):.1f} dB' if hasattr(r,'snr') else ''))
        if im is None: sys.exit('nessuno strato verificato dal CRC: nessuna immagine scritta')
        print(f'{n}/{sum(Mo.SIZES)} byte verificati, residuo analogico: {"si" if (al and Mo.A_AN>0) else "no"}, equalizzatore lungo: {"si" if "lungo" in log else "no"}')
        if a[-1].endswith('.mp4'):
            import vid3 as V, eqlong, subprocess
            v=V.synth(eqlong.receive.last,16,2).round().astype(np.uint8).repeat(3,1).repeat(3,2)
            subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{v.shape[2]}x{v.shape[1]}','-r','6','-i','-','-pix_fmt','yuv420p',a[-1]],input=v.tobytes(),check=True)
        else: Image.fromarray(im.round().astype(np.uint8)).save(a[-1])
    else:
        if video:
            import vid3 as V; fr=frames(a[1]); x=M2.transmit(None,int(o['--target']),o['--papr'],True,coef=V.analyze(fr,16,2))
        else: x=None
        x=x if x is not None else M2.transmit(S.load(a[1]),int(o['--target']),o['--papr'],mono) if int(o['--target'])!=-25 else M2.transmit_deep(S.load(a[1]),o['--papr'])
        if a[0]=='encode': z=np.zeros(Mo.FS//2); wr(a[2],np.r_[z,x,z])
        else:
            import channel as C; wr(a[3],C.apply(x,float(a[2]),1,df=15,ppm=20,fade=(.001,.5) if fade else None))
if __name__=='__main__': main()
