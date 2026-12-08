"""CIRRUS v2 - scala digitale stretta attorno al punto di lavoro + analogico sul residuo + accumulo di passaggi.
Il profilo (punto di lavoro) e' segnalato dalla firma del pilota. Nessuna intestazione."""
import numpy as np, zlib, modem as Mo, source as S
from modem import NS,N,CP,L,M,FB,PER,PT
TARGETS=[-20,-15,-10,-5,0,5,10,15]
OFF  =np.array([-12.,-8.,-4.,0.,6.]); SHARE=np.array([.06,.10,.16,.66,.02])
MID=[-17.5,-12.5,-7.5,-2.5]   # pgd_next: profili mono intermedi (iter. 8/8b), indici 16..19
NCOV=16+len(MID); COVS=np.random.default_rng(777).choice([-1.,1.],(NCOV,NS//PER))   # le prime 16 firme sono identiche alla baseline
MONO=np.array([0,0,0,1.,0])
PROFS=list(range(14))+list(range(16,16+len(MID)))   # pgd_next: 7 = profondo con pilota 15% (iter. 7); 16..19 intermedi
def setp(i,off=OFF,share=None):
    deep=i in(6,7); mid=i>=16; share=(MONO if (i>=8 or deep) else SHARE) if share is None else share; tg=-20 if deep else MID[i-16] if mid else TARGETS[i%8]; Mo.A_PIL=(.30 if i==6 else float(__import__('os').environ.get('PGD_P7','0.15'))) if deep else (.10 if tg<=-15 else .06); Mo.A_AN=(.02 if tg>=0 else .006) if (i<6) else 0.
    cont=i==16   # margine continuo (iter. 8b) solo dove e' stato validato (-17,5 dB); gli altri profili restano bit-identici alla baseline
    a=share/share.sum()*(1-Mo.A_PIL-Mo.A_AN); thr=tg+off+10*np.log10(2500/FB); s=10**(thr/10)
    sz=[];al=[];acc=Mo.A_AN+a.sum()
    for l in range(len(a)):
        if a[l]<=0: continue
        acc-=a[l]; sinr=a[l]*s[l]/(1+acc*s[l])
        gap=1.7; B=0
        for _ in range(4):
            R=.5*np.log2(1+sinr*10**(-gap/10)); B=int(R*M/8)-4; gap=float(np.interp(np.log(max(B,1)),np.log([20,60,150,475,2000]),[2.9,2.3,2.05,1.75,1.65])) if cont else 2.9 if B<40 else 2.3 if B<90 else 2.05 if B<250 else 1.75 if B<900 else 1.65
        if B<14:                      # troppo poco per uno strato: la potenza passa allo strato successivo
            if l+1<len(a): a[l+1]+=a[l]; acc+=0
            continue
        n=int(np.ceil(B/4900)); p=acc
        sinr_parts=((1+sinr)**(1/n)-1)          # SIC tra sotto-strati a soglia uguale
        tot=1+(acc+a[l])*s[l]
        for j in range(n):
            q=tot*sinr_parts/(1+sinr_parts); al.append(q/s[l]); tot-=q; sz.append(B//n)
    Mo.SIZES=sz; Mo.A_L=np.array(al); Mo.PIL=(np.tile(PT,(NS//PER,1)).reshape(NS//PER,PER,N)*COVS[i][:,None,None]).reshape(NS,N); Mo.COV=COVS[i]
    return sz
def transmit_deep(im,papr=None,pilot=.30):
    """pgd_next: pilot=.30 portata massima (-28 dB, 8 registrazioni); pilot=.15 +22% di byte fino a -27 dB (iter. 7)"""
    setp({.30:6,.15:7}[pilot]); return Mo.transmit(im,papr_db=papr,layers=len(Mo.SIZES))
def transmit(im,target,papr=None,mono=False,coef=None):
    setp(16+MID.index(target) if (mono and target in MID) else TARGETS.index(target)+(8 if mono else 0)); return Mo.transmit(im,papr_db=papr,layers=len(Mo.SIZES),coef=coef)
def metric(e,widths=(3,9,33,65)):
    """periodogrammi (righe) -> miglior eccesso normalizzato su larghezze doppler diverse"""
    m=e.mean(-1,keepdims=True)+1e-30; c=np.cumsum(np.concatenate([e[...,-40:],e,e[...,:40]],-1),-1); n=e.shape[-1]; out=[]
    for w in widths:
        h=w//2; i=np.arange(n)+40; out.append(((c[...,i+h]-c[...,i-h-1])/m[...,0:1]-w).max(-1)/np.sqrt(w))
    return np.max(out,0)
def acquire(w,prof=None):
    z4=Mo.to_bb(w); f0,pp,t0,q=Mo.acquire(z4); per=PER*L*2
    ref=np.zeros(per,complex); ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel(); zz=Mo.mf(z4,f0)[::2]; nf=len(zz)+per
    C=np.fft.ifft(np.fft.fft(zz,nf)*np.conj(np.fft.fft(ref,nf)))[:len(zz)]; st=per*(1+pp*1e-6); lag=(t0*2)%st
    # tap multipli: somma non coerente sui ritardi (multipath)
    pos=np.round(lag+np.arange(int(len(zz)/st)+1)*st).astype(int); nb=NS//PER; pad=nb//3; best=(-1,)
    cand=range(NCOV) if prof is None else [prof]; PP=np.zeros((len(pos)+2*pad-nb+1,NCOV))-1
    for d in(-2,0,2,4):
        p=pos+d; ok=(p>=0)&(p<len(C)); c=np.where(ok,C[np.clip(p,0,len(C)-1)],0); cc=np.concatenate([np.zeros(pad),c,np.zeros(pad)])
        cc=cc/(np.abs(cc)+np.abs(cc).mean()+1e-30)
        for sh in range(PP.shape[0]):
            for j in cand:
                e=np.abs(np.fft.fft(cc[sh:sh+nb]*COVS[j],256))**2; PP[sh,j]+=metric(e)
    zc=(PP-np.median(PP))/(1.4826*np.median(np.abs(PP-np.median(PP)))+1e-9)
    # metrica differenziale: fine blocco b x inizio blocco b+1 (0.25 s): regge al fading veloce
    nblk=len(pos); sc=np.zeros((nblk,PER,8),complex)
    for u in range(PER):
        rr=np.zeros(L*2,complex); rr[::2]=np.concatenate([PT[u,-CP:],PT[u]]); cu=np.fft.ifft(np.fft.fft(zz,nf)*np.conj(np.fft.fft(rr,nf)))[:len(zz)]
        for a_,dl in enumerate(range(-6,26,4)):
            pp_=pos+u*L*2+dl; ok=(pp_>=0)&(pp_<len(cu)); sc[:,u,a_]=np.where(ok,cu[np.clip(pp_,0,len(cu)-1)],0)
    rot=np.exp(0j); d=np.zeros(nblk-1)
    dd=(sc[1:,:2].sum(1)*np.conj(sc[:-1,-2:].sum(1))).sum(1); inn=(sc[:,2:4]*np.conj(sc[:,0:2])).sum(); rot=inn/(abs(inn)+1e-30)
    d=np.real(dd*np.conj(rot)); d=d/(np.abs(d)+np.abs(d).mean()+1e-30); dc=np.concatenate([np.zeros(pad),d,np.zeros(pad)])
    X=COVS[:,1:]*COVS[:,:-1]; QQ=np.array([[dc[sh:sh+nb-1]@X[j_] for j_ in range(NCOV)] for sh in range(PP.shape[0])])/np.sqrt((dc**2).sum()+1e-9)
    zd=(QQ-np.median(QQ))/(1.4826*np.median(np.abs(QQ-np.median(QQ)))+1e-9)
    Z=np.maximum(zc/max(zc.max(),1)*min(zc.max(),99),-9); pick=zc if zc.max()/6>zd.max()/4.5 else zd
    pick=np.where(np.isin(np.arange(NCOV),[cand[0]] if len(cand)==1 else PROFS)[None],pick,-1e9)
    sh,j=np.unravel_index(pick.argmax(),pick.shape); return z4,f0,pp,(lag+(sh-pad)*st)/2,int(j),q
def refine(z4,f0,pp,t0):
    from scipy.ndimage import gaussian_filter1d as g1
    cp=np.conj(np.fft.fft(Mo.PIL,axis=1)); f=f0; p=pp; t=t0
    def taps(zm,p,t): c=np.fft.ifft(np.fft.fft(Mo.sample(zm,t,p)[:,CP:],axis=1)*cp,axis=1); return np.concatenate([c[:,-14:],c[:,:30]],1)
    def met(c):   # coerenza 12 simboli (1.5 s) e 60 simboli (7.5 s)
        out=[]
        for nseg in(40,8):
            F=(np.abs(np.fft.fft(c.reshape(nseg,-1,c.shape[1]),256,axis=1))**2).sum((0,2)); k=int(F.argmax()); out.append((F[k]/F.mean(),(k if k<128 else k-256)/256/(L/FB)))
        a,b=out; return (a[0]+b[0],b[1] if abs(b[1]-a[1])<.4 else a[1])
    zm=Mo.mf(z4,f); cand=[]
    for d in range(-30,31,3):
        tt=t-d*1e-6*NS*L/2; m,df=met(taps(zm,p+d,tt)); cand.append((m,df,p+d,tt))
    _,df,p,t=max(cand,key=lambda a:a[0]); f+=df
    for _ in range(3):
        zm=Mo.mf(z4,f); c=taps(zm,p,t); E=np.abs(c.reshape(60,8,-1).sum(1))**2
        e=E.reshape(2,30,-1).sum(1); e=e-np.median(e,1,keepdims=True); e=np.maximum(e,0)**2
        # correlazione tra profili di ritardo delle due meta' -> deriva
        up=16; a,b=[np.interp(np.arange(0,43,1/up),np.arange(44),g1(x,.6)) for x in e]; cor=np.array([np.sum(np.roll(a,k)*b) for k in range(-3*up,3*up+1)]); d=(cor.argmax()-3*up)/up
        dp=d/(NS*L/2)*1e6*.8; p+=dp; t-=dp*1e-6*NS*L/2
        tot=g1(e.sum(0),.6); pk=tot.argmax(); first=np.nonzero(tot>.06*tot[pk])[0][0]; t+=first-14
    return f,p,t-6+0., Mo.sample(Mo.mf(z4,f),t-6+0.,p)
class Rx2(Mo.Rx):
    def __init__(s,w):
        z4,f,pp,t,j,q=acquire(w); s.q=q; s.j=j; setp(j); f,pp,t,r=refine(z4,f,pp,t); s.sync=(f,pp,t)
        s.Y=np.fft.fft(r[:,CP:],axis=1)/np.sqrt(N); s.reset()
    def reset(s): s.K=np.sqrt(Mo.A_PIL)*np.fft.fft(Mo.PIL,axis=1)/np.sqrt(N); s.known=Mo.A_PIL; s.width=None
def receive(ws):
    rx=[w if isinstance(w,Rx2) else Rx2(w) for w in ws]
    js=[r.j for r in rx]; j=max(set(js),key=lambda k:sum(r.q for r in rx if r.j==k))
    if j not in PROFS: return None,0,False,rx
    use=[r for r in rx if r.j==j]; setp(j)
    for r in use: r.reset()
    o,n,al,_=Mo.receive(use); return o,n,al,rx
