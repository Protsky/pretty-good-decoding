"""Aggancio globale: correlazione col pilota intero, 8 blocchi coerenti da 7.5 s, somma non coerente con deriva di clock."""
import numpy as np, scipy.fft as sf, modem as Mo, modem2 as M2
from modem import NS,N,CP,L,FB,PER,PT
from numba import njit
@njit(cache=True)
def best_shift(C,pps,Lb,nd):
    b=-1.;bp=0;bd=0
    for ip in range(len(pps)):
        for d in range(nd):
            s=0.
            for k in range(C.shape[0]):
                q=d+int(round(k*Lb*pps[ip]*1e-6))
                if 0<=q<nd: s+=C[k,q]
            if s>b: b=s;bp=ip;bd=d
    return b,bp,bd
def gacq(w,profs,fmax=60.,nb=8,off=0,fstep=None):
    z=Mo.to_bb(w)[::2]; nd=max(len(z)-NS*L*2,200); Lb=NS*L*2//nb; NF=1<<int(np.ceil(np.log2(Lb+nd+2))); df=2*FB/NF
    rr=Mo.rrc(np.fft.fftfreq(NF,1/(2*FB))).astype(np.float32); Y=[]
    for k in range(nb):
        s=z[k*Lb+off:(k+1)*Lb+nd+off]; Y.append(sf.fft(s.astype(np.complex64),NF))
    Y=np.array([np.pad(y,(0,0)) for y in Y]) if len(set(len(y) for y in Y))==1 else None; out={}; pps=np.arange(-60,61,12.); ks=np.arange(-int(fmax/df),int(fmax/df)+1,max(1,int(round((fstep or df)/df))))
    pw=np.mean(np.abs(z)**2)
    for j in profs:
        P=(np.tile(PT,(NS//PER,1)).reshape(NS//PER,PER,N)*M2.COVS[j][:,None,None]).reshape(NS,N); x=np.zeros(NS*L*2,complex); x[::2]=np.concatenate([P[:,-CP:],P],1).ravel()
        R=np.array([np.conj(sf.fft(x[k*Lb+off:(k+1)*Lb+off].astype(np.complex64),NF)) for k in range(nb)])*rr; b=(-1.,)
        for i in ks:
            c=sf.ifft(np.roll(Y,-i,axis=1)*R,axis=1)[:,:nd]; C=(c.real**2+c.imag**2); m=C.mean()
            v,ip,d=best_shift(C.astype(np.float64)/m,pps,Lb,nd)
            if v>b[0]: b=(v,i*df,pps[ip],d/2.)
        out[j]=b
    return out

from numba import prange
@njit(cache=True,nogil=True)
def comb(Cr,Ci,cov,pps,nd,P,nper,nb):
    """Cr+jCi: correlazione con un periodo (lag). cov (profili,nper). -> per profilo (val,ipp,d)"""
    J=cov.shape[0]; out=np.zeros((J,3)); pb=nper//nb; T=np.empty((nb,nd),np.float32)
    for j in range(J):
        m=0.
        for k in range(nb):
            ar=np.zeros(nd,np.float32); ai=np.zeros(nd,np.float32)
            for q in range(k*pb,(k+1)*pb):
                c=cov[j,q]; o=q*P
                if c>0:
                    for d in range(nd): ar[d]+=Cr[o+d]; ai[d]+=Ci[o+d]
                else:
                    for d in range(nd): ar[d]-=Cr[o+d]; ai[d]-=Ci[o+d]
            for d in range(nd): T[k,d]=ar[d]*ar[d]+ai[d]*ai[d]; m+=T[k,d]
        m=m/(nb*nd)+1e-30; b=-1.
        for ip in range(len(pps)):
            for d in range(nd):
                s=0.
                for k in range(nb):
                    x=d+int(round((k+.5)*pb*P*pps[ip]*1e-6))
                    if 0<=x<nd: s+=T[k,x]
                if s>b: b=s; out[j,0]=s/m; out[j,1]=ip; out[j,2]=d
    return out
def gacq_fast(w,profs=tuple(M2.PROFS),fmax=60.,nb=6,threads=1,fc=0.,fstep=.06):
    z=Mo.to_bb(w)[::2].astype(np.complex64); P=PER*L*2; nper=NS//PER; nd=max(len(z)-NS*L*2,200); n=NS*L*2+nd+P; NF=sf.next_fast_len(n); df=2*FB/NF
    z=np.concatenate([z,np.zeros(max(n-len(z),0),np.complex64)])[:n]; Y=sf.fft(z,NF); ref=np.zeros(P,np.complex64); ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel(); R=(np.conj(sf.fft(ref,NF))*Mo.rrc(np.fft.fftfreq(NF,1/(2*FB)))).astype(np.complex64)
    sup=np.nonzero(np.abs(R)>0)[0]; pps=np.arange(-60,61,12.); cov=M2.COVS[list(profs)].astype(np.float64); step=max(1,int(round(fstep/df))); ks=np.arange(int((fc-fmax)/df),int((fc+fmax)/df)+1,step)
    comb(np.zeros(10+nper*P+nd,np.float32),np.zeros(10+nper*P+nd,np.float32),cov[:1],pps,nd,P,nper,nb)
    def one(i):
        S=np.zeros(NF,np.complex64); S[sup]=Y[(sup+i)%NF]*R[sup]; c=sf.ifft(S,overwrite_x=True); return i,comb(np.ascontiguousarray(c.real),np.ascontiguousarray(c.imag),cov,pps,nd,P,nper,nb)
    best={j:(-1.,) for j in profs}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(threads) as ex:
        for i,o in ex.map(one,ks):
            for a,j in enumerate(profs):
                if o[a,0]>best[j][0]: best[j]=(o[a,0],i*df,pps[int(o[a,1])],o[a,2]/2.)
    return best
def gacq_fade(w,profs=tuple(M2.PROFS)): return gacq(w,profs,60.,nb=239,off=L*2,fstep=1.)

@njit(cache=True,nogil=True)
def comb_grid(Cr,Ci,cov,pps,nd,P,nper,nb):
    """come comb, ma per ogni (profilo, ppm) il massimo sui ritardi: out[j,ip]=(valore normalizzato, ritardo)"""
    J=cov.shape[0]; out=np.zeros((J,len(pps),2)); pb=nper//nb; T=np.empty((nb,nd),np.float32)
    for j in range(J):
        m=0.
        for k in range(nb):
            ar=np.zeros(nd,np.float32); ai=np.zeros(nd,np.float32)
            for q in range(k*pb,(k+1)*pb):
                c=cov[j,q]; o=q*P
                if c>0:
                    for d in range(nd): ar[d]+=Cr[o+d]; ai[d]+=Ci[o+d]
                else:
                    for d in range(nd): ar[d]-=Cr[o+d]; ai[d]-=Ci[o+d]
            for d in range(nd): T[k,d]=ar[d]*ar[d]+ai[d]*ai[d]; m+=T[k,d]
        m=m/(nb*nd)+1e-30
        for ip in range(len(pps)):
            b=-1.; bd=0
            for d in range(nd):
                s=0.
                for k in range(nb):
                    x=d+int(round((k+.5)*pb*P*pps[ip]*1e-6))
                    if 0<=x<nd: s+=T[k,x]
                if s>b: b=s; bd=d
            out[j,ip,0]=b/m; out[j,ip,1]=bd
    return out
def gacq_grid(w,profs=tuple(M2.PROFS),fmax=60.,nb=6,threads=1,fstep=.06):
    """griglia completa (frequenze comuni in Hz) x profili x ppm: valori e ritardi, per l'aggancio congiunto"""
    z=Mo.to_bb(w)[::2].astype(np.complex64); P=PER*L*2; nper=NS//PER; nd=max(len(z)-NS*L*2,200); n=NS*L*2+nd+P; NF=sf.next_fast_len(n); df=2*FB/NF
    z=np.concatenate([z,np.zeros(max(n-len(z),0),np.complex64)])[:n]; Y=sf.fft(z,NF); ref=np.zeros(P,np.complex64); ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel(); R=(np.conj(sf.fft(ref,NF))*Mo.rrc(np.fft.fftfreq(NF,1/(2*FB)))).astype(np.complex64)
    sup=np.nonzero(np.abs(R)>0)[0]; pps=np.arange(-60,61,12.); cov=M2.COVS[list(profs)].astype(np.float64); fr=np.arange(-fmax,fmax+1e-9,fstep)
    comb_grid(np.zeros(10+nper*P+nd,np.float32),np.zeros(10+nper*P+nd,np.float32),cov[:1],pps,nd,P,nper,nb)
    V=np.zeros((len(fr),len(profs),len(pps)),np.float32); Dl=np.zeros_like(V)
    def one(a):
        i=int(round(fr[a]/df)); S=np.zeros(NF,np.complex64); S[sup]=Y[(sup+i)%NF]*R[sup]; c=sf.ifft(S,overwrite_x=True)
        return a,comb_grid(np.ascontiguousarray(c.real),np.ascontiguousarray(c.imag),cov,pps,nd,P,nper,nb)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(threads) as ex:
        for a,o in ex.map(one,range(len(fr))): V[a]=o[...,0]; Dl[a]=o[...,1]/2.
    return fr,pps,V,Dl
def joint(ws,profs=tuple(M2.PROFS),threads=1,**kw):
    """aggancio congiunto: incognite comuni (frequenza, ppm, profilo), ritardo proprio per passaggio"""
    G=[gacq_grid(w,profs,threads=threads,**kw) for w in ws]; fr,pps=G[0][0],G[0][1]
    S=sum(g[2] for g in G); a,j,ip=np.unravel_index(int(S.argmax()),S.shape)
    # contrasto: miglior valore congiunto contro la mediana (diagnostica)
    q=float(S[a,j,ip]/np.median(S))
    return dict(prof=profs[j],f=float(fr[a]),ppm=float(pps[ip]),t=[float(g[3][a,j,ip]) for g in G],q=q,S=float(S[a,j,ip]))
