"""V013: numeri del progetto per il valore dei tempi noti (Lean: Pgdproofs/UncertaintyValue.lean).
lam*(n,L) = (2L + sqrt(4L^2 + 8nL))/n, L = log(2MJ/eps). M = 2001 freq x 11 ppm x Md ritardi, J = 18, eps = 0,1, n = 6K.
Guadagno in dB passando da Md = 20000 a md = 200 ritardi (tempi noti dalle effemeridi)."""
import sympy as sp, numpy as np
n,L,lam=sp.symbols('n L lam',positive=True)
ls=(2*L+sp.sqrt(4*L**2+8*n*L))/n
print('radice verificata (n*ls^2 - 8(1+ls/2)L == 0):',sp.simplify(sp.expand(n*ls**2-8*(1+ls/2)*L))==0)
def lstar(n,L): return (2*L+np.sqrt(4*L**2+8*n*L))/n
J=18; eps=.1
for Md,md in ((20000,200),(20000,20)):
    for K in (1,8,64):
        nn=6*K; M=2001*11*Md; Lb=np.log(2*M*J/eps); La=np.log(2*2001*11*md*J/eps)
        r=lstar(nn,La)/lstar(nn,Lb); lo,hi=La/Lb,np.sqrt(La/Lb); assert lo-1e-12<=r<=hi+1e-12<1+1e-12
        print(f'ritardi {Md}->{md}  K={K:2d} n={nn:3d}  L={Lb:5.2f}->{La:5.2f}  lam* {lstar(nn,Lb):.3f}->{lstar(nn,La):.3f}  '
              f'guadagno {-10*np.log10(r):.2f} dB  (limiti Lean: {-10*np.log10(hi):.2f} .. {-10*np.log10(lo):.2f} dB)')
rng=np.random.default_rng(13); viol=0
for _ in range(100000):
    nn=rng.uniform(1,500); Lb=rng.uniform(.01,100); La=Lb*rng.uniform(.001,.999); r=lstar(nn,La)/lstar(nn,Lb)
    viol+=not(La/Lb-1e-12<=r<=np.sqrt(La/Lb)+1e-12)
print('violazioni della forchetta L\'/L <= rapporto <= sqrt(L\'/L) su 100000 casi casuali:',viol)
