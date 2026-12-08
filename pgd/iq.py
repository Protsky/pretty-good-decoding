#!/usr/bin/env python3
"""Decode from SDR IQ recordings (RTL-SDR and others).
  iq.py decode file.cu8 --rate 240000 --offset 25000 out.png     offset = USB suppressed carrier vs. centre (Hz)
  iq.py decode file.wav --offset 25000 out.png                   IQ WAV (SDR++, SDR#, GQRX...)
  --range 5000  search width (Hz)   --direct  no search: oscillator within +-60 Hz and stable
  --key key.bin verify commands / authenticated telemetry   --turbo  version 1 code   --json  machine-readable"""
import sys, numpy as np, modem as Mo, gaps as G, pgd as Ci
from modem import FB,PER,L,CP,N,PT
from numba import njit, prange
from scipy.signal import resample_poly, firwin
from math import gcd
import scipy.fft as sfft
from concurrent.futures import ThreadPoolExecutor
@njit(nogil=True,cache=True)
def fold(y,ph,n):
    a=np.zeros(n,np.float32)
    for u in range(y.shape[0]):
        for i in range(y.shape[1]): a[ph[u,i]]+=y[u,i]
    return a
RW=24000
def load(path,rate=None):
    if path.endswith('.wav'):
        from scipy.io import wavfile
        fs,w=wavfile.read(path,mmap=True); 
        if w.ndim<2: raise ValueError('WAV mono: usa cirrus.py decode')
        if w.dtype==np.uint8: z=(w[:,0].astype(np.float32)-127.5)+1j*(w[:,1].astype(np.float32)-127.5)
        else: z=w[:,0].astype(np.float32)+1j*w[:,1].astype(np.float32)
        return z.astype(np.complex64),fs
    b=np.memmap(path,np.uint8,'r'); b=b[:len(b)//2*2]; return ((b[::2].astype(np.float32)-127.4)+1j*(b[1::2].astype(np.float32)-127.4)).astype(np.complex64),rate
def front(z,fs,offset):
    """sintonizza su offset+1500 Hz e decima a 24 kHz complessi; toglie la DC"""
    z=z-z.mean(); n=len(z); out=[]; z=z/(np.sqrt(np.mean(np.abs(z)**2))+1e-9)
    ph=np.exp(-2j*np.pi*((offset+1500.)/fs*np.arange(n)%1.0)).astype(np.complex64); z=z*ph; del ph
    g=gcd(int(fs),RW); return resample_poly(z,RW//g,int(fs)//g).astype(np.complex64)
@njit(parallel=True,cache=True)
def hough(C,dr,nf_drift):
    """C[chunk,f,phi]; dr: spostamenti in bin per (deriva,chunk) -> (val, deriva, f, phi)"""
    nd=dr.shape[0]; nc,nf,np_=C.shape; best=np.full((nd,4),-1e9)
    for d in prange(nd):
        for f in range(nf):
            for p in range(np_):
                a=0.; n=0
                for c in range(nc):
                    g=f+dr[d,c]
                    if g>=0 and g<nf: a+=C[c,g,p]; n+=1
                if n>=nc*3//4:
                    v=a/np.sqrt(n)
                    if v>best[d,0]: best[d,0]=v; best[d,1]=f; best[d,2]=p; best[d,3]=n
    return best
def search(x,fmax=5000,rmax=3.,chunk=4,step=5.,verbose=False,free=False):
    """x: complessi a 24 kHz centrati; trova f(t) del segnale col solo pilota"""
    fs=2*FB*2; z=resample_poly(x,fs//3000,RW//3000) if fs%3000==0 else None      # 9 kHz... banda +-4.5 kHz
    z=resample_poly(x,3,4) ; fs=18000; dec=fs//FB                                   # 18 kHz: 8 campioni/simbolo chip
    P=PER*L; nchunk=max(1,int(len(z)/fs//chunk)); fr=np.arange(-fmax,fmax+1,step); Cs=np.zeros((nchunk,len(fr),P//2),np.float32)
    n=chunk*fs; nf=n+2*L*dec; nf=int(2**np.ceil(np.log2(nf))); df=fs/nf; T=[]
    F=np.fft.fftfreq(nf,1/fs)
    for u in range(PER):
        t=np.zeros(L*dec,complex); t[::dec]=np.concatenate([PT[u,-CP:],PT[u]]); T.append(np.conj(np.fft.fft(t,nf))*Mo.rrc(F))
    # spettro utile: +-FB/2(1+RO) -> si lavora a 1 campione per chip*2
    nb=int(nf*(2*FB)/fs)//2*2; idx=np.concatenate([np.arange(nb//2),np.arange(-nb//2,0)]); Tb=np.array([t[idx] for t in T]).astype(np.complex64); pool=ThreadPoolExecutor(8)
    for c in range(nchunk):
        s=z[c*n:(c+1)*n]; Z=np.fft.fft(s,nf)
        psd=np.convolve(np.abs(Z)**2,np.ones(65)/65,'same'); Zw=Z/np.sqrt(psd+1e-12)    # sbianca: portanti spurie e DC non dominano
        rate=nb/nf*fs; spc=rate/FB; npos=int(n/fs*rate-L*spc); PH=[((c*n/fs*FB+np.arange(npos)/spc-u*L)%P/2).astype(np.int64)%(P//2) for u in range(PER)]
        Zw=Zw.astype(np.complex64)
        def one(i):
            k=int(round(fr[i]/df)); y=sfft.ifft(Zw[(idx+k)%nf][None]*Tb,axis=1); y=y.real**2+y.imag**2; m=y.mean(); acc=fold(np.minimum(y[:,:npos],8*m),PHa,P//2)
            Cs[c,i]=(acc-acc.mean())/(acc.std()+1e-9)
        PHa=np.array(PH); list(pool.map(one,range(len(fr))))
    dr=np.arange(-rmax,rmax+.01,.25); tc=(np.arange(nchunk)-(nchunk-1)/2)*chunk; D=np.round(dr[:,None]*tc[None]/step).astype(np.int64)
    if free:      # buchi: fase libera per blocco (max su tutte le fasi)
        Cm=Cs.max(2,keepdims=True); Cm=(Cm-np.median(Cm,1,keepdims=True)); Ch=np.ascontiguousarray(np.repeat(Cm,2,2))
    else: Ch=Cs
    b=hough(Ch,D,0); d=int(b[:,0].argmax()); v,f0,ph=b[d,0],fr[int(b[d,1])],int(b[d,2])*2
    # affina: picco per chunk attorno alla retta
    pts=[]
    for c in range(nchunk):
        g=int(b[d,1])+D[d,c]
        if 2<=g<len(fr)-2:
            q=(Cs[c,g-2:g+3].max(1) if free else Cs[c,g-2:g+3][:,[(ph//2+a)%(P//2) for a in(-1,0,1)]].max(1)); q=q-(np.median(Cs[c].max(1)) if free else 0); q=np.maximum(q,0)**2; 
            if q.sum()>0: pts.append((tc[c],fr[g]+step*(q@np.arange(-2,3))/q.sum(),q.max()))
    t,fv,w=np.array(pts).T; co=np.polyfit(t,fv,1,w=np.sqrt(w)); tm=(nchunk*chunk)/2
    return v,lambda tt:np.polyval(co,tt-tm),co,ph
def derot(x,ff): t=np.arange(len(x))/RW; return x*np.exp(-2j*np.pi*np.cumsum(ff(t))/RW)
def fine(x,ff,chunk=4,free=False):
    """secondo giro: coerenza 1 s (periodo intero del pilota), frequenza a 0.1 Hz per blocco, fit polinomiale"""
    y=resample_poly(derot(x,ff),3,16); os=2; y=y                                          # 4500 Hz
    F=np.fft.fftfreq(len(y),1/4500); y=np.fft.ifft(np.fft.fft(y)*Mo.rrc(F)); P=PER*L*2; ref=np.zeros(P,complex); ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel(); R=np.conj(np.fft.fft(ref))
    fr=np.arange(-8,8.01,.25); nb=len(y)//P; t=np.arange(P)/4500; E=np.zeros((nb,len(fr),P),np.float32)
    for k in range(nb):
        s=y[k*P:(k+1)*P]; s=s/(np.sqrt(np.mean(np.abs(s)**2))+1e-9)
        for i,f in enumerate(fr): E[k,i]=np.abs(np.fft.ifft(np.fft.fft(s*np.exp(-2j*np.pi*f*t))*R))**2
    tot=E.sum(0); best=None
    G_=E.copy(); tc=(np.arange(nb)+.5)*P/4500
    # fase comune (lascia +-3 campioni per il clock) cercando lungo rette residue
    for sl in np.arange(-.24,.241,.03):
        A=np.zeros(P,np.float32); 
        for c0 in np.arange(-5,5.01,.5):
            i=np.clip(np.round((c0+sl*(tc-tc.mean())+8)/.25).astype(int),0,len(fr)-1); A=E[np.arange(nb),i].sum(0); p=int(A.argmax())
            if best is None or A[p]>best[0]: best=(A[p],p,c0,sl)
    _,p,c0,sl=best; q=E.max(2)*np.where(True,1,1) if free else E[:,:,[(p+a)%P for a in range(-6,7)]].max(2)
    if free: q=np.maximum(q-np.median(q),0)+np.median(E); c0=float(fr[q.sum(0).argmax()]); sl=0.
    fine.p=p; q=np.clip(q/np.median(E,axis=2)*np.log(2),0,60)*.7
    # Viterbi sulla frequenza: segue derive curve (fino a +-0.75 Hz per secondo residui)
    nf=len(fr); A=q[0]-.4*np.abs(fr-c0+sl*tc.mean()); bp=np.zeros((nb,nf),int); st=np.arange(-3,4); pen=np.array([8,4,1.5,0,1.5,4,8.])
    for k in range(1,nb):
        Z=np.full((7,nf),-1e9)
        for a,(d,pe) in enumerate(zip(st,pen)):
            src=np.arange(nf)+d; ok=(src>=0)&(src<nf); Z[a,ok]=A[src[ok]]-pe
        m=Z.argmax(0); bp[k]=np.arange(nf)+st[m]; A=Z.max(0)+q[k]
    path=np.zeros(nb,int); path[-1]=A.argmax()
    for k in range(nb-1,0,-1): path[k-1]=bp[k,path[k]]
    W=np.array([q[k,path[k]] for k in range(nb)]); co=np.polyfit(tc,fr[path],4 if nb>30 and np.median(W)>9 else 1,w=np.sqrt(W+.05)); hi=tc[-1]; lo=tc[0]
    return lambda tt: ff(tt)+np.polyval(co,np.clip(tt,lo,hi))
def phase_track(x,ff,win=2.,iters=2):
    """anello di fase ad alta precisione: fase del pilota simbolo per simbolo, differenziale, lisciata"""
    from scipy.ndimage import gaussian_filter1d as g1
    for it in range(iters):
        y=resample_poly(derot(x,ff),3,16); y=np.fft.ifft(np.fft.fft(y)*Mo.rrc(np.fft.fftfreq(len(y),1/4500))); P=PER*L*2; S_=L*2; n=len(y)
        ref=np.zeros(P,complex); ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel(); nf=n+P; Yf=np.fft.fft(y,nf); C=np.abs(np.fft.ifft(Yf*np.conj(np.fft.fft(ref,nf)))[:n])**2; C=np.minimum(C,12*C.mean()); nb=n//P
        # fase del periodo con deriva di clock libera (+-100 ppm)
        best=(-1,)
        for pp in np.arange(-100,101,10):
            A=sum(np.roll(C[k*P:(k+1)*P],-int(round(k*P*pp*1e-6))) for k in range(nb)); j=int(A.argmax())
            if A[j]>best[0]: best=(A[j],pp,j)
        _,pp,j=best; c=np.zeros((nb,PER),complex)
        for u in range(PER):
            r=np.zeros(S_,complex); r[::2]=np.concatenate([PT[u,-CP:],PT[u]]); cu=np.fft.ifft(Yf*np.conj(np.fft.fft(r,nf)))[:n]
            for k in range(nb):
                q=int(round((k*P)*(1+pp*1e-6)))+j+u*S_; c[k,u]=cu[q] if q<n else 0
        d=np.zeros(nb*PER,complex); cc=c.ravel(); d[:-1]=cc[1:]*np.conj(cc[:-1]); d[PER-1::PER]=0       # al cambio di periodo il segno e' ignoto
        d=d/(np.abs(d)+np.mean(np.abs(d))+1e-30); s=g1(d,win*FB/L/1.0/1.,mode='nearest'); df=np.angle(s)/(2*np.pi)/(L/FB); tt=(j/4500.)+(np.arange(nb*PER)+1)*L/FB
        df=np.clip(df,-2,2); ff=(lambda f0,t_,d_: (lambda t: f0(t)+np.interp(t,t_,d_)))(ff,tt,df)
        fine.res=float(np.sqrt(np.mean(df**2)))
    return ff
def notch(x,nb=4096,thr=6.):
    """toglie portanti strette: potenza media per bin contro la mediana locale"""
    from scipy.ndimage import median_filter
    h=nb//2; w=np.sin(np.pi*(np.arange(nb)+.5)/nb); n=(len(x)-nb)//h+1; pw=np.zeros(nb)
    for k in range(0,n): pw+=np.abs(np.fft.fft(x[k*h:k*h+nb]*w))**2
    med=median_filter(pw,121,mode='wrap'); bad=pw>thr*med;  g=np.where(bad,np.sqrt(med/pw)*.3,1.); from scipy.ndimage import minimum_filter1d
    if not bad.any(): return x,0
    g=minimum_filter1d(g,5,mode='wrap'); y=np.zeros(len(x),complex); 
    for k in range(n): y[k*h:k*h+nb]+=np.fft.ifft(np.fft.fft(x[k*h:k*h+nb]*w)*g)*w
    return y.astype(np.complex64),int(bad.sum())
def to_audio(x,ff):
    y=derot(x,ff); y=resample_poly(y,1,2); t=np.arange(len(y))/12000; h=firwin(129,[-0.01+.01+1,1250+80],pass_zero=False,fs=12000) if False else firwin(161,1330,fs=12000); y=np.convolve(y,h,'same'); a=Mo.blank(np.real(y*np.exp(2j*np.pi*1500*t)))[0]; return a/(np.sqrt(np.mean(a**2))+1e-12)
def jumps(a,thr=12):
    """gradini di tempo persistenti: picco del pilota per finestre di 2 periodi; ritorna (numero gradini, rapporto picco/rumore mediano)"""
    z=Mo.mf(Mo.to_bb(a),0.)[::2]; P=PER*L*2; ref=np.zeros(P,complex); ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel()
    nf=sfft.next_fast_len(len(z)+P); C=np.abs(sfft.ifft(sfft.fft(z,nf)*np.conj(sfft.fft(ref,nf))))[:len(z)]**2
    nb=len(C)//P-1; lag=[]; q=[]
    for k in range(nb):
        g=C[k*P:(k+1)*P]+C[(k+1)*P:(k+2)*P]; j=int(g.argmax()); lag.append(j); q.append(g[j]/np.median(g))
    lag=np.array(lag); q=np.array(q); d=(np.diff(lag)+P//2)%P-P//2; med=np.median(d); ok=(q[1:]>8)&(q[:-1]>8)
    dev=np.abs(d-med); st=0
    for k in range(len(d)):
        if ok[k] and dev[k]>thr and (k+1>=len(d) or dev[k+1]<=thr): st+=1
    return st,float(np.median(q))
def decode(z,fs,offset,verbose=True,fmax=5000,gaps=True,direct=False):
    import eqlong as Q
    x=front(z,fs,offset); del z; x,nn=notch(x)
    if direct:     # oscillatore gia' calibrato (+-60 Hz, stabile): segnali debolissimi
        a=to_audio(x,lambda t:0*t); o,n,al,rx,log=Q.receive([a]); return o,n,al,log,None,dict(q=0.,f=float(rx[0].sync[0]),drift=0.,via='diretto',notch=nn),a
    v,ff,co,ph=search(x,fmax); T=len(x)/RW; best=None
    def use(f,tag,g):
        nonlocal best
        a=to_audio(x,f)
        if g:
            o,n,al,r,gi=G.receive(a); log=['buchi']
        else: o,n,al,rx,log=Q.receive([a]); gi=None
        if best is None or n+al>best[1]+best[2]: best=(o,n,al,log,gi,tag,f,a,(Mo.RX_MSG,Mo.RX_TLM_DATA,Mo.RX_TLM,Mo.RX_TLM_OK))
        return al
    ok=False
    if gaps and v>9:          # controllo rapido: il pilota mostra salti di tempo? allora prima la modalita' buchi
        try:
            a0=to_audio(x,ff); nst,qq=jumps(a0); fff=None
            if nst<3 and qq<15:          # traccia confusa: forse proprio per le perdite -> ricerca a fase libera e nuovo controllo
                vf,fff,_,_=search(x,fmax,free=True); nst,qq=jumps(to_audio(x,fff))
            decode.salti=nst
            if nst>=3:
                if fff is None: vf,fff,_,_=search(x,fmax,free=True)
                ok=use(fine(x,fff,free=True),'buchi subito',True)
        except Exception as e: decode.salti=repr(e)[:60]
    if ok:
        o,n,al,log,gi,tag,f,a=best; return o,n,al,log,gi,dict(q=float(v),f=float(f(np.array([T/2]))[0]),drift=0.,via=tag,notch=nn),a
    f1=fine(x,ff) if v>5.8 else ff; f2=f1
    if v>9:
        f2=phase_track(x,f1); ok=use(f2,'fase',False)
    if not ok: ok=use(f1,'polinomio',False)
    if not ok and v>5.8 and best[1]+best[2]<.5*sum(Mo.SIZES):      # segnale debole: inseguitori piu' lenti
        ok=use(phase_track(x,f1,win=8.),'fase lenta',False)
        if not ok:
            fl=phase_track(x,ff,win=20.,iters=3); ok=use(fl,'fase molto lenta',False)
        if not ok:      # retta: la piu' robusta se l'oscillatore e' regolare
            tq=np.linspace(2,T-4,40); c1=np.polyfit(tq,fl(tq),1); ok=use(lambda tt:np.polyval(c1,tt),'retta',False)
    if not ok and v>6 and gaps:
        ok=use(fine(x,ff,free=True),'libero+buchi',True)
        if not ok:
            vf,fff,_,_=search(x,fmax,free=True); ok=use(fine(x,fff,free=True),'ricerca libera+buchi',True)
            if not ok: ok=use(fff,'retta libera+buchi',True)
    o,n,al,log,gi,tag,f,a,(Mo.RX_MSG,Mo.RX_TLM_DATA,Mo.RX_TLM,Mo.RX_TLM_OK)=best; d=dict(q=float(v),f=float(f(np.array([T/2]))[0]),drift=float((f(np.array([T*.9]))-f(np.array([T*.1])))[0]/(T*.8)),via=tag,notch=nn)
    if verbose: print(f"pilot {d['q']:.1f} sigma, offset {d['f']:+.1f} Hz, drift {d['drift']:+.3f} Hz/s, path {tag}, notched bins {nn}",file=sys.stderr if Ci.JSON else sys.stdout,flush=True)
    return o,n,al,log,gi,d,a
if __name__=='__main__':
    a=sys.argv[1:]; dr='--direct' in a; Mo.CODE='turbo' if '--turbo' in a else Mo.CODE; a=[q for q in a if q not in('--direct','--turbo')]; o={'--rate':240000.,'--offset':25000.,'--range':5000.}
    keyf=Ci._opt(a,'--key')
    if '--json' in a: Ci.JSON=True; a.remove('--json')
    if keyf: Mo.KEY=Ci._load_key(keyf)
    for k in o:
        if k in a: i=a.index(k); o[k]=float(a[i+1]); del a[i:i+2]
    if len(a)!=3 or a[0]!='decode': sys.exit(__doc__)
    try: z,fs=load(a[1],int(o['--rate']))
    except (OSError,ValueError) as e: sys.exit(f'cannot read recording: {e}')
    im,n,al,log,gi,d,_=decode(z,fs,o['--offset'],fmax=o['--range'],direct=dr)
    r_=Ci.report(keyf)
    if r_: Ci.emit(); sys.exit(1 if r_=='rejected' else 0)
    if im is None:
        if Ci.JSON: Ci.EV.update(type='none'); Ci.emit(); sys.exit(1)
        sys.exit('no layer passed its CRC: no picture written')
    from PIL import Image; Image.fromarray(im.round().astype(np.uint8)).save(a[2])
    Ci.say(f'{n}/{sum(Mo.SIZES)} bytes verified, analog residual: {"yes" if al else "no"} {log} {gi}',type='picture',bytes_verified=n,bytes_total=int(sum(Mo.SIZES)),complete=bool(al),output=a[2],offset_hz=round(d['f'],2)); Ci.emit()
