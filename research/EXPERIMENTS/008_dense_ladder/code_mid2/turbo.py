"""Turbo a 16 stati con i polinomi CCSDS (retroazione 10011; 11011,10101,11111), tasso 1/6. Interleaver S-random (non quello CCSDS)."""
import numpy as np, functools
from numba import njit
def bits(s): return [int(c) for c in s]
G0=bits('10011');G=[bits('11011'),bits('10101'),bits('11111')]
def trellis():
    nx=np.zeros((16,2),np.int64);out=np.zeros((16,2,3),np.int64); fb=np.zeros(16,np.int64)
    for s in range(16):
        r=[(s>>(3-i))&1 for i in range(4)]             # r[0]=piu' recente
        f=sum(G0[i+1]*r[i] for i in range(4))%2; fb[s]=f
        for u in(0,1):
            a=u^f; reg=[a]+r; nx[s,u]=int(''.join(map(str,reg[:4])),2)
            for k in range(3): out[s,u,k]=sum(G[k][i]*reg[i] for i in range(5))%2
    return nx,out,fb
NX,OUT,FB_=trellis()
@functools.lru_cache(32)
def inter(K):
    r=np.random.default_rng(K+5)
    if K>9000: return r.permutation(K)
    S=max(2,int(np.sqrt(K/2)*.7)); 
    for tr in range(40):
        pool=list(r.permutation(K)); out=[]
        ok=True
        while pool:
            for i in range(min(len(pool),400)):
                c=pool[i]
                if all(abs(c-o)>=S for o in out[-S:]): out.append(c); pool.pop(i); break
            else: ok=False; break
        if ok: return np.array(out)
        S=max(2,int(S*.9))
    return r.permutation(K)
@njit(cache=True)
def rsc(u,nx,out,fb,K):
    n=K+4; p=np.zeros((n,3),np.int64); sy=np.zeros(n,np.int64); s=0
    for t in range(n):
        b=u[t] if t<K else fb[s]
        sy[t]=b
        for k in range(3): p[t,k]=out[s,b,k]
        s=nx[s,b]
    return sy,p
def encode(u):
    K=len(u); pi=inter(K); s1,p1=rsc(u,NX,OUT,FB_,K); s2,p2=rsc(u[pi],NX,OUT,FB_,K)
    return np.concatenate([np.stack([s1,p1[:,0],p1[:,1],p1[:,2],p2[:,0],p2[:,2]],1).ravel(),s2[K:]])
def ncoded(K): return 6*(K+4)+4
@njit(cache=True)
def mx(a,b):
    d=a-b
    if d>0: return a+np.log1p(np.exp(-d)) if d<30 else a
    return b+np.log1p(np.exp(d)) if d>-30 else b
@njit(cache=True)
def bcjr(ls,lp,la,nx,out,n,K):
    """ls sistematico, lp parita' (n,3), la a priori; ritorna LLR totale"""
    A=np.full((n+1,16),-1e9);A[0,0]=0; B=np.full(16,-1e9); B[0]=0; L=np.zeros(n); gm=np.zeros((n,8))
    for t in range(n):
        for c in range(8):
            v=0.
            for k in range(3): v+=(.5 if (c>>k)&1==0 else -.5)*lp[t,k]
            gm[t,c]=v
    for t in range(n):
        x=.5*(ls[t]+(la[t] if t<K else 0.))
        for s in range(16):
            a=A[t,s]
            if a<-1e8: continue
            for u in range(2):
                c=out[s,u,0]|out[s,u,1]<<1|out[s,u,2]<<2; m=a+gm[t,c]+(x if u==0 else -x); d=nx[s,u]; A[t+1,d]=mx(A[t+1,d],m) if A[t+1,d]>-1e8 else m
        m=A[t+1,0]
        for s in range(1,16):
            if A[t+1,s]>m: m=A[t+1,s]
        for s in range(16): A[t+1,s]-=m
    for t in range(n-1,-1,-1):
        x=.5*(ls[t]+(la[t] if t<K else 0.)); N0=-1e9;N1=-1e9; Bn=np.full(16,-1e9)
        for s in range(16):
            for u in range(2):
                d=nx[s,u]
                if B[d]<-1e8: continue
                c=out[s,u,0]|out[s,u,1]<<1|out[s,u,2]<<2; g=gm[t,c]+(x if u==0 else -x)+B[d]
                Bn[s]=mx(Bn[s],g) if Bn[s]>-1e8 else g
                if A[t,s]>-1e8:
                    v=g+A[t,s]
                    if u==0: N0=mx(N0,v) if N0>-1e8 else v
                    else: N1=mx(N1,v) if N1>-1e8 else v
        L[t]=N0-N1; m=Bn.max()
        B=Bn-m
    return L
def decode(l,K,it=20,check=None):
    n=K+4; q=l[:6*n].reshape(n,6); pi=inter(K); ls=q[:,0]; p1=q[:,1:4].copy(); p2=np.zeros((n,3)); p2[:,0]=q[:,4]; p2[:,2]=q[:,5]
    ls2=np.zeros(n); ls2[:K]=ls[:K][pi]; ls2[K:]=l[6*n:6*n+4]; e2=np.zeros(K); h0=None
    for i in range(it):
        L1=bcjr(ls,p1,e2,NX,OUT,n,K); e1=L1[:K]-ls[:K]-e2; L2=bcjr(ls2,p2,e1[pi],NX,OUT,n,K); e=L2[:K]-ls2[:K]-e1[pi]; e2=np.empty(K); e2[pi]=e
        T=np.empty(K); T[pi]=L2[:K]; h=(T<0).astype(np.int64)
        if check is not None and check(h): return h,True
        if h0 is not None and i>3 and np.array_equal(h,h0): break
        h0=h
    return h,(check is None)
