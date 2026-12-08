"""Tolleranza ai buchi: Viterbi sul tempo + cancellature + raffinamento guidato dagli strati verificati."""
import numpy as np, zlib, modem as Mo, modem2 as M2, eqlong as Q, source as S
from modem import NS,N,CP,L,M,FB,FS,FC,PER,PT
from numba import njit
PL=PER*L*2
@njit(cache=True)
def vit_coarse(score,pn,pf,D):
    nb,ns=score.shape; bp=np.zeros((nb,ns),np.int16); a=score[0].copy(); dq=np.zeros(ns+D+2,np.int64)
    for k in range(1,nb):
        bi=0
        for s in range(ns):
            if a[s]>a[bi]: bi=s
        j=a[bi]-pf; b=np.empty(ns); h=0; t=0
        for u in range(-D,ns):                      # massimo mobile sugli ultimi D stati (salto in avanti)
            if u>=0:
                while h<t and dq[h]<u-D: h+=1
                s=u; v=a[s]; q=s
                l=s-1 if s>0 else ns-1; r=s+1 if s<ns-1 else 0
                if a[l]-1.5>v: v=a[l]-1.5; q=l
                if a[r]-1.5>v: v=a[r]-1.5; q=r
                if h<t:
                    m=dq[h]%ns
                    if a[m]-pn>v: v=a[m]-pn; q=m
                if j>v: v=j; q=bi
                b[s]=v+score[k,s]; bp[k,s]=q
            while h<t and a[dq[t-1]%ns]<=a[u%ns]: t-=1
            dq[t]=u; t+=1
        a=b
    path=np.zeros(nb,np.int64); path[-1]=a.argmax()
    for k in range(nb-1,0,-1): path[k-1]=bp[k,path[k]]
    return path,a.max()
def coarse(w,B=90,rho=4.):
    """percorso di fase (mod periodo del pilota), non coerente a blocchi di 40 ms; ricerca in frequenza"""
    z=Mo.to_bb(w); n0=len(z); t=np.arange(n0)/(FB*4); ref=np.zeros(PL,complex); ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel()
    R=np.fft.fft(ref); R=R*Mo.rrc(np.fft.fftfreq(PL,1/(FB*2))); best=None
    for f in np.arange(-56,57,8.):
        y=Mo.mf(z,f)[::2]; nb=len(y)//B; y=y[:nb*B].reshape(nb,B); E=np.sum(np.abs(y)**2,1)+1e-12
        sc=np.empty((nb,PL)); Pp=np.mean(np.abs(np.fft.ifft(R))**2)
        for k in range(nb):
            b=np.zeros(PL,complex); i=(k*B+np.arange(B))%PL; b[i]=y[k]
            c=np.fft.ifft(np.conj(np.fft.fft(b))*R)         # fase phi: ref[(i+phi)]*conj(y)
            sc[k]=np.minimum(np.abs(c)**2/(E[k]*Pp)*.5,20)*rho/(1+rho)-np.log(1+rho)
        p,v=vit_coarse(sc,6.,16.,200)
        if best is None or v>best[0]: best=(v,f,p,nb)
    return best
def rebuild(w,seg):
    """seg: lista (inizio_ric, fine_ric, offset) in campioni 12k -> audio ricostruito, maschera"""
    n=max(e+o for s,e,o in seg)+FS; o0=-min(0,min(s+o for s,e,o in seg)); n+=o0; y=np.zeros(n); m=np.zeros(n,np.float32)
    for s,e,o in seg: y[s+o+o0:e+o+o0]=w[s:e]; m[s+o+o0:e+o+o0]=1
    return y,m,[(s,e,o+o0) for s,e,o in seg]
