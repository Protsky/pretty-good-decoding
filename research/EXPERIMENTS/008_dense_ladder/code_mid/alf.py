"""Filtro finale addestrato (solo ricevitore): classi attivita' x direzione x passo; differenze lineari e limitate."""
import numpy as np, source as S, os
OFFS=[(0,1),(1,0),(1,1),(1,-1),(0,2),(2,0),(0,3),(3,0),(1,2),(2,1),(1,-2),(2,-1)]; NFT=2*len(OFFS)
def stepof(st): # passo effettivo medio (log2) dei coefficienti di luminanza
    n=S.SZ**2; return S.Q0*2.0**float(np.mean(st[1][:n]))
def planes(rec):
    n=S.SZ**2; return [S.idwt(rec[k*n:(k+1)*n].reshape(S.SZ,S.SZ),S.LEV) for k in range(3)]
def feats(x,step):
    p=np.pad(x,3,mode='symmetric'); n=S.SZ; F=[]; c=.6*step
    for dy,dx in OFFS:
        a=p[3+dy:3+dy+n,3+dx:3+dx+n]-x; b=p[3-dy:3-dy+n,3-dx:3-dx+n]-x; F+=[a+b,np.clip(a,-c,c)+np.clip(b,-c,c)]
    gx=np.abs(p[3:3+n,4:4+n]+p[3:3+n,2:2+n]-2*x); gy=np.abs(p[4:4+n,3:3+n]+p[2:2+n,3:3+n]-2*x)
    from scipy.ndimage import uniform_filter
    gx=uniform_filter(gx,5); gy=uniform_filter(gy,5); act=np.digitize((gx+gy)/step,[.05,.15,.35,.8,1.6]); d=np.where(gx>1.6*gy,1,np.where(gy>1.6*gx,2,0)); return np.stack(F,-1),act*3+d
SB=np.array([6,12,24,48,96])
def sc(step): return int(np.digitize(step,SB))
NC=18
def apply(rec,st,W=None):
    W=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'alf.npz'))['W'] if W is None else W; step=stepof(st); s=sc(step); out=[]
    for k,x in enumerate(planes(rec)):
        F,c=feats(x,step); out.append(x+np.einsum('ijk,ijk->ij',F,W[s,min(k,1)][c]))
    return S.ycc2rgb(*[o/S.KC[k] for k,o in enumerate(out)])
def coef(rec,st):
    W=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'alf.npz'))['W']; step=stepof(st); s=sc(step); out=[]
    for k,x in enumerate(planes(rec)):
        F,c=feats(x,step); out.append(S.dwt(x+np.einsum('ijk,ijk->ij',F,W[s,min(k,1)][c]),S.LEV).ravel())
    return np.concatenate(out)
