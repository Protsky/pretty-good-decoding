"""V010: controlli di JointSeparate.lean (C1 separato/congiunto, H26 costo per bit)."""
import sympy as sp, numpy as np
out=[]; rng=np.random.default_rng(10)
# V010a: max della somma <= somma dei massimi
bad=0
for _ in range(20000):
    K=rng.integers(1,9); M=rng.integers(1,50); X=rng.normal(size=(K,M))
    if X.sum(0).max()>X.max(1).sum()+1e-12: bad+=1
out.append(f"V010a 20000 tabelle casuali: violazioni {bad}")
# V010a quantitativo: eccesso del rumore (gaussiane) separato vs congiunto
M=2000; 
for K in (1,4,16,64):
    X=rng.normal(size=(200,K,M)); sep=X.max(2).sum(1).mean(); joi=X.sum(1).max(1).mean()
    out.append(f"  K={K:2d} M={M}: E[somma dei max]={sep:7.2f}  E[max della somma]={joi:6.2f}  rapporto={sep/joi:5.2f}  sqrtK={np.sqrt(K):.2f}")
# V010b
K,u=sp.symbols('K u',positive=True)
out.append(f"V010b rapporto = {sp.simplify((K*u)/(sp.sqrt(K)*u))}; soluzioni K*u=sqrt(K)*u per K>0: {sp.solve(sp.Eq(K,sp.sqrt(K)),K)}")
# V010c: Monte Carlo con gaussiane standard (sub-gaussiane, sigma=1)
for Mc,eps in ((100,.1),(10000,.01)):
    thr=np.sqrt(2*np.log(Mc/eps)); X=rng.normal(size=(2000,Mc)); pr=np.mean(X.max(1)>=thr)
    out.append(f"V010c M={Mc} eps={eps}: soglia {thr:.3f}, P(max>=soglia) misurata {pr:.4f} <= {eps}: {pr<=eps}")
# V010d
Ms,J,c,B=sp.symbols('M J c B',positive=True)
L=lambda j: sp.log(Ms)+sp.log(j)+c
out.append(f"V010d 1+logJ/logM - L(J)/L(1) = {sp.simplify(1+sp.log(J)/sp.log(Ms)-L(J)/L(1))}  (>=0 per c>=0)")
bad=0
for _ in range(100000):
    m=10**rng.uniform(.01,12); j=10**rng.uniform(0,6); cc=rng.uniform(0,30)
    if (np.log(m)+np.log(j)+cc)/(np.log(m)+cc) > 1+np.log(j)/np.log(m)+1e-12: bad+=1
out.append(f"V010d 100000 casi: violazioni {bad}")
out.append(f"V010d log(2^B) - B log 2 = {sp.simplify(sp.expand_log(sp.log(2**B),force=True)-B*sp.log(2))}")
for Mv in (1e6,1e10):
    out.append(f"  M={Mv:.0e}: costo relativo per bit log2/logM = {np.log(2)/np.log(Mv):.4f} (in dB sulla soglia lineare in L: {10*np.log10(1+np.log(2)/np.log(Mv)):.3f} dB)")
open('sympy/v010_output.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
