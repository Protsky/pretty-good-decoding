"""CIRRUS - codec d'immagine progressivo (wavelet 9/7 + bitplane contestuale)
e modello di varianza del residuo derivato dal solo stato decodificato."""
import numpy as np, os
from numba import njit
SZ=256; LEV=5
# ---------- colore ----------
def rgb2ycc(im):
    im=im.astype(float); r,g,b=im[...,0],im[...,1],im[...,2]
    y=.299*r+.587*g+.114*b
    return y-128,(b-y)*.564,(r-y)*.713
def ycc2rgb(y,cb,cr):
    y=y+128; r=y+cr/.713; b=y+cb/.564; g=(y-.299*r-.114*b)/.587
    return np.clip(np.stack([r,g,b],-1),0,255)
def down(c): return (c[::2,::2]+c[1::2,::2]+c[::2,1::2]+c[1::2,1::2])/4
def up(c):
    from scipy.ndimage import zoom, map_coordinates
    n=c.shape[0]; t=(np.arange(2*n)-.5)/2; yy,xx=np.meshgrid(t,t,indexing='ij')
    return map_coordinates(c,[yy,xx],order=1,mode='nearest')
# ---------- wavelet 9/7 (lifting, normalizzazione ~ortonormale) ----------
A=(-1.586134342,-.05298011854,.8829110762,.4435068522); K=1.149604398
def _l(x,a,odd):
    if odd: # predice dispari da pari
        r=np.concatenate([x[2::2],x[-2:-1]]); x[1::2]+=a*(x[0::2]+r)
    else:
        l=np.concatenate([x[1:2],x[1:-1:2]]); x[0::2]+=a*(x[1::2]+l)
def fwd1(x):
    x=x.copy()
    for a,o in zip(A,(1,0,1,0)): _l(x,a,o)
    return np.concatenate([x[0::2]*K,x[1::2]/K])
def inv1(x):
    n=len(x)//2; y=np.empty_like(x); y[0::2]=x[:n]/K; y[1::2]=x[n:]*K
    for a,o in zip(A[::-1],(0,1,0,1)): _l(y,-a,o)
    return y
def dwt(im,lev):
    c=im.copy(); n=len(c)
    for _ in range(lev):
        s=c[:n,:n]; s=fwd1(s); s=fwd1(s.T).T; c[:n,:n]=s; n//=2
    return c
def idwt(c,lev):
    c=c.copy(); n=len(c)>>(lev-1)
    for _ in range(lev):
        s=c[:n,:n]; s=inv1(s.T).T; s=inv1(s); c[:n,:n]=s; n*=2
    return c
# ---------- ordinamento: grezzo -> fine, canali intercalati ----------
def layout():
    """indici: tre piani in un vettore; ordine di scansione, livello, padre, vicini"""
    sizes=[SZ]*3; levs=[LEV]*3; off=[0,SZ*SZ,2*SZ*SZ]
    tot=SZ*SZ*3; scan=[];lv=np.zeros(tot,np.int32);par=-np.ones(tot,np.int32)
    nb=-np.ones((tot,8),np.int32); ch=np.zeros(tot,np.int32)
    for L in range(LEV+1):
        for c in range(3):
            n=sizes[c]; b=SZ>>LEV
            if L==0: subs=[(0,0,b)]
            else:
                h=b<<(L-1)
                if h>=n: continue
                subs=[(0,h,h),(h,0,h),(h,h,h)]
            for k,(r0,c0,h) in enumerate(subs):
                rr,cc=np.meshgrid(np.arange(r0,r0+h),np.arange(c0,c0+h),indexing='ij')
                idx=off[c]+rr*n+cc; scan.append(idx.ravel()); lv[idx]=L; ch[idx]=min(c,1)*1
                if L>1: par[idx]=off[c]+(rr//2)*n+cc//2
                for j,(dy,dx) in enumerate([(0,-1),(0,1),(-1,0),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)]):
                    y,x=rr+dy,cc+dx; ok=(y>=r0)&(y<r0+h)&(x>=c0)&(x<c0+h)
                    nb[idx,j]=np.where(ok,off[c]+y*n+x,-1)
    return np.concatenate(scan).astype(np.int32),lv,ch,par,nb
