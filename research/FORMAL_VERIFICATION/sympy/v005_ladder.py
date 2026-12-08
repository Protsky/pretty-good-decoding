"""V005 (iter. 8) — perdita da granularita' della scala di profili, regime lineare (byte proporzionali alla potenza).
SNR vero = gradino + u, u uniforme in [0, D) dB; byte ottenuti / byte possibili = 10^(-u/10) = exp(-a u), a = ln10/10.
Frazione media = (1/D) int_0^D exp(-a u) du = (1 - exp(-a D))/(a D), compresa fra il caso peggiore exp(-a D) e 1."""
import sympy as sp, numpy as np
ok=lambda name,cond: print(('OK      ' if cond else 'FALLITO ')+name)
a,D,u,x=sp.symbols('a D u x',positive=True)
mean=sp.integrate(sp.exp(-a*u),(u,0,D))/D
ok('V005a media = (1-exp(-aD))/(aD)',sp.simplify(mean-(1-sp.exp(-a*D))/(a*D))==0)
f=(1-sp.exp(-x))/x
ok('V005b limite per D->0 = 1',sp.limit(f,x,0)==1)
# limiti: exp(-x) < f(x) < 1 per x>0  <=>  x exp(-x) < 1-exp(-x) < x ; verifica numerica fitta + derivata del tramite
xs=np.linspace(1e-6,50,200001); fv=(1-np.exp(-xs))/xs
ok('V005c exp(-x) < media < 1 (numerico su x in (0,50])',bool(np.all(fv<1) and np.all(fv>np.exp(-xs))))
ok('V005d media decrescente in D (derivata < 0, numerico)',bool(np.all(np.diff(fv)<0)))
k=sp.log(10)/10
for d in (5,2.5,1,.5): print(f'   passo {d:4} dB: frazione media {float(((1-sp.exp(-k*d))/(k*d))):.3f}, peggiore {10**(-d/10):.3f}')