def segs_from_path(p,B,nw):
    d=np.diff(p); d=(d+PL//2)%PL-PL//2; off=np.concatenate([[0],np.cumsum(d)]); s=[]; k0=0; r=FS/(FB*2)
    for k in range(1,len(p)+1):
        if k==len(p) or abs(off[k]-off[k-1])>2:
            o=int(round(np.median(off[k0:k])*r)); s.append((int(k0*B*r),int(min(k*B*r,nw)),o)); k0=k
    return s
@njit(cache=True)
def vit_fine(y,a,cen,hop,W,iv,pen):
    """y ricevuto (spezzato), a modello sull'asse ricostruito; offset in cen[k]+[-W,W)"""
    nh=len(cen); ns=2*W; bp=np.zeros((nh,ns),np.int16); A=np.zeros(ns); na=len(a)
    for k in range(nh):
        if k>0:
            sh=cen[k]-cen[k-1]; X=np.full(ns,-1e18)
            for s in range(ns):
                q=s+sh
                if q>=0 and q<ns: X[s]=A[q]
            bi=0
            for s in range(ns):
                if X[s]>X[bi]: bi=s
            # salto in avanti: miglior stato piu' basso; indietro: penalita' doppia
            run=-1e18; ri=0; B=np.empty(ns)
            for s in range(ns):
                v=X[s]; q=s
                if s>0 and X[s-1]-2.5>v: v=X[s-1]-2.5; q=s-1
                if s<ns-1 and X[s+1]-2.5>v: v=X[s+1]-2.5; q=s+1
                if run-pen>v: v=run-pen; q=ri
                if X[bi]-2*pen>v: v=X[bi]-2*pen; q=bi
                B[s]=v; bp[k,s]=q
                if X[s]>run: run=X[s]; ri=s
            A=B
        for s in range(ns):
            o=cen[k]-W+s; c=0.; e=0.
            for i in range(hop):
                t=k*hop+i; u=t+o
                if u>=0 and u<na: c+=y[t]*a[u]; e+=a[u]*a[u]
            A[s]+=(c-.5*e)*iv
    path=np.zeros(nh,np.int64); s=int(A.argmax())
    for k in range(nh-1,-1,-1):
        path[k]=cen[k]-W+s
        if k>0: s=bp[k,s]+0; 
        if k>0:
            s=s+0
            s=s+(cen[k]-cen[k-1])*1
    return path
class RxG(Q.RxL):
    def __init__(s,w,m,sync=None,j=None):
        s.w=w
        if sync is None: Mo.Rx.__init__  ; M2.Rx2.__init__(s,w)
        else:
            s.sync=sync; s.j=j; s.q=0; M2.setp(j); r=Mo.sample(Mo.mf(Mo.to_bb(w),sync[0]),sync[2],sync[1]); s.Y=Mo.win(r); s.reset()
        s.prep(w); tt=(s.sync[2]+np.arange(-Q.GD,NS*L+Q.GD)*(1+s.sync[1]*1e-6))*FS/FB; g=int(.0006*FS)
        cm=np.concatenate([[0],np.cumsum(m)]); i=np.clip(np.round(tt).astype(int),g,len(m)-g-1); frac=(cm[i+g+1]-cm[i-g])/(2*g+1); ok=(tt>g)&(tt<len(m)-g-1)
        s.mask=np.where(ok&(frac>.99),1.,0.); s.ms=s.mask[Q.GD:Q.GD+NS*L].reshape(NS,L)[:,CP:]
        s.y0=s.y0*s.mask; s.ph=np.ones((NS,N),complex); s.Y0=s.Y.copy()
        s.Yt=np.fft.ifft(s.Y,axis=1)*s.ms
    def track(s):
        b=s.Y.copy(); super().track(); nz=np.abs(b)>1e-12; s.ph=s.ph*np.where(nz,s.Y/np.where(nz,b,1),1)
    def chan(s):
        base=np.fft.fft(s.Yt,axis=1)*s.ph; s.Y=base; super().chan()
        for _ in range(2):
            fill=np.fft.ifft(s.H*s.K*np.conj(s.ph),axis=1)*(1-s.ms); s.Y=(np.fft.fft(s.Yt+fill,axis=1))*s.ph; super().chan()
        # le zone riempite non portano energia del segnale ignoto: guadagno medio < 1
        s.keep=s.ms.mean(1,keepdims=True); R=s.Y-s.H*s.K; P=np.mean(np.abs(s.H)**2); s.R=R
        s.n0=max(np.mean(np.abs(R)**2)-P*s.Pu*s.ms.mean()**1,1e-4*P); s.snr=P/s.n0
    def soft(s):
        k=s.keep; nz=s.n0+s.known*s.err; h2=np.abs(s.H)**2; Pu=s.Pu
        G=Pu*np.conj(s.H)/(Pu*h2+nz); mu=np.maximum(np.mean(G*s.H,axis=1,keepdims=True).real,1e-9)*np.maximum(k,1e-3)
        x=Mo.idaft(np.fft.ifft(G*s.R,axis=1)*np.sqrt(N)); tot=np.mean(np.abs(x)**2,axis=1,keepdims=True); tot=.5*tot+.5*tot.mean()*k/np.maximum(k.mean(),1e-3)
        var=np.maximum(tot-Pu*mu**2,tot*1e-3); return x/mu,np.maximum(var/mu**2,1e-9)
    def soft_long(s):
        # come eqlong, ma con maschera: il residuo nei vuoti e' nullo
        x=s.xknown(); Pu=max(1-s.known,1e-3); out=np.empty((NS,N),complex); var=np.empty((NS,1)); y=s.y0.copy(); sn=[]
        for it in range(3):
            mod=np.zeros(len(y),complex); HH=[]
            for k in range(0,NS,Q.SEG):
                a=Q.GD+max(k-Q.WIN,0)*L; b=Q.GD+min(k+Q.SEG+Q.WIN,NS)*L; h,res,err=s.est(y,x,a,b); HH.append((h,err))
                lo=max(a-700,0); hi=min(b+700,len(y)); i0=Q.GD+k*L; i1=i0+Q.SEG*L; mm=np.convolve(x[lo:hi],h)[Q.PRE:Q.PRE+hi-lo]; mod[i0:i1]=mm[i0-lo:i1-lo]
            if it==0:
                from scipy.ndimage import gaussian_filter1d as g1
                q=(s.y0*np.conj(mod))[Q.GD:Q.GD+NS*L].reshape(NS,L).sum(1); ww=(np.abs(mod)**2*s.mask)[Q.GD:Q.GD+NS*L].reshape(NS,L).sum(1); ph=np.unwrap(np.angle(g1(q,2.,mode='nearest')))
                s.y0=s.y0*np.exp(-1j*np.interp(np.arange(len(y)),Q.GD+(np.arange(NS)+.5)*L,ph))
            y=s.y0*s.mask+mod*(1-s.mask)      # riempie i vuoti con la parte nota
        for j,k in enumerate(range(0,NS,Q.SEG)):
            h,err=HH[j]; a=k*L; nf=Q.SEG*L+2*Q.GD; a0=max(a-Q.POST,0); mm=np.convolve(x[a0:a+nf],h)[a-a0+Q.PRE:][:nf]; ma=s.mask[a:a+nf]
            R=(s.y0[a:a+nf]-mm)*ma; P=np.sum(np.abs(h)**2); kp=ma[Q.GD:Q.GD+Q.SEG*L].mean(); n0=max(np.mean(np.abs(R[Q.GD:Q.GD+Q.SEG*L])**2)/max(kp,.01)-P*Pu,1e-4*P)
            H=np.fft.fft(np.concatenate([h,np.zeros(nf-len(h))]))*np.exp(2j*np.pi*Q.PRE*np.fft.fftfreq(nf)); G=Pu*np.conj(H)/(Pu*np.abs(H)**2+n0+s.known*err)
            mu=np.mean(G*H).real; ks=np.maximum(ma[Q.GD:Q.GD+Q.SEG*L].reshape(Q.SEG,L)[:,CP:].mean(1,keepdims=True),1e-3)
            e=Mo.idaft(np.fft.ifft(np.fft.fft(R)*G)[Q.GD:Q.GD+Q.SEG*L].reshape(Q.SEG,L)[:,CP:]); tot=np.mean(np.abs(e)**2,1,keepdims=True); tot=.5*tot+.5*tot.mean()*ks/ks.mean(); g=mu*ks
            out[k:k+Q.SEG]=e/g; var[k:k+Q.SEG]=np.maximum(np.maximum(tot-Pu*g**2,tot*1e-3)/g**2,1e-9); sn.append(P/n0)
        s.Pu=Pu; s.snr=float(np.mean(sn)); return out,var
    def model(s):
        """forma d'onda nota a 12 kHz sull'asse ricostruito"""
        r=np.fft.ifft(s.H*s.K*np.conj(s.ph),axis=1)*np.sqrt(N); r=np.concatenate([r[:,-CP:],r],1).ravel(); up=8; n=len(r); F=np.fft.fft(r); Z=np.zeros(n*up,complex); Z[:n//2]=F[:n//2]; Z[-n//2:]=F[-n//2:]
        z=np.fft.ifft(Z)*up; t=np.arange(len(s.w)); p=(t*FB/FS-s.sync[2])/(1+s.sync[1]*1e-6)*up; from scipy.ndimage import map_coordinates as mc
        q=mc(z.real,[p],order=3,mode='constant')+1j*mc(z.imag,[p],order=3,mode='constant')
        return np.real(q*np.exp(2j*np.pi*(FC+s.sync[0])*t/FS))*np.sqrt(2)
def finer(w,seg,rx,hop=24,W=1500,pen=9.):
    a=rx.model(); nh=len(w)//hop; cen=np.zeros(nh,np.int64)
    for s,e,o in seg: cen[s//hop:(e+hop-1)//hop]=o
    last=seg[-1]; cen[last[1]//hop:]=last[2]; cen[:seg[0][0]//hop]=seg[0][2]
    for k in range(1,nh):
        if cen[k]==0 and cen[k-1]: cen[k]=cen[k-1]
    k=np.sum(a**2)*0; g=1.; act=np.abs(a)>0; py=np.mean(w**2); pa=np.mean(a[np.abs(a)>1e-9]**2); iv=1/max(py-pa,py*.02)
    p=vit_fine(w,a,cen,hop,W,iv,pen); out=[]; k0=0
    for k in range(1,nh+1):
        if k==nh or abs(p[k]-p[k-1])>2:
            # la mappa lenta (+-1 campione) resta nel clock: spezza anche su derive accumulate
            out.append((k0*hop,k*hop,int(p[k0]))); k0=k
        elif abs(p[k]-p[k0])>=3: out.append((k0*hop,k*hop,int(p[k0]))); k0=k
    return out
def decode_once(r):
    """decodifica a strati con un ricevitore gia' pronto"""
    M2.setp(r.j); r.reset(); got=b''; alive=True; mode='corto'; log=[]
    for l,b in enumerate(Mo.SIZES):
        k=(b+4)*8; pi,pm,sg=Mo.perms(l,k); ok=False
        for md in (['corto','lungo'] if mode=='corto' else ['lungo','corto']):
            try:
                if md=='corto': r.track(); r.chan(); x,v=r.soft()
                else: x,v=r.soft_long()
            except (ValueError,np.linalg.LinAlgError): continue
            oth=max(r.Pu-Mo.A_L[l],0); q=np.empty(M); q[::2]=x.real.ravel(); q[1::2]=x.imag.ravel(); D=q*np.repeat((2*np.sqrt(Mo.A_L[l]/2)/((v+oth)/2)*np.ones((1,N))).ravel(),2)
            h,_=Mo.fec_dec((D*sg)[pm],l,b); bits=h^Mo.scr(l,k); raw=np.packbits(bits).tobytes()
            if Mo.crc_chk(raw,b,l): ok=True; mode=md; break
        if not ok: alive=False; break
        log.append(mode); got+=raw[:b]; r.add(Mo.layer_syms(bits,l),Mo.A_L[l])
    return got,alive,mode,log
def finish(r,got,alive,mode):
    if M2.CUR in M2.MSGP: Mo.RX_MSG=(M2.CUR,got,Mo.RX_DOM); return None
    tlm,img=Mo.split(got); Mo.RX_TLM_DATA=tlm; st=S.decode(np.frombuffer(img,np.uint8)); rec,v=S.recon(st); import alf; rec=alf.coef(rec,st)
    if alive:
        idx,ow,g=Mo.an_alloc(v); pm=np.random.default_rng(77).permutation(M); k=len(idx)
        if mode=='lungo': x,vv=r.soft_long()
        else: r.chan(); x,vv=r.soft()
        q=np.empty(M); q[::2]=x.real.ravel(); q[1::2]=x.imag.ravel(); vd=np.repeat((vv*np.ones((1,N))).ravel(),2)/2; amp=np.sqrt(Mo.A_AN/2)*g
        rec=rec.copy(); rec[idx]+=np.bincount(ow,amp*q[pm]/vd[pm],k)/(np.bincount(ow,amp**2/vd[pm],k)+1/v[idx])
    Q.receive.last=rec
    return S.synth(rec)
def receive(w,iters=5,verbose=False,B=None):
    if B is None:          # blocchi corti: buchi fitti; lunghi: buchi radi con segnale debole
        R=[]
        for b in(90,360):
            a=receive(w,iters,verbose,b); R.append(a)
            if a[2]: break
        return max(R,key=lambda a:a[1]+a[2])
    v,f,p,nb=coarse(w,B,4. if B<200 else 6.); seg=segs_from_path(p,B,len(w)); best=None; info=dict(B=B,score=v,f=f,salti0=len(seg)-1); prev=-1
    y,m,seg=rebuild(w,seg); r=RxG(y,m)
    for it in range(iters):
        got,alive,mode,log=decode_once(r)
        if it==0 and not got:      # profilo/aggancio sbagliati sull'audio ricomposto: aggancio globale
            try:
                import gacq; g=gacq.gacq_fast(y,tuple(M2.PROFS),threads=Q.TH); j=max(g,key=lambda k:g[k][0]); M2.setp(j)
                r2=RxG(y,m,(g[j][1],g[j][2],g[j][3]),j); sy=r2.coherent(y); r2=RxG(y,m,sy,j); got2,al2,mo2,lg2=decode_once(r2)
                if verbose: print('  globale: profilo',j,'sync',np.round(sy,2),'byte',len(got2),flush=True)
                if len(got2)>len(got): r,got,alive,mode,log=r2,got2,al2,mo2,lg2
            except Exception as e:
                if verbose: print('  globale fallito',repr(e)[:150],flush=True)
        if verbose: print('  iter',it,'segmenti',len(seg),'persi ms',round(sum(max(seg[i+1][0]+seg[i+1][2]-seg[i][1]-seg[i][2],0) for i in range(len(seg)-1))/12),'byte',len(got),'prof',r.j,'sync',np.round(r.sync,2),'snr %.1f'%(10*np.log10(r.snr)),log,flush=True)
        if best is None or len(got)+alive>best[0]: best=(len(got)+alive,got,alive,mode,r,seg)
        if alive or (it>1 and len(got)<=prev) or (it==1 and not got): break
        prev=len(got)
        if not hasattr(r,'H'): break
        # un giro di canale col riferimento piu' completo, poi nuovo allineamento fine
        r.chan(); seg=finer(w,seg,r); sync,j=r.sync,r.j; y,m,s2=rebuild(w,seg); sh=s2[0][2]-seg[0][2]; seg=s2
        r=RxG(y,m,(sync[0],sync[1],sync[2]+sh*FB/FS),j)
    n,got,alive,mode,r,seg=best; info.update(byte=len(got),alive=alive,segmenti=len(seg))
    return (finish(r,got,alive,mode) if got else None),len(got),alive,r,info
def steps(w,fc=None,span=4.,thr=12):
    """gradini di tempo persistenti nel pilota (finestre di 2 s). Ritorna (gradini, qualita' della traccia)."""
    import scipy.fft as sf
    z0=Mo.to_bb(w); P=PER*L*2; ref=np.zeros(P,complex); ref[::2]=np.concatenate([PT[:,-CP:],PT],1).ravel()
    fl=[fc] if fc is not None else [None]
    if fc is None:
        v,f,p,nb=coarse(w,360,6.); fl=list(np.arange(f-span,f+span+1e-9,.25))
    elif span: fl=list(np.arange(fc-1,fc+1+1e-9,.25))
    best=(-1,0)
    for f in fl:
        z=Mo.mf(z0,f)[::2]; nf=sf.next_fast_len(len(z)+P); C=np.abs(sf.ifft(sf.fft(z,nf)*np.conj(sf.fft(ref,nf))))[:len(z)]**2
        nb=len(C)//P-1
        if nb<4: return 0,0.
        lag=[];q=[]
        for k in range(nb):
            g=C[k*P:(k+1)*P]+C[(k+1)*P:(k+2)*P]; j=int(g.argmax()); lag.append(j); q.append(g[j]/np.median(g))
        lag=np.array(lag); q=np.array(q); d=(np.diff(lag)+P//2)%P-P//2; med=np.median(d); ok=(q[1:]>8)&(q[:-1]>8); dev=np.abs(d-med)
        sg=[d[k]-med for k in range(len(d)) if ok[k] and dev[k]>thr and (k+1>=len(d) or dev[k+1]<=thr)]
        npos=sum(1 for x in sg if x>0); nneg=len(sg)-npos; maj=max(npos,nneg)
        st=maj if (maj>=3 and maj>=.7*len(sg)) else 0     # le perdite spostano il tempo in un solo verso; il multipath va avanti e indietro
        qq=float(np.median(q))
        if qq>best[1]: best=(st,qq)
    return best
import os as _os
WIDE=float(_os.environ.get('PGD_WIDE','400'))     # ricerca larga di frequenza (Hz); 0 = spenta
def recenter(w):
    """radio starata oltre +-60 Hz: ricerca larga sul solo pilota (~5 s), poi spostamento in frequenza dell'audio"""
    recenter.last=0.
    if WIDE<=0 or len(w)<20*FS: return w
    import iq
    from scipy.signal import resample_poly
    n=len(w); t=np.arange(n)/FS; W=np.fft.fft(w); fq=np.fft.fftfreq(n)
    z=np.fft.ifft(np.where(fq>0,2*W,0))*np.exp(-2j*np.pi*FC*t)
    try: v,ff,_,_=iq.search(resample_poly(z,2,1),fmax=WIDE)
    except Exception: return w
    f=float(ff(np.array([n/FS/2]))[0])
    if v<7 or abs(f)<40: return w
    recenter.last=f; return np.real(np.fft.ifft(np.where(fq>0,2*W,0))*np.exp(-2j*np.pi*f*t))
recenter.last=0.
def receive_auto(ws):
    """normale; se incompleta prova la modalita' buchi SOLO se il pilota mostra gradini di tempo (>=3)"""
    snap=lambda:(Mo.RX_MSG,Mo.RX_TLM_DATA,Mo.RX_TLM,Mo.RX_TLM_OK)
    ws=[Mo.denotch(Mo.blank(w)[0])[0] for w in ws]; sh=[]   # impulsi azzerati, toni tolti
    for i,w in enumerate(ws): ws[i]=recenter(w); sh.append(recenter.last)   # radio starata: audio ricentrato
    receive_auto.shifts=sh
    im,n,al,rx,log=Q.receive(ws)
    if al: return im,n,al,rx,log,None
    best=(im,n,al,rx,log,None); bs=snap()
    for w,r in zip(ws,rx if len(rx)==len(ws) else [None]*len(ws)):
        try: st,qq=steps(w,(r.sync[0] if (r is not None and n>0) else None))
        except Exception: st,qq=3,0.
        receive_auto.steps=(st,qq)
        if st<3: continue
        Mo.RX_MSG=None; Mo.RX_TLM_DATA=None; o,n2,a2,r,i=receive(w)
        if n2+a2>best[1]+best[2]: best=(o,n2,a2,[r],['buchi'],i); bs=snap()
    Mo.RX_MSG,Mo.RX_TLM_DATA,Mo.RX_TLM,Mo.RX_TLM_OK=bs
    return best