def extra():
    sizes=[SZ]*3; levs=[LEV]*3; off=[0,SZ*SZ,2*SZ*SZ]; tot=SZ*SZ*3; cz=-np.ones((tot,2),np.int32); co=-np.ones(tot,np.int32); ori=np.zeros(tot,np.int32)
    for c in range(3):
        n=sizes[c]; b=SZ>>LEV; h=b
        rr,cc=np.meshgrid(np.arange(b),np.arange(b),indexing='ij')
        if c: co[off[c]+rr*n+cc]=(rr*SZ+cc) if c==1 else off[1]+rr*n+cc
        while h<n:
            P=[(0,h),(h,0),(h,h)]; rr,cc=np.meshgrid(np.arange(h),np.arange(h),indexing='ij')
            for k,(r0,c0) in enumerate(P):
                i=off[c]+(rr+r0)*n+cc+c0; ori[i]=k+1; o=[q for j,q in enumerate(P) if j!=k]
                for j,(r1,c1) in enumerate(o): cz[i,j]=off[c]+(rr+r1)*n+cc+c1
                if c==1: co[i]=(rr+r0)*SZ+cc+c0
                if c==2: co[i]=off[1]+(rr+r0)*n+cc+c0
            h*=2
    return cz,co,ori
CZ,CO,ORI=extra()
SCAN,LV,CH,PAR,NB=layout(); TOT=len(SCAN); CG=np.where(CH==1,1.0,1.0)
KC=np.array([1.,1.04,.91])
def analyze(im):
    p=rgb2ycc(im); return np.concatenate([dwt(p[k]*KC[k],LEV).ravel() for k in range(3)])
def synth(c):
    n=SZ*SZ; return ycc2rgb(*[idwt(c[k*n:(k+1)*n].reshape(SZ,SZ),LEV)/KC[k] for k in range(3)])
# ---------- coder aritmetico binario + bitplane ----------
NCTX=2*6*64+64+2*6*16+2*16*64
NT=[NCTX,2*2*6*16*6,2*4*6*16*4,2*2*6*14*8*3]; NTOT=sum(NT)+4*9; NIN=5; NWS=3*2*6; NW=NWS*NIN
def pinit0(): return np.concatenate([np.full(NTOT,12000.),np.full(NW,.35)])
@njit(cache=True)
def ctx_of(i,sig,par,nb,lv,ch):
    a=0
    for j in range(4):
        k=nb[i,j]
        if k>=0: a+=sig[k]
    d=0
    for j in range(4,8):
        k=nb[i,j]
        if k>=0: d+=sig[k]
    p=0
    if par[i]>=0: p=sig[par[i]]
    return (min(a,3)*4+min(d,3))*2+p, a+d+p
@njit(cache=True)
def ql(x,n):
    k=0; t=.25
    while k<n-1 and x>=t: k+=1; t*=1.6
    return k
