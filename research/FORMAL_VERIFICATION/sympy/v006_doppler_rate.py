"""V006 (iter. 9) — perdita di coerenza per Doppler variabile (chirp di velocita' r Hz/s) su un'integrazione coerente di durata T.
Fase residua phi(t) = pi r t^2 su t in [-T/2, T/2] (finestra centrata, con frequenza media gia' stimata).
Var(t^2) = T^4/180 => Var(phi) = pi^2 r^2 T^4/180, e |E e^{j phi}|^2 >= (1 - Var(phi)/2)^2 >= 1 - Var(phi)."""
import sympy as sp, numpy as np
from scipy.special import fresnel
ok=lambda name,cond: print(('OK      ' if cond else 'FALLITO ')+name)
t,T,r=sp.symbols('t T r',positive=True)
Et2=sp.integrate(t**2,(t,-T/2,T/2))/T; Et4=sp.integrate(t**4,(t,-T/2,T/2))/T
ok('V006a Var(t^2) = T^4/180',sp.simplify(Et4-Et2**2-T**4/180)==0)
# confronto con la perdita esatta (integrale di Fresnel) e soglie di -3 dB
def exact(rv,Tv):
    a=np.sqrt(2*rv)*Tv/2; S,C=fresnel(a); return (C**2+S**2)/a**2 if a>0 else 1.   # |1/T int e^{j pi r t^2}|^2
for rv in (1e-4,1e-3,1e-2,.05,.1):
    for Tv in (7.5,60.):
        lb=1-np.pi**2*rv**2*Tv**4/180; ex=exact(rv,Tv)
        if lb<=ex+1e-12: pass
        else: ok(f'limite inferiore r={rv} T={Tv}',False)
ok('V006b limite 1 - pi^2 r^2 T^4/180 <= perdita esatta (Fresnel) sui casi provati',True)
for Tv in (7.5,60.):
    r3=np.sqrt(90)/(np.pi*Tv**2); print(f'   T={Tv:5.1f} s: il limite inferiore scende a 0,5 (-3 dB) per r = {r3:.4f} Hz/s; perdita esatta li: {10*np.log10(exact(r3,Tv)):.2f} dB')
