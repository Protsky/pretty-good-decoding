"""CIRRUS - modem audio. Tutto e' UNA somma di strati nel dominio dei chirp:
pilota + 6 strati digitali (RA rate 1/5 + ripetizione) + strato analogico."""
import numpy as np, zlib, source as S, turbo as Tb
from numba import njit
FS=12000; FB=2250; N=256; CP=24; NS=480; L=N+CP; FC=1500.; PER=8; M=2*N*NS; RO=.06
import os as _os0, functools as _ft0
TAP0=8
TAPSEL=_os0.environ.get('PGD_TAPSEL','1')=='1'
CHW=[float(v) for v in _os0.environ.get('PGD_CHW','.8,2,5,15,60,200').split(',')]   # larghezze candidate della media nel tempo (simboli)   # stima del canale: soglia adattiva sui ritardi (0 = versione 2)
@_ft0.lru_cache(64)
def _tapthr(w):
    """soglia (multipli della potenza di rumore) per la media di un ritardo su neff campioni indipendenti"""
    from scipy.stats import gamma
    ne=max(1.,NS/(2*np.sqrt(np.pi)*w)); return float(gamma.isf(1e-3/28,a=ne,scale=1/ne))
SIZES=[40,160,400,1400,3000,4500,5000]       # byte per strato
SHAPE=np.array([0,5.,10.,15.,20.,25.,29.])  # soglie relative (dB)
A_PIL=.12; A_AN=.02; GAP=[3.2,2.2,1.9,1.7,1.6,1.6,1.6]
def powers():
    R=np.array([(b+4)*8/M for b in SIZES]); need=(4**R-1)*10**(np.array(GAP)/10)
    lo,hi=-60.,30.
    for _ in range(60):
        sh=(lo+hi)/2; s=10**((SHAPE+sh)/10); acc=A_AN; a=np.zeros(len(SIZES))
        for l in range(len(SIZES)-1,-1,-1):
            a[l]=need[l]*(1+acc*s[l])/s[l]; acc+=a[l]
        if acc+A_PIL>1: lo=sh
        else: hi=sh
    return a*(1-A_PIL-A_AN)/a.sum(), SHAPE+sh
