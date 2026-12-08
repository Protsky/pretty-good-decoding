"""Equalizzatore per eco lunghe (fino a ~250 ms), guidato dagli strati gia' verificati dal CRC."""
import turbo as Tb
import numpy as np, zlib, modem as Mo, modem2 as M2, source as S
from modem import NS,N,CP,L,M,FB
from scipy.linalg import toeplitz, solve
PRE,POST=8,576; SEG=60; WIN=30; GD=1024
import os
PROFS=M2.PROFS
FC=None    # frequenza nota (oscillatore calibrato): ricerca stretta +-2 Hz
TH=int(os.environ.get('CIRRUS_TH','8'))
class RxL(M2.Rx2):
    def prep(s,w):
        z=Mo.mf(Mo.to_bb(w),s.sync[0]); t0=s.sync[2]; os=4
        from scipy.ndimage import map_coordinates
        p=(t0+np.arange(-GD,NS*L+GD)*(1+s.sync[1]*1e-6))*os
        s.y=map_coordinates(z.real,[p],order=3,mode='constant')+1j*map_coordinates(z.imag,[p],order=3,mode='constant')
        s.y0=s.y
    def coherent(s,w):
        """ML coerente su tutta la trama: frequenza, clock e ritardo dal solo pilota"""
        f,p,t=s.sync; zm=Mo.mf(Mo.to_bb(w),f); Kp=np.conj(np.fft.fft(Mo.PIL,axis=1)); D=np.fft.fft(Mo.sample(zm,t,p)[:,CP:],axis=1)*Kp
        k=np.fft.fftfreq(N)*N; tt=np.arange(NS)-NS/2; os_=4; best=(-1,)
        for dp in np.arange(-8,8.1,1.):
            E=D*np.exp(2j*np.pi*np.outer(tt*L*dp*1e-6,k)/N); Z=np.zeros((NS,N*os_),complex); Z[:,:N//2]=E[:,:N//2]; Z[:,-N//2:]=E[:,-N//2:]
            c=np.fft.ifft(Z,axis=1); c=np.concatenate([c[:,-64*os_:],c[:,:64*os_]],1); F=np.abs(np.fft.fft(c,2048,axis=0))**2; i,j=np.unravel_index(F.argmax(),F.shape)
            if F[i,j]>best[0]: best=(F[i,j],dp,(i if i<1024 else i-2048)/2048/(L/FB),(j-64*os_)/os_,F[i,j]/F.mean())
        _,dp,df,dt,q=best; s.cq=q
        # interpolazione fine di clock e frequenza attorno al massimo
        for st_p,st_f in((.5,.004),(.2,.0015),(.1,.0007)):
            g=[]
            for a in(-2,-1,0,1,2):
                for b in(-2,-1,0,1,2):
                    for e in(-.25,0,.25):
                        P=np.exp(2j*np.pi*(np.outer(tt*L*(dp+a*st_p)*1e-6+dt+e*st_p/.5,k)/N)); v=abs(np.sum((D*P).sum(1)*np.exp(-2j*np.pi*(df+b*st_f)*tt*L/FB))); g.append((v,dp+a*st_p,df+b*st_f,dt+e*st_p/.5))
            _,dp,df,dt=max(g)
        p2=p+dp; t2=t+dt-dp*1e-6*NS*L/2-6.; return (f+df,p2,t2)
    def usesync(s,w,sy):
        s.sync=sy; r=Mo.sample(Mo.mf(Mo.to_bb(w),sy[0]),sy[2],sy[1]); s.Y=np.fft.fft(r[:,CP:],axis=1)/np.sqrt(N); s.reset(); s.prep(w)
    def xknown(s):
        x=np.fft.ifft(s.K,axis=1)*np.sqrt(N); x=np.concatenate([x[:,-CP:],x],1).ravel()
        return np.concatenate([np.zeros(GD),x,np.zeros(GD)])
    def est(s,y,x,a,b):
        n=b-a; nf=1<<int(np.ceil(np.log2(n+2*(PRE+POST)+2048)))
        Yk=y[a-PRE:b+POST]; xs=x[a:b]; Xf=np.fft.fft(xs,nf); Yf=np.fft.fft(Yk,nf)
        r=np.fft.ifft(np.abs(Xf)**2)[:PRE+POST]; c=np.fft.ifft(Yf*np.conj(Xf))[:PRE+POST]   # tap j -> ritardo j-PRE
        T=toeplitz(r,np.conj(r)); E=r[0].real; lam=np.full(PRE+POST,E*1e-3); ey=np.sum(np.abs(y[a:b])**2)
        for _ in range(3):
            h=solve(T+np.diag(lam),c,assume_a='her'); res=max(ey-np.real(np.vdot(h,c)),ey*1e-4)/n
            p=np.convolve(np.abs(h)**2,np.ones(17)/17,'same'); nv=res/E*n/n; p=np.maximum(p-nv,nv*.02); lam=res/p
        return h,res,float(np.sum(np.minimum(nv*np.ones(len(p)),p)))
    def soft_long(s):
        x=s.xknown(); Pu=max(1-s.known,1e-3); y=s.y0
        out=np.empty((NS,N),complex); var=np.empty((NS,1)); snr=[]
        # correzione di fase/guadagno lenta per simbolo
        for it in range(2):
            mod=np.zeros(len(y),complex); HH=[]
            for k in range(0,NS,SEG):
                a=GD+max(k-WIN,0)*L; b=GD+min(k+SEG+WIN,NS)*L; h,res,err=s.est(y,x,a,b); HH.append((h,res,err))
                i0=GD+k*L; i1=GD+(k+SEG)*L; lo=max(i0-POST-PRE-GD//2,0); hi=min(i1+GD//2,len(y))
                m=np.convolve(x[lo:hi],h)[PRE:PRE+hi-lo]; mod[i0:i1]=m[i0-lo:i1-lo]
            if it==0:
                q=(y*np.conj(mod))[GD:GD+NS*L].reshape(NS,L).sum(1); w=(np.abs(mod)**2)[GD:GD+NS*L].reshape(NS,L).sum(1)
                from scipy.ndimage import gaussian_filter1d as g1
                g=g1(q,2.,mode='nearest')/g1(w,2.,mode='nearest'); ph=np.unwrap(np.angle(g)); 
                if np.max(np.abs(np.diff(ph)))<.8:
                    y=y.copy(); y*=np.exp(-1j*np.interp(np.arange(len(y)),GD+(np.arange(NS)+.5)*L,ph))
        s.y0=y
        for j,k in enumerate(range(0,NS,SEG)):
            h,res,err=HH[j]; a=k*L; nfft=SEG*L+2*GD
            nfft=SEG*L+2*GD; xs=x[a:a+nfft]; ys=y[a:a+nfft]; m=np.convolve(x[max(a-POST,0):a+nfft],h); m=m[(a-max(a-POST,0))+PRE:][:nfft]
            R=ys-m; P=np.sum(np.abs(h)**2); core=R[GD:GD+SEG*L]; n0=max(np.mean(np.abs(core)**2)-P*Pu,1e-4*P)
            H=np.fft.fft(np.concatenate([h,np.zeros(nfft-len(h))]))*np.exp(2j*np.pi*PRE*np.fft.fftfreq(nfft))
            G=Pu*np.conj(H)/(Pu*np.abs(H)**2+n0+s.known*err); mu=np.mean(G*H).real
            e=np.fft.ifft(np.fft.fft(R)*G)[GD:GD+SEG*L].reshape(SEG,L)[:,CP:]/mu
            out[k:k+SEG]=Mo.idaft(e); var[k:k+SEG]=max(Pu*(1-mu)/mu,1e-9); snr.append(P/n0)
        s.Pu=Pu; s.snr=float(np.mean(snr)); return out,var
SIDE=None   # (istanti d'inizio in campioni a 12 kHz, scarti di frequenza relativi in Hz) per registrazione, se noti
def vote(rx,ws):
    """profilo deciso insieme: somma delle metriche globali su tutti i passaggi"""
    import gacq; T=np.zeros(M2.NCOV)-1e9; B=[]
    for w in ws:
        g=gacq.gacq_fast(w,PROFS,threads=TH,**({} if FC is None else dict(fmax=2.,fc=FC))); B.append(g)
        for j in PROFS: T[j]=(0 if T[j]<-1e8 else T[j])+g[j][0]
    return int(T.argmax()),B,T
def listdec(use,ws,ll=0):
    """prova ipotesi di sincronismo e di finestra finche' il CRC del primo strato passa"""
    b=Mo.SIZES[0]; k=(b+4)*8; pi,pm,sg=Mo.perms(0,k); orig=[(r.sync,r.Y.copy()) for r in use]; w_of={id(r):w for r,w in zip(getattr(listdec,'all',use),ws)}
    def attempt(width,trk):
        D=np.zeros(M)
        for r in use:
            r.reset(); r.fw=width
            if trk: r.track()
            r.chan(); x,v=r.soft(); oth=max(r.Pu-Mo.A_L[0],0); q=np.empty(M); q[::2]=x.real.ravel(); q[1::2]=x.imag.ravel(); D+=q*np.repeat((2*np.sqrt(Mo.A_L[0]/2)/((v+oth)/2)*np.ones((1,N))).ravel(),2)
        h,ok=Tb.decode(np.bincount(np.arange(M)%Mo.nc(k),(D*sg)[pm],Mo.nc(k)),k,24,lambda h:Mo.crc_ok(h,0,b)); return ok
    for stage in('orig','coer','glob'):
        if stage!='orig':
            for r in use:
                try:
                    if stage=='glob':
                        if not listdec.glob: raise ValueError
                        import gacq; b_=gacq.gacq(w_of[id(r)],[r.j])[r.j]; r.sync=(b_[1],b_[2],b_[3]); r.gq=b_[0]
                    r.usesync(w_of[id(r)],r.coherent(w_of[id(r)]))
                except Exception: pass
        Ys=[r.Y.copy() for r in use]
        for trk,wd in(((True,None),) if stage=='orig' else ((False,200),(False,60),(True,200),(True,None),(False,15))):
            for r,y in zip(use,Ys): r.Y=y.copy()
            if attempt(wd,trk):
                for r,y in zip(use,Ys): r.Y=y.copy(); r.reset(); r.fw=wd; r.notrk=not trk
                return stage,wd,trk
    for r,(sy,y) in zip(use,orig): r.Y=y; r.sync=sy; r.reset(); r.fw=None
    return None
def receive(ws,verbose=False,longeq=True,deep=True):
    rx=[]
    for w in ws:
        try:
            if len(ws)>2: raise ValueError    # piu' passaggi: l'aggancio si fa col voto congiunto
            r=RxL(w)
        except Exception:
            r=RxL.__new__(RxL); r.j=0; r.q=0; M2.setp(0); r.sync=(0.,0.,0.); r.Y=np.ones((NS,N),complex); r.reset()
        r.prep(w); rx.append(r)
    js=[r.j for r in rx]; j=max(set(js),key=lambda k:sum(r.q for r in rx if r.j==k)); use=[r for r in rx if r.j==j]; M2.setp(j); listdec.ws=[w for r,w in zip(rx,ws) if r.j==j]
    for r in use: r.reset()
    listdec.all=use; listdec.glob=False
    got=b''; alive=True; mode='corto'; log=[]; lst=listdec(use,listdec.ws)
    if lst is None and deep and SIDE is not None:      # iter. 14 (H23): aggancio congiunto con tempi e scarti di frequenza noti (effemeridi)
        import jacq; tags,fks=SIDE; g=jacq.joint_known(ws,tags,fks,PROFS); j=g['prof']; M2.setp(j); use=rx; listdec.all=rx; log.append(('noto',j,round(g['T']/max(g['T2'],1e-9),2)))
        for r,w,t0,fk in zip(rx,ws,tags,fks):
            a=max(0,int(t0-.02*12000)); r.j=j; r.sync=(g['f']+fk,g['ppm'],g['d']+a*FB/12000.); r.reset()
            try: r.usesync(w,r.coherent(w))
            except Exception: pass
        lst=listdec(use,ws)
    if lst is None and deep and len(ws)>=3 and os.environ.get('CIRRUS_JOINT','1')=='1':   # aggancio congiunto (incognite comuni)
        import gacq; J_=gacq.joint(ws,PROFS,threads=TH); j=J_['prof']; M2.setp(j); use=rx; listdec.all=rx; log.append(('congiunto',j,round(J_['q'],2)))
        for r,w,t_ in zip(rx,ws,J_['t']):
            r.j=j; r.sync=(J_['f'],J_['ppm'],t_); r.reset()
            try: r.usesync(w,r.coherent(w))
            except Exception: pass
        lst=listdec(use,ws)
    if lst is None and deep:         # segnale profondo: voto congiunto e aggancio globale su TUTTI i passaggi
        j,B,T=vote(rx,ws); M2.setp(j); use=rx; listdec.all=rx
        for r,w,b_ in zip(rx,ws,B): 
            r.j=j; r.sync=(b_[j][1],b_[j][2],b_[j][3]); r.reset()
            try: r.usesync(w,r.coherent(w))
            except Exception: pass
        lst=listdec(use,ws)
        if lst is None and T.max()/len(ws)>150:            # canale veloce (solo segnale forte): blocchi da 0.25 s, poi rifinitura non coerente
            import gacq; T2=np.zeros(M2.NCOV)-1e9; B2=[]
            for w in ws:
                g=gacq.gacq_fade(w,PROFS); B2.append(g)
                for k in PROFS: T2[k]=(0 if T2[k]<-1e8 else T2[k])+g[k][0]
            j2=int(T2.argmax()); M2.setp(j2)
            for r,w,b_ in zip(rx,ws,B2):
                r.j=j2; r.reset()
                try: f_,p_,t_,_=M2.refine(Mo.to_bb(w),b_[j2][1],b_[j2][2],b_[j2][3]); r.usesync(w,(f_,p_,t_))
                except Exception: pass
            log.append(('fade',j2,[round(float(T2[k])) for k in PROFS])); lst=listdec(use,ws)
        log.append(('voto',j,[round(float(T[k]),1) for k in PROFS]))
    def dec(l,k,pi,pm,sg,soft):
        D=np.zeros(M)
        for r in use:
            x,v=soft(r); oth=max(r.Pu-Mo.A_L[l],0); q=np.empty(M); q[::2]=x.real.ravel(); q[1::2]=x.imag.ravel()
            D+=q*np.repeat((2*np.sqrt(Mo.A_L[l]/2)/((v+oth)/2)*np.ones((1,N))).ravel(),2)
        t=Mo.ra_dec(np.bincount(np.arange(M)%Mo.nc(k),(D*sg)[pm],Mo.nc(k)),pi,k,80,l,Mo.SIZES[l]); bits=((t<0).astype(int))^Mo.scr(l,k); raw=np.packbits(bits).tobytes(); return bits,raw
    def short(r):
        if not (getattr(r,'notrk',False) and r.known<.5): r.track()
        r.chan(); return r.soft()
    for l,b in enumerate(Mo.SIZES):
        k=(b+4)*8; pi,pm,sg=Mo.perms(l,k); ok=False
        order=['corto','lungo'] if mode=='corto' else ['lungo','corto']
        for md in order:
            if md=='lungo' and not longeq: continue
            try: bits,raw=dec(l,k,pi,pm,sg,short if md=='corto' else (lambda r:r.soft_long()))
            except (ValueError,np.linalg.LinAlgError): continue   # solo rumore: stima del canale degenere
            if zlib.crc32(raw[:b]).to_bytes(4,'big')==raw[b:]: ok=True; mode=md; break
        if not ok: alive=False; break
        log.append(mode); got+=raw[:b]; X=Mo.layer_syms(bits,l)
        for r in use: r.add(X,Mo.A_L[l])
    if not got: return None,0,False,rx,log
    st=S.decode(np.frombuffer(got,np.uint8)); rec,v=S.recon(st); import alf; rec=alf.coef(rec,st); receive.last=rec
    if alive:
        idx,ow,g=Mo.an_alloc(v); pm=np.random.default_rng(77).permutation(M); k=len(idx); nu=np.zeros(k); de=np.zeros(k)
        for r in use:
            x,vv=r.soft_long() if mode=='lungo' else short(r); q=np.empty(M); q[::2]=x.real.ravel(); q[1::2]=x.imag.ravel(); vd=np.repeat((vv*np.ones((1,N))).ravel(),2)/2; amp=np.sqrt(Mo.A_AN/2)*g
            nu+=np.bincount(ow,amp*q[pm]/vd[pm],k); de+=np.bincount(ow,amp**2/vd[pm],k)
        rec=rec.copy(); rec[idx]+=nu/(de+1/v[idx])
    receive.last=rec
    return S.synth(rec),len(got),alive,rx,log
