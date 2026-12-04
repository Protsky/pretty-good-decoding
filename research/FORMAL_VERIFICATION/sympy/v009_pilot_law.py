"""V009: controlli della legge del pilota ottimo (PilotLaw.lean, congettura C2).
Modello: S_req(p,K) = max(a/(p sqrt K), b/((1-p) K)); p* = a sqrt K/(a sqrt K + b); S* = (a sqrt K + b)/K."""
import sympy as sp, numpy as np
a,b,K,p=sp.symbols('a b K p',positive=True); r=sp.sqrt(K); out=[]
ps=a*r/(a*r+b); Ss=(a*r+b)/K
out.append(f"V009a a p*: a/(p*sqrtK)-S* = {sp.simplify(a/(ps*r)-Ss)}, b/((1-p*)K)-S* = {sp.simplify(b/((1-ps)*K)-Ss)}")
out.append(f"V009b dp*/dK = {sp.simplify(sp.diff(ps,K))} (>0)")
ratio=sp.simplify(Ss.subs(K,2*K)/Ss)
out.append(f"V009c S*(2K)/S*(K) = {ratio}; limite K->oo: {sp.limit(ratio,K,sp.oo)} ; K->0+: {sp.limit(ratio,K,0,'+')}")
rng=np.random.default_rng(9); bad=0; badc=0
for _ in range(100000):
    A,B,KK=10**rng.uniform(-3,3,3); P=rng.uniform(1e-6,1-1e-6)
    S=max(A/(P*np.sqrt(KK)),B/((1-P)*KK)); St=(A*np.sqrt(KK)+B)/KK
    if S<St*(1-1e-12): bad+=1
    R=((A*np.sqrt(2*KK)+B)/(2*KK))/St
    if not (0.5-1e-12<=R<=1/np.sqrt(2)+1e-12): badc+=1
out.append(f"V009a S_req >= S* su 100000 casi casuali: violazioni {bad}")
out.append(f"V009c 1/2 <= rapporto <= 1/sqrt2 su 100000 casi: violazioni {badc}")
out.append("Curva normalizzata a=b=1: K, p*, S* [dB], guadagno per raddoppio [dB]")
prev=None
for k in (1,2,4,8,16,32,64):
    pk=np.sqrt(k)/(np.sqrt(k)+1); sk=10*np.log10((np.sqrt(k)+1)/k)
    out.append(f"  K={k:3d}  p*={pk:.3f}  S*={sk:7.2f} dB" + ("" if prev is None else f"  raddoppio {sk-prev:6.2f} dB")); prev=sk
open('sympy/v009_output.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
