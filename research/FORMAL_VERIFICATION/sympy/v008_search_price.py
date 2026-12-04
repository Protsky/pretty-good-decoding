"""V008: controlli numerici/simbolici dei teoremi di SearchPrice.lean (T1, prezzo della ricerca)."""
import sympy as sp, numpy as np
d=sp.symbols('delta',nonnegative=True); out=[]
f=d-sp.log(1+d); g=d**2/(2*(1+d))
# V008b: g(0)=f(0)=0 e (f-g)' = d^2/(2(1+d)^2) >= 0
der=sp.simplify(sp.diff(f-g,d)-d**2/(2*(1+d)**2)); out.append(f"V008b derivata (f-g)' - d^2/(2(1+d)^2) = {der}")
xs=np.linspace(1e-6,50,200000); fx=xs-np.log1p(xs); gx=xs**2/(2*(1+xs))
out.append(f"V008b griglia [1e-6,50]: min f = {fx.min():.3e} (>0), violazioni f<g: {int(np.sum(fx<gx-1e-15))}")
# V008c: M e^{-nf} <= eps  <=>  nf >= log M + log(1/eps)
rng=np.random.default_rng(8); bad=0
for _ in range(100000):
    M=10**rng.uniform(0,12); e=10**rng.uniform(-9,-.1); nf=rng.uniform(0,60)
    if (M*np.exp(-nf)<=e) != (nf>=np.log(M)+np.log(1/e)-1e-12) and abs(nf-np.log(M)-np.log(1/e))>1e-9: bad+=1
out.append(f"V008c equivalenza su 100000 casi casuali: violazioni {bad}")
# V008d
c,nb,K=sp.symbols('c nb K',positive=True); lmin=c*sp.sqrt(nb)/sp.sqrt(K)
out.append(f"V008d lmin*K - c*sqrt(nb*K) = {sp.simplify(lmin*K-c*sp.sqrt(nb*K))}; lmin(2K)/lmin(K) = {sp.simplify(lmin.subs(K,2*K)/lmin)}; in dB {float(10*sp.log(sp.sqrt(2),10)):.3f}")
# V008e
s,T,dd=sp.symbols('s T d',real=True)
out.append(f"V008e varianza a d=s/2: {sp.simplify((sp.pi**2*dd**2*T**2/3).subs(dd,s/2))}")
v=1-np.pi**2*0.06**2*(59.7/6)**2/12; out.append(f"V008e progetto s=0,06 Hz T=9,95 s: 1-pi^2 s^2 T^2/12 = {v:.4f} (>=0,7: {v>=0.7})")
# confronto con la media vera della perdita sinc^2 per scarto uniforme (teoria.py: -0,42 dB)
u=np.random.default_rng(1).uniform(-.03,.03,200000); out.append(f"V008e caso peggiore sinc^2(0,03*9,95) = {np.sinc(.03*59.7/6)**2:.4f} >= limite {v:.4f}: {np.sinc(.03*59.7/6)**2>=v}")
open('sympy/v008_output.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