A_L,THR=powers()
n=np.arange(N); CH1=np.exp(2j*np.pi*(n*n/(2*N))); CH2=np.exp(2j*np.pi*.1307*n*n)
def daft(x):  return np.fft.ifft(x*CH2,axis=-1)*np.sqrt(N)*CH1      # simboli -> tempo
def idaft(y): return np.fft.fft(y/CH1,axis=-1)/np.sqrt(N)/CH2
_r=np.random.default_rng(20260117)
PF=np.exp(2j*np.pi*_r.random((PER,N))); PT=np.fft.ifft(PF,axis=1)*np.sqrt(N)
COV=_r.choice([-1.,1.],NS//PER)
PIL=(np.tile(PT,(NS//PER,1)).reshape(NS//PER,PER,N)*COV[:,None,None]).reshape(NS,N)
# ---- codice RA ----
def perms(l,k):
    r=np.random.default_rng(1000+l); return None, r.permutation(M), r.choice([-1.,1.],M)
def scr(l,k): return np.random.default_rng(500+l).integers(0,2,k)
def ra_enc(bits,pi): return Tb.encode(np.asarray(bits,np.int64))
@njit(cache=True)
def _mx(a,b): return max(a,b)+np.log1p(np.exp(-abs(a-b)))
def ra_dec(lch,pi,k,it,l=None,b=None):
    h,_=Tb.decode(lch,k,24,None if b is None else (lambda h:crc_ok(h,l,b))); return np.where(h==1,-1.,1.)
@njit(cache=True)
def ra_dec_old(lch,pi,k,it):
    n=5*k; ext=np.zeros(n); apr=np.zeros(n); f0=np.zeros(n+1);f1=np.zeros(n+1); tot=np.zeros(k)
    for r in range(it):
        f0[0]=0;f1[0]=-1e9
        for t in range(n):
            a=apr[t]/2; c=lch[t]/2
            x=_mx(f0[t]+a,f1[t]-a)+c; y=_mx(f0[t]-a,f1[t]+a)-c
            m=max(x,y); f0[t+1]=x-m; f1[t+1]=y-m
        b0=0.;b1=0.
        for t in range(n-1,-1,-1):
            a=apr[t]/2;c=lch[t]/2
            ext[t]=_mx(f0[t]+b0+c,f1[t]+b1-c)-_mx(f0[t]+b1-c,f1[t]+b0+c)
            x=_mx(b0+a+c,b1-a-c); y=_mx(b0-a+c,b1+a-c)
            # stato precedente 0: u=0->0, u=1->1 ; stato prec. 1: u=0->1, u=1->0
            p0=_mx(b0+a+c,b1-a-c); p1=_mx(b1+a-c,b0-a+c)
            m=max(p0,p1); b0=p0-m;b1=p1-m
        tot[:]=0
        for t in range(n): tot[pi[t]//5]+=ext[t]
        for t in range(n): apr[t]=min(max(tot[pi[t]//5]-ext[t],-30.),30.)
    return tot
def nc(k): return Tb.ncoded(k)
# ---- controllo di ogni strato (4 byte in coda): CRC32, oppure HMAC per i comandi autenticati ----
# Telemetria: lo strato 0 porta il CRC con un seme diverso -> il ricevitore sa che il flusso inizia con
# [n][n byte di telemetria]. Nessun bit di segnalazione in piu'; i fotogrammi senza telemetria restano identici alla v2.
TSEED=0x7E1E7E1E; TSEED_A=0x7E1E7E1F   # seme CRC dello strato 0: telemetria / telemetria autenticata
TLM=b''          # TX: telemetria da accodare all'immagine
TLM_AUTH=False   # TX: aggiungi alla telemetria un tag HMAC di 64 bit (serve KEY)
RX_TLM=False     # RX: lo strato 0 ricevuto porta telemetria (1) o telemetria autenticata (2)
RX_TLM_OK=None   # RX: esito della verifica del tag (None: nessun tag o nessuna chiave)
AUTHP=False      # profilo corrente = comando autenticato (HMAC-SHA256 a 64 bit al posto del CRC)
KEY=None         # chiave condivisa sonda/terra
RX_MSG=None; RX_TLM_DATA=None
DOMS={'cmd':b'PGD-CMD1','bcn':b'PGD-BCN1'}   # comando verso la sonda / beacon dalla sonda: un tag non vale per l'altro
TX_DOM='cmd'; RX_DOM=None; RX_DOMS=('cmd','bcn')
def mac(body,dom=None):
    """HMAC-SHA256 troncato a 64 bit, con separazione di dominio"""
    import hmac; return hmac.new(KEY,DOMS[dom or TX_DOM]+body,'sha256').digest()[:8]
def tlm_tag(t):
    import hmac; return hmac.new(KEY,b'PGD-TLM1'+t,'sha256').digest()[:8]
def tlm_prefix():
    if not TLM: return b''
    if TLM_AUTH:
        if KEY is None: raise ValueError('authenticated telemetry needs a key')
        return bytes([len(TLM)])+TLM+tlm_tag(TLM)
    return bytes([len(TLM)])+TLM
def chk(b,l,alt=False):
    global RX_DOM
    if AUTHP:      # comando/beacon: gli ultimi 4 byte del carico + i 4 di coda formano un tag di 64 bit
        if KEY is None or len(b)<5: return None
        import hmac
        for d in ((TX_DOM,) if alt=='tx' else RX_DOMS):
            m=mac(b[:-4],d)
            if hmac.compare_digest(m[:4],b[-4:]): RX_DOM=d; return m[4:]
        return None
    return zlib.crc32(b,(TSEED_A if alt==2 else TSEED) if alt else 0).to_bytes(4,'big')
def crc_chk(raw,b,l):
    global RX_TLM
    t=raw[b:b+4]
    if chk(raw[:b],l)==t:
        if l==0: RX_TLM=0
        return True
    if l==0 and not AUTHP:
        for f in(1,2):
            if chk(raw[:b],l,f)==t: RX_TLM=f; return True
    return False
def crc_ok(bits,l,b):
    raw=np.packbits((bits^scr(l,(b+4)*8)).astype(np.uint8)).tobytes(); return crc_chk(raw,b,l)
def pack(b,l=1): return np.frombuffer(b+chk(b,l,'tx' if AUTHP else (2 if TLM_AUTH else 1) if (TLM and l==0) else 0),np.uint8)
def _img(got):
    global RX_TLM_DATA; RX_TLM_DATA,img=split(got); return img
def split(got):
    """flusso ricevuto -> (telemetria o None, byte dell'immagine)"""
    global RX_TLM_OK
    RX_TLM_OK=None
    if not RX_TLM or not got: return None,got
    n=got[0]; e=1+n+(8 if RX_TLM==2 else 0)
    if len(got)<e: return None,b''
    t=got[1:1+n]
    if RX_TLM==2 and KEY is not None:
        import hmac; RX_TLM_OK=hmac.compare_digest(tlm_tag(t),got[1+n:e])
    return t,got[e:]
# ---- codice di canale per strato: polare con lista e CRC (default) o turbo (PGD_CODE=turbo) ----
import os as _os, functools as _ft
CODE=_os.environ.get('PGD_CODE','polar'); LIST=int(_os.environ.get('PGD_LIST','32')); SLIST=int(_os.environ.get('PGD_SLIST','512'))
def pol_N(k): return 32768 if k<=4096 else 262144
@_ft.lru_cache(16)
def pol_map(N,Mx):
    """bit codificato per ogni dimensione reale: ripetizione ciclica (N<=M) o foratura a bit invertiti (N>M)"""
    if N<=Mx: return np.arange(Mx)%N
    m=int(np.log2(N)); br=np.zeros(N,np.int64)
    for i in range(m): br|=((np.arange(N)>>i)&1)<<(m-1-i)
    keep=np.ones(N,bool); keep[br[:N-Mx]]=False; return np.nonzero(keep)[0]
@_ft.lru_cache(16)
def _rel(N,Mx,dq):
    import polar as Pl
    mp=pol_map(N,Mx); per=2*10**(dq/10); return np.argsort(-Pl.ga(np.bincount(mp,np.full(len(mp),per),N)),kind='stable')
def pol_info(k):
    """insieme informativo: costruzione GA al punto di lavoro nominale (SINR per dim. reale, passo 1 dB)"""
    N=pol_N(k); R=k/(M/2); s=(2**R-1)*10**(.1)      # SINR per simbolo complesso alla soglia (+1 dB)
    dq=int(round(10*np.log10(s))); return N,np.sort(_rel(N,M,dq)[:k])
def fec_enc(bits):
    if CODE=='turbo': return np.resize(1-2.*Tb.encode(np.asarray(bits,np.int64)),M)
    import polar as Pl
    k=len(bits); N,A=pol_info(k); u=np.zeros(N,np.int64); u[A]=bits; return 1-2.*Pl.encode_u(u)[pol_map(N,M)]
def fec_dec(c,l,b):
    """c: LLR per dimensione reale (ordine del codice, segni tolti). -> (bit, CRC ok)"""
    k=(b+4)*8
    if CODE=='turbo':
        n=nc(k); h,ok=Tb.decode(np.bincount(np.arange(M)%n,c,n),k,24,lambda h:crc_ok(h,l,b)); return h,ok
    import polar as Pl
    N,A=pol_info(k); ch=np.bincount(pol_map(N,M),c,N); fr=np.ones(N,np.int8); fr[A]=0
    Lk=LIST if k>256 else max(LIST,SLIST)          # blocchi corti: lista lunga (+0.4 dB a 160 bit, 0.25 s)
    out,pm,ok=Pl.scl(np.ascontiguousarray(ch,dtype=np.float64),fr,Lk,Pl.NOTAPS)
    for i in range(LIST):
        if not ok[i]: break
        h=out[i].astype(np.int64)
        if crc_ok(h,l,b): return h,True
    return out[0].astype(np.int64),False
def layer_syms(bits,l):
    k=len(bits); pi,pm,sg=perms(l,k); c=fec_enc(bits^scr(l,k))
    d=np.empty(M); d[pm]=c; d*=sg
    return (d[::2]+1j*d[1::2]).reshape(NS,N)/np.sqrt(2)
# ---- strato analogico: allocazione dal solo stato digitale ----
def an_alloc(v):
    snr=10.; s=np.sqrt(v); o=np.argsort(-s,kind='stable'); ss=s[o]
    # water-filling: E_i=max(0, mu*s_i-1)/... scelta K
    tot=M*snr; cs=np.cumsum(ss); K=np.arange(1,len(ss)+1); mu=(tot+K)/cs; ok=mu*ss>1
    k=int(np.nonzero(ok)[0].max())+1; E=mu[k-1]*ss[:k]-1; idx=o[:k]; E=E/E.sum()*M
    rep=np.full(k,M//k); rep[:M-k*(M//k)]+=1
    owner=np.repeat(np.arange(k),rep); g=np.sqrt(E/rep/np.maximum(v[idx],1e-12))
    return idx,owner,g[owner]
def an_syms(res,v):
    idx,ow,g=an_alloc(v); pm=np.random.default_rng(77).permutation(M); d=np.empty(M)
    d[pm]=np.clip(res[idx][ow]*g,-4,4); return (d[::2]+1j*d[1::2]).reshape(NS,N)/np.sqrt(2)
# ---- filtro RRC in frequenza ----
def rrc(f):
    b=FB/2; f=np.abs(f); lo=b*(1-RO);hi=b*(1+RO)
    return np.where(f<=lo,1.,np.where(f>=hi,0.,np.sqrt(.5*(1+np.cos(np.pi*(np.clip(f,lo,hi)-lo)/(hi-lo))))))
def transmit(im,papr_db=None,comp=None,layers=6,only=None,coef=None):
    pre=tlm_prefix()
    if len(pre)>=sum(SIZES): raise ValueError(f'telemetry too long for this profile (max {sum(SIZES)-2} bytes)')
    c=S.analyze(im) if coef is None else coef; img,_=S.encode(c,sum(SIZES)-len(pre)); buf=np.concatenate([np.frombuffer(pre,np.uint8),img]); X=np.zeros((NS,N),complex); p=0
    for l,b in enumerate(SIZES):
        raw=bytes(buf[p:p+b].astype(np.uint8)); p+=b
        X+=np.sqrt(A_L[l])*layer_syms(np.unpackbits(pack(raw,l)),l)
    if A_AN>0:
        import alf; st_=S.decode(img); r,v=S.recon(st_); r=alf.coef(r,st_); X+=np.sqrt(A_AN)*an_syms(c-r,v)
    return wave(X,papr_db)
def wave(X,papr_db=None):
    """simboli dati (NS,N) -> audio reale a FS, pilota incluso"""
    x=daft(X)+np.sqrt(A_PIL)*PIL
    bb=np.concatenate([x[:,-CP:],x],1).ravel()
    bb=np.concatenate([np.zeros(64),bb,np.zeros(64)]); n0=len(bb); n0+=(3-n0%3)%3; bb=np.resize(np.concatenate([bb,np.zeros(3)]),n0)
    U=16*n0//3; X=np.fft.fft(bb); f=np.fft.fftfreq(U,1/FS)
    k=np.round(f*n0/FB).astype(int)
    F=np.where(np.abs(f)<=FB/2*(1+RO),X[k%n0],0)*rrc(f); z=np.fft.ifft(F)*U/n0
    if papr_db:
        for _ in range(3):
            pw=np.sqrt(np.mean(abs(z)**2)); cl=pw*10**(papr_db/20); z=z*np.minimum(1,cl/np.maximum(abs(z),1e-9))
            F=np.fft.fft(z); F[np.abs(f)>FB/2*(1+RO)]=0; z=np.fft.ifft(F)
    return np.real(z*np.exp(2j*np.pi*FC*np.arange(U)/FS))*np.sqrt(2)   # potenza ~1
# ---- ricevitore ----
BLANK=_os0.environ.get('PGD_BLANK','1')=='1'
def blank(w,k=4.5,guard=24):
    """azzera gli impulsi (scariche, click): inviluppo nella banda del segnale sopra k volte il valore efficace robusto
    (rumore gaussiano: falso allarme ~2e-9 per campione), con un margine di guard campioni"""
    if not BLANK or len(w)<FS: return w,0
    n=len(w); X=np.fft.rfft(w); fq=np.fft.rfftfreq(n,1/FS); X[np.abs(fq-FC)>FB/2+200]=0
    Z=np.zeros(n,complex); Z[:len(X)]=2*X; z=np.fft.ifft(Z); e=np.abs(z)
    rms=np.median(e)/np.sqrt(np.log(2)); bad=e>k*rms
    if not bad.any(): return w,0
    from scipy.ndimage import binary_dilation
    bad=binary_dilation(bad,np.ones(2*guard+1,bool)); y=w.copy(); y[bad]=0.; return y,int(bad.sum())
DENOTCH=_os0.environ.get('PGD_NOTCH','1')=='1'
PPMAX=int(_os0.environ.get('PGD_PPM','240'))     # ricerca del clock in acquisizione (ppm)
def denotch(w,nb=4096,thr=6.,thr1=40.):
    """toglie toni e portanti strette (fischi, ronzii, portanti in banda): righe sopra la mediana locale dello spettro,
    medio su tutta la registrazione (toni fissi) e per finestra (toni che si spostano). Il segnale utile e' piatto."""
    if not DENOTCH or len(w)<2*nb: return w,0
    from scipy.ndimage import median_filter, minimum_filter
    h=nb//2; win=np.sin(np.pi*(np.arange(nb)+.5)/nb); n=(len(w)-nb)//h+1
    F=np.fft.rfft(np.stack([w[k*h:k*h+nb]*win for k in range(n)]),axis=1); P=np.abs(F)**2
    pw=P.mean(0); med=median_filter(pw,121,mode='nearest')+1e-30; g=np.where(pw>thr*med,np.sqrt(med/pw)*.3,1.)[None]
    m1=median_filter(P,(1,121),mode='nearest')+1e-30; g=np.minimum(g,np.where(P>thr1*m1,np.sqrt(m1/P)*.3,1.))
    fq=np.fft.rfftfreq(nb,1/FS); g=np.where((np.abs(fq-FC)<FB/2+200)[None],g,1.)   # solo nella banda del segnale
    bad=g<1
    if not bad.any(): return w,0
    g=minimum_filter(g,(3,5),mode='nearest'); y=np.zeros(len(w)); Y=np.fft.irfft(F*g,nb,axis=1)*win
    for k in range(n): y[k*h:k*h+nb]+=Y[k]
    y[n*h+h:]=w[n*h+h:]; y[:h]=w[:h]                  # bordi senza sovrapposizione completa: invariati
    return y,int(bad.any(0).sum())

def to_bb(w,os=4):
    n0=len(w)-len(w)%16; w=w[:n0]; z=w*np.exp(-2j*np.pi*FC*np.arange(n0)/FS)*np.sqrt(2)
    Z=np.fft.fft(z); f=np.fft.fftfreq(n0,1/FS); nb=n0*3*os//16
    K=np.round(np.fft.fftfreq(nb,1/nb)).astype(int)
    wid=np.where(np.abs(f)<FB/2+90,1.,0.)        # margine per offset di frequenza
    ok=(np.abs(K)<n0//2); Y=np.where(ok,(Z*wid)[K%n0],0)
    return np.fft.ifft(Y)*nb/n0
def mf(z,df,os=4):
    n0=len(z); t=np.arange(n0)/(FB*os); z=z*np.exp(-2j*np.pi*df*t); return np.fft.ifft(np.fft.fft(z)*rrc(np.fft.fftfreq(n0,1/(FB*os))))
FOLDAVG=False
FOLD=None   # prefisso ciclico riusato: campioni [FOLD,CP) sommati alla coda del simbolo (energia recuperata)
def win(r):
    """blocchi (NS,L) -> simboli in frequenza; con FOLD somma la parte pulita del prefisso alla coda (fino a +0.39 dB)"""
    w=r[:,CP:].copy()
    if FOLD is not None:
        if FOLDAVG: w[:,N-CP+FOLD:]=(w[:,N-CP+FOLD:]+r[:,FOLD:CP])/2   # media: meno rumore, nessuna diafonia (SNR alto)
        else: w[:,N-CP+FOLD:]+=r[:,FOLD:CP]                           # somma: tutta l'energia (SNR basso)
    return np.fft.fft(w,axis=1)/np.sqrt(N)
def sample(z,t0,ppm,os=4):
    from scipy.ndimage import map_coordinates
    p=(t0+np.arange(NS*L)*(1+ppm*1e-6))*os
    return (map_coordinates(z.real,[p],order=3,mode='constant')+1j*map_coordinates(z.imag,[p],order=3,mode='constant')).reshape(NS,L)
def acquire(z4,fmax=60,verbose=False):
    z=z4[::2]; os=2; n0=len(z); ref=np.zeros(PER*L*os,complex)
    ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel()
    nf=n0+len(ref); R=np.conj(np.fft.fft(ref,nf)); P=PER*L*os; nper=n0//P; t=np.arange(n0)/(FB*os)
    ppms=np.arange(-PPMAX,PPMAX+1,16); best=(-1,); Zf=np.fft.fft(z,nf); rr=rrc(np.fft.fftfreq(nf,1/(FB*os)))
    df=FB*os/nf; step=max(1,int(round(.45/df))); ks=np.arange(-int(fmax/df),int(fmax/df)+1,step)
    base=(np.arange(nper)[:,None]*P+np.arange(P))
    import scipy.fft as _sf
    IDX={pp:(np.arange(P)[None,:]+np.round(np.arange(nper)*P*pp*1e-6).astype(int)[:,None])%P for pp in ppms}; RR=(rr*R).astype(np.complex64); Zf=Zf.astype(np.complex64); jj=np.arange(nper)[:,None]
    for k in ks:
        C=np.abs(_sf.ifft(np.roll(Zf,-k)*RR,workers=-1)[:n0])**2; m=C.mean(); C=np.minimum(C,m*12); C2=C[:nper*P].reshape(nper,P)
        for pp in ppms:
            G=C2[jj,IDX[pp]].sum(0)
            G=G+np.roll(G,1); q=G.max()/m
            if q>best[0]: best=(q,k*df,pp,int(G.argmax()))
    q,f0,pp,lag=best
    zz=mf(z4,f0); zz=zz[::2]; C=np.fft.ifft(np.fft.fft(zz,nf)*R)[:n0]
    pos=lag+np.round(np.arange(nper)*P*(1+pp*1e-6)).astype(int); pos=pos[pos<n0]
    c=sum(C[np.clip(pos+d,0,n0-1)] *0+np.abs(C[np.clip(pos+d,0,n0-1)])*0 for d in (0,)) + C[pos]
    nb=len(COV); cc=np.concatenate([np.zeros(nb),c,np.zeros(nb)]); bs=(-1,0)
    for s in range(len(c)+nb):
        g=cc[s:s+nb]*COV; e=(np.abs(np.fft.fft(g,512))**2); e=(e+np.roll(e,1)+np.roll(e,-1)).max()
        if e>bs[0]: bs=(e,s-nb)
    t0=(lag+bs[1]*P*(1+pp*1e-6))/os
    return f0,pp,t0,q
def refine(z4,f0,pp,t0):
    cp=np.conj(np.fft.fft(PIL,axis=1))
    def C(df,p,t):
        y=np.fft.fft(sample(mf(z4,df),t,p)[:,CP:],axis=1)
        return np.fft.ifft(y*cp,axis=1)
    def met(c):
        c=np.concatenate([c[:,-10:],c[:,:14]],1); best=0
        F=np.abs(np.fft.fft(c.reshape(8,60,24),256,axis=1))**2
        F=F.sum((0,2)); k=int(F.argmax()); return F[k],(k if k<128 else k-256)/256/(L/FB)
    zm=mf(z4,f0)
    def sc(p,t):
        y=np.fft.fft(sample(zm,t,p)[:,CP:],axis=1); return met(np.fft.ifft(y*cp,axis=1))
    best=max(((sc(pp+d,t0-d*1e-6*NS*L/2)+(pp+d,t0-d*1e-6*NS*L/2)) for d in range(-24,25,3)),key=lambda a:a[0])
    _,d,p,t=best; f=f0+d; zm=mf(z4,f)
    # centra la finestra dei tap: deriva temporale -> ppm
    for _ in range(2):
        y=np.fft.fft(sample(zm,t,p)[:,CP:],axis=1); c=np.fft.ifft(y*cp,axis=1)
        # energia coerente su 20 simboli, baricentro per meta'
        E=np.abs(c.reshape(24,20,N).sum(1))**2; E=E.reshape(2,12,N).sum(1); E=np.roll(E,10,axis=1)[:,:24]
        from scipy.ndimage import gaussian_filter1d as g1
        def pk(e):
            e=g1(e,.6); k=int(np.clip(e.argmax(),1,22)); a,b,cc=e[k-1:k+2]; return k+.5*(a-cc)/(a-2*b+cc+1e-12)
        d1,d2=pk(E[0]),pk(E[1]); 
        if abs(d2-d1)<3: dp=(d2-d1)/(NS*L/2)*1e6; p+=dp; t+= (d1+d2)/2-10-dp*1e-6*NS*L/2
        else: t+=pk(E.sum(0))-10
        m,d=met(np.fft.ifft(np.fft.fft(sample(zm,t,p)[:,CP:],axis=1)*cp,axis=1)); f+=d; zm=mf(z4,f)
    t-=TAP0-2 # percorso principale a tap 6
    return f,p,t,sample(zm,t,p)
class Rx:
    def __init__(s,w,sync=None):
        z=to_bb(w)
        if sync is None:
            f,p,t,q=acquire(z); s.q=q; f,p,t,r=refine(z,f,p,t)
        else: f,p,t=sync; r=sample(mf(z,f),t,p); s.q=0
        s.sync=(f,p,t); s.Y=win(r)
        s.K=np.sqrt(A_PIL)*np.fft.fft(PIL,axis=1)/np.sqrt(N); s.known=A_PIL
        s.width=None
    def add(s,X,a,an=False):
        s.K=s.K+np.sqrt(a)*np.fft.fft(daft(X),axis=1)/np.sqrt(N); s.known+=a
    def track(s):
        """deriva residua di frequenza e clock dalla fase di H(t,f), guidata dagli strati noti"""
        fk=np.fft.fftfreq(N)*N
        for lag in (8,40,120):
            b=8; h=(s.Y*np.conj(s.K)).reshape(NS//b,b,N).sum(1); lg=lag//b
            g=np.fft.ifft(h,axis=1); g[:,26:N-4]=0; h=np.fft.fft(g,axis=1)
            d=(h[lg:]*np.conj(h[:-lg])).sum(0); a0=np.angle(d.sum()); w=np.abs(d); d=d*np.exp(-1j*a0)
            pf=np.linspace(-.02,.02,801)*min(1,40/lag); e=[abs((d*np.exp(-1j*q*fk)).sum()) for q in pf]; q=pf[int(np.argmax(e))]
            a=a0+np.angle((d*np.exp(-1j*q*fk)).sum())
            coh=max(e)/(np.sqrt((abs(h[lg:])**2).sum(0)*(abs(h[:-lg])**2).sum(0)).sum()+1e-12)
            if coh<.1: break                      # canale che cambia troppo: niente correzione
            t=np.arange(NS)-NS/2; s.Y=s.Y*np.exp(-1j*(a+q*fk)[None]*t[:,None]/lag)
    def chan(s):
        import scipy.fft as _sf
        def convolve1d(a,kr,axis=0,mode='constant'):
            h=len(kr)//2; n=_sf.next_fast_len(a.shape[0]+len(kr)); K=_sf.fft(kr,n)
            return _sf.ifft(_sf.fft(a,n,axis=0,workers=-1)*K.reshape((-1,)+(1,)*(a.ndim-1)),axis=0,workers=-1)[h:h+a.shape[0]].astype(a.dtype if np.iscomplexobj(a) else complex).real if not np.iscomplexobj(a) else _sf.ifft(_sf.fft(a,n,axis=0,workers=-1)*K.reshape((-1,)+(1,)*(a.ndim-1)),axis=0,workers=-1)[h:h+a.shape[0]]
        num=np.conj(s.K)*s.Y; den=np.abs(s.K)**2+getattr(s,'extra',0.)
        tot=np.mean(np.abs(s.Y)**2); best=None
        fw_=getattr(s,'fw',None)
        for w in ([fw_] if (fw_ and s.known<.3) else CHW):
            h=min(int(3*w)+1,NS-1); x=np.arange(-h,h+1); ker=np.exp(-.5*(x/w)**2); loo=ker.copy(); loo[h]=0
            def est(kr):
                nu=np.fft.ifft(convolve1d(num,kr,axis=0,mode='constant'),axis=1)
                d=convolve1d(den.mean(1,keepdims=True),kr,axis=0,mode='constant')
                nv=(np.abs(nu/d)[:,40:N-10]**2).mean()
                g=nu/d; g[:,26:N-2]=0       # finestra dei ritardi
                pw=(np.abs(g)**2).mean(0)
                if TAPSEL:      # ritardi tenuti solo se sopra il rumore con falso allarme ~1e-3 per trama (media su neff campioni)
                    keep=pw>_tapthr(w)*nv; keep[int(np.argmax(pw))]=True
                    pw=np.where(keep,np.maximum(pw-nv,.05*nv),0.)
                else: pw=np.maximum(pw-nv,0)
                g=g*(pw/(pw+nv+1e-15)); return np.fft.fft(g,axis=1),(nv*pw/(pw+nv+1e-15)).sum()
            H,_=est(loo); r=np.mean(np.abs(s.Y-H*s.K)**2)
            if best is None or r<best[0]: H,e=est(ker); best=(r,w,H,e)
        _,s.width,s.H,s.err=best
        P=np.mean(np.abs(s.H)**2); s.Pu=max(1-s.known,1e-3)
        s.R=s.Y-s.H*s.K; res=np.mean(np.abs(s.R)**2)
        s.n0=max(res-P*s.Pu,1e-4*P); s.snr=P/s.n0
    def soft(s):
        nz=s.n0+s.known*s.err; h2=np.abs(s.H)**2
        G=s.Pu*np.conj(s.H)/(s.Pu*h2+nz); mu=np.maximum(np.mean(G*s.H,axis=1,keepdims=True).real,1e-9)
        x=idaft(np.fft.ifft(G*s.R,axis=1)*np.sqrt(N)); var=s.Pu*mu*(1-mu)
        return x/mu, np.maximum(var/mu**2,1e-9)     # osservazione, varianza complessa oltre al segnale Pu
def receive(ws,sync=None,verbose=False):
    """ws: lista di ricezioni della stessa immagine (anche da stazioni diverse)"""
    rx=[w if isinstance(w,Rx) else Rx(w,sync) for w in ws]; got=b''; info=[]; alive=True
    for l,b in enumerate(SIZES):
        k=(b+4)*8; pi,pm,sg=perms(l,k); D=np.zeros(M)
        for r in rx:
            r.track(); r.chan(); x,v=r.soft(); oth=max(r.Pu-A_L[l],0)
            q=np.empty((M,)); q[::2]=x.real.ravel(); q[1::2]=x.imag.ravel()
            D+=q*np.repeat((2*np.sqrt(A_L[l]/2)/((v+oth)/2)*np.ones((1,N))).ravel(),2)
        h,_=fec_dec((D*sg)[pm],l,b); bits=h^scr(l,k); raw=np.packbits(bits).tobytes()
        if not crc_chk(raw,b,l): alive=False; break
        got+=raw[:b]
        X=layer_syms(bits,l)
        for r in rx: r.add(X,A_L[l])
    st=S.decode(np.frombuffer(_img(got),np.uint8)); rec,v=S.recon(st); import alf; rec=alf.coef(rec,st)
    if alive:
        idx,ow,g=an_alloc(v); pm=np.random.default_rng(77).permutation(M); k=len(idx)
        for it in range(3):
            nu=np.zeros(k); de=np.zeros(k)
            for r in rx:
                if it==0: r.chan(); r.K0=r.K; r.kn0=r.known
                x,vv=r.soft(); q=np.empty(M); q[::2]=x.real.ravel(); q[1::2]=x.imag.ravel()
                vd=np.repeat((vv*np.ones((1,N))).ravel(),2)/2; amp=np.sqrt(A_AN/2)*g
                nu+=np.bincount(ow,amp*q[pm]/vd[pm],k); de+=np.bincount(ow,amp**2/vd[pm],k)
            e=nu/(de+1/v[idx]); 
            if it<2:
                d=np.empty(M); d[pm]=e[ow]*g; X=(d[::2]+1j*d[1::2]).reshape(NS,N)/np.sqrt(2)
                for r in rx:  # raffina il canale usando anche lo strato analogico
                    r.K=r.K0+np.sqrt(A_AN)*np.fft.fft(daft(X),axis=1)/np.sqrt(N); n_=r.n0; r.chan()
                    r.K=r.K0; r.known=r.kn0; r.R=r.Y-r.H*r.K; r.Pu=A_AN
        rec=rec.copy(); rec[idx]+=e
    return S.synth(rec) if got else None, len(got), alive, rx
