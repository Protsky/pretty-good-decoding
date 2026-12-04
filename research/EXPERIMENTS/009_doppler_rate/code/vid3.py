"""Video v3: DCT temporale su 32 fotogrammi 128x128, componenti piu' lente in mosaico sulla tela del codec."""
import numpy as np, source as S, alf
from scipy.fft import dct, idct
T=32; Z=128
def tiles(K,Z=128): return [(r,c) for r in range(0,256,Z) for c in range(0,256,Z)][:K]
def dn(v,f): return v.reshape(v.shape[0],v.shape[1]//f,f,v.shape[2]//f,f,3).mean((2,4)) if f>1 else v
def up(v,f):
    if f==1: return v
    from scipy.ndimage import zoom
    return zoom(v,(1,f,f,1),order=1,mode='nearest')
def to_canvas(v,K=4):
    d=dct(v.astype(float),axis=0,norm='ortho'); cv=np.zeros((256,256,3))
    for k,(r,c) in enumerate(tiles(K)): cv[r:r+Z,c:c+Z]=d[k]/np.sqrt(T)+(128 if k==0 else 0)*0+ (128*(1-np.sqrt(T)/np.sqrt(T)) if k==0 else 0)
    return cv
def analyze(v,K=4,f=1):
    z=Z//f; d=dct(dn(v.astype(float)-128,f),axis=0,norm='ortho')/np.sqrt(T); cv=np.zeros((256,256,3))
    for k,(r,c) in enumerate(tiles(K,z)): cv[r:r+z,c:c+z]=d[k]
    # la tela e' gia' centrata: S.analyze sottrae 128 dopo rgb2ycc -> compensa
    return S.analyze(cv+128)
def synth_canvas(cf):
    n=S.SZ*S.SZ; p=[S.idwt(cf[k*n:(k+1)*n].reshape(S.SZ,S.SZ),S.LEV)/S.KC[k] for k in range(3)]
    y=p[0]+128; r=y+p[2]/.713; b=y+p[1]/.564; g=(y-.299*r-.114*b)/.587; return np.stack([r,g,b],-1)-128
def synth(cf,K=4,f=1):
    z=Z//f; cv=synth_canvas(cf); d=np.zeros((T,z,z,3))
    for k,(r,c) in enumerate(tiles(K,z)): d[k]=cv[r:r+z,c:c+z]
    return np.clip(up(idct(d*np.sqrt(T),axis=0,norm='ortho'),f)+128,0,255)
def psnr(a,b): return 10*np.log10(255**2/np.mean((a.astype(float)-b)**2))