@njit(cache=True)
def codec(enc,q,sgn,nplane,buf,nbuf,scan,lv,ch,par,nb,cz,co,ori,NT,prob,sig,wexp,mag,sout):
    n=len(scan); lo=np.int64(0); rng=np.int64(0xFFFFFFFF); pos=0; code=np.int64(0); unc=np.int64(0); cache=0; csz=1
    O1=NT[0];O2=O1+NT[1];O3=O2+NT[2];OS=O3+NT[3];OW=OS+36; NIN=5
    if not enc:
        for j in range(4):
            code=(code<<8)|(buf[pos] if pos<nbuf else 0); unc=(unc<<8)|(0 if pos<nbuf else 255); pos+=1
    first=True; vis=np.zeros(n,np.uint8); st=np.zeros(NIN); idx=np.zeros(4,np.int64)
    for bp in range(nplane-1,-1,-1):
        vis[:]=0; inv=1./(1<<bp)
        for ps in range(3):
            for t in range(n):
                i=scan[t]
                if vis[t]: continue
                cx,s=0,0
                if ps==1:
                    if sig[i]==0: continue
                    base=2*6*64+min(nplane-1-bp,7)*2+ch[i]
                else:
                    if sig[i]: continue
                    cx,s=ctx_of(i,sig,par,nb,lv,ch)
                    if ps==0 and s==0 and lv[i]>0: continue
                    base=(ch[i]*6+lv[i])*64+cx
                    if lv[i]==0: base=1024+(ch[i]*16+bp)*64+cx
                    elif s==0: base=832+(ch[i]*6+lv[i])*16+bp
                vis[t]=1; rf=1 if ps==1 else 0
                w1=0.;w2=0.
                for j in range(4):
                    k=nb[i,j]
                    if k>=0: w1+=mag[k]
                for j in range(4,8):
                    k=nb[i,j]
                    if k>=0: w2+=mag[k]
                pm=mag[par[i]] if par[i]>=0 else 0
                cm=0.
                for j in range(2):
                    if cz[i,j]>=0: cm+=mag[cz[i,j]]
                cl=mag[co[i]] if co[i]>=0 else 0
                z1=ql((w1+.6*w2)*inv,16); idx[0]=base
                idx[1]=O1+(((rf*2+ch[i])*6+lv[i])*16+z1)*6+ql(pm*inv,6)
                idx[2]=O2+(((rf*4+ori[i])*6+lv[i])*16+ql((.5*w1+.3*w2+cm+.7*pm)*inv,16))*4+ql(cl*inv,4)
                idx[3]=O3+((((rf*2+ch[i])*6+lv[i])*14+bp)*8+ql((w1+w2+pm+cm)*inv*.5,8))*3+(0 if cl==0 else 1 if cl*inv<2 else 2)
                ws=OW+((ps*2+ch[i])*6+lv[i])*NIN; d=0.
                for j in range(4):
                    p=prob[idx[j]]/65536.; st[j]=np.log(p/(1-p)); d+=st[j]*prob[ws+j]
                st[4]=.3; d+=st[4]*prob[ws+4]; d=min(max(d,-11.),11.); pm_=1./(1.+np.exp(-d)); pi=int(pm_*65536); pi=min(max(pi,2),65534)
                nsym=1; phase=0
                while phase<nsym:
                    if phase==0:
                        bit=0
                        if enc: bit=(q[i]>>bp)&1
                        p16=pi
                    else:
                        bit=sgn[i] if enc else 0; hs=0; vs=0
                        for j in range(2):
                            k=nb[i,j]
                            if k>=0 and sig[k]: hs+=1-2*sout[k]
                        for j in range(2,4):
                            k=nb[i,j]
                            if k>=0 and sig[k]: vs+=1-2*sout[k]
                        hs=1 if hs>0 else -1 if hs<0 else 0; vs=1 if vs>0 else -1 if vs<0 else 0; si=OS+ori[i]*9+(hs+1)*3+vs+1; p16=int(prob[si])
                    bound=(rng>>16)*p16
                    if enc:
                        if bit: rng=bound
                        else: lo+=bound; rng-=bound
                    else:
                        b0=code<bound
                        if b0!=((code+unc)<bound): return pos
                        bit=1 if b0 else 0
                        if bit: rng=bound
                        else: code-=bound; rng-=bound
                    while rng<(1<<24):
                        rng<<=8
                        if enc:
                            if lo<0xFF000000 or lo>=(1<<32):
                                carry=int(lo>>32)
                                if not first: buf[pos]=(cache+carry)&255; pos+=1
                                first=False
                                while csz>1: buf[pos]=(255+carry)&255; pos+=1; csz-=1
                                cache=int((lo>>24)&255); csz=1
                            else: csz+=1
                            lo=(lo&0x00FFFFFF)<<8
                            if pos>=nbuf or csz>4000: return pos
                        else:
                            code=(code<<8)|(buf[pos] if pos<nbuf else 0); unc=(unc<<8)|(0 if pos<nbuf else 255); pos+=1
                    if phase==0:
                        e=bit-pm_
                        for j in range(NIN): prob[ws+j]+=.006*e*st[j]
                        for j in range(4):
                            p=prob[idx[j]]; r=.03 if j==0 else .025
                            prob[idx[j]]=min(max(p+((65536. if bit else 0.)-p)*r,8.),65528.)
                        if ps==1: mag[i]|=bit<<bp
                        elif bit: nsym=2; mag[i]|=1<<bp
                    else:
                        sout[i]=bit; p=prob[si]; prob[si]=min(max(p+((65536. if bit else 0.)-p)*.03,2000.),63500.)
                    phase+=1
                wexp[i]=bp
                if ps!=1 and nsym==2: sig[i]=1
    return pos
Q0=.5  # passo base
def pinit():
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ctx.npz')
    return np.load(f)['p'].astype(float).copy() if os.path.exists(f) else pinit0()
NPL=14
def encode(c,nbytes,prob=None):
    prob=pinit() if prob is None else prob
    q=np.floor(np.abs(c)/Q0).astype(np.int64); q=np.minimum(q,(1<<NPL)-1); s=(c<0).astype(np.int64)
    buf=np.zeros(nbytes+8192,np.int64); st=newstate()
    codec(True,q,s,NPL,buf,nbytes+32,SCAN,LV,CH,PAR,NB,CZ,CO,ORI,np.array(NT),prob,*st)
    return (buf[:nbytes]&255).astype(np.uint8),prob
def newstate(): return [np.zeros(TOT,np.int64),np.full(TOT,NPL,np.int64),np.zeros(TOT,np.int64),np.zeros(TOT,np.int64)]
def decode(b):
    buf=np.zeros(len(b)+8,np.int64); buf[:len(b)]=b; st=newstate()
    if len(b): codec(False,st[0],st[0],NPL,buf,len(b),SCAN,LV,CH,PAR,NB,CZ,CO,ORI,np.array(NT),pinit(),*st)
    return st
def local_class(st):
    """classe di varianza calcolabile identica da TX e RX"""
    sig,w,mag,s=st
    m=np.append(mag.astype(float),0); nbv=np.abs(m[NB]).mean(1); pv=np.where(PAR>=0,m[PAR],0)
    e=np.log2(1+ (nbv*8+pv*2)/2.0**w)        # energia locale relativa al passo
    k=np.minimum((e*1.5).astype(int),11)
    return (sig*2+CH)*12*6+LV*12+k
NCL=4*72
@__import__('functools').lru_cache(1)
def _tab():
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ctx.npz'); z=np.load(f); return dict(z)
def recon(st,tabv=None):
    sig,w,mag,s=st
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ctx.npz')
    tab=np.load(f)['v'] if os.path.exists(f) else np.full(NCL,.1)
    step=Q0*2.0**w; v=tab[local_class(st)]*step**2
    k_=local_class(st); ce=np.load(f)['ce'] if (os.path.exists(f) and 'ce' in np.load(f)) else np.full(NCL,.45)
    r=np.where(sig==1,mag*Q0+ce[k_]*step,0.)*np.where(s==1,-1,1)
    return r,v
def psnr(a,b): return 10*np.log10(255**2/np.mean((np.asarray(a,float)-np.asarray(b,float))**2))
def load(p,size=SZ):
    from PIL import Image
    im=Image.open(p).convert('RGB'); w,h=im.size; m=min(w,h)
    return np.asarray(im.crop(((w-m)//2,(h-m)//2,(w+m)//2,(h+m)//2)).resize((size,size),Image.LANCZOS))
