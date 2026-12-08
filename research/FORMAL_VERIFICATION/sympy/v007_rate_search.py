"""V007 (iter. 9 fase 2) — ricerca a griglia della velocita' del Doppler. Controlli simbolici e numerici delle affermazioni
dimostrate in Lean (Pgdproofs/DopplerRate.lean) e prova avversaria su fasi casuali."""
import sympy as sp, numpy as np
ok=lambda name,cond: print(('OK      ' if cond else 'FALLITO ')+name)
t,T,d=sp.symbols('t T delta',positive=True)
ok('V007d media di (2 pi delta t)^2 su [-T/2,T/2] = pi^2 delta^2 T^2/3',sp.simplify(sp.integrate((2*sp.pi*d*t)**2,(t,-T/2,T/2))/T-sp.pi**2*d**2*T**2/3)==0)
x=sp.symbols('x',nonnegative=True); V=sp.symbols('V',real=True)
ok('V007a passo algebrico x^2 - (2x-1) = (x-1)^2',sp.expand(x**2-(2*x-1)-(x-1)**2)==0)
# V007a: falsificazione su fasi casuali (anche grandi, anche non centrate)
rng=np.random.default_rng(7); bad=0
for _ in range(20000):
    n=rng.integers(1,200); s=10**rng.uniform(-3,1); ph=rng.normal(rng.uniform(-5,5),s,n); c=rng.uniform(-5,5) if rng.random()<.5 else ph.mean()
    m=abs(np.exp(1j*ph).mean()); Vc=np.mean((ph-c)**2)
    if m< 1-Vc/2-1e-12 or m**2<1-Vc-1e-12: bad+=1
ok(f'V007a nessun controesempio su 20000 insiemi di fasi casuali (violazioni: {bad})',bad==0)
# V007b: copertura della griglia
bad=0
for _ in range(20000):
    D=10**rng.uniform(-4,0); rc=rng.uniform(-1,1); M=int(rng.integers(0,50)); r=rc+rng.uniform(-M*D,M*D); m=round((r-rc)/D)
    if abs(r-(rc+m*D))>D/2+1e-12 or abs(m)>M: bad+=1
ok(f'V007b griglia: punto entro D/2 e indice in [-M,M] (violazioni: {bad})',bad==0)
# V007e numeri del progetto
ce=1-np.pi**2*(0.005*30)**2*3**2/3; fe=1-np.pi**2*(0.001*30)**2*10**2/3
print(f'   blocco peggiore: griglia grossa 1-Var = {ce:.4f} ({10*np.log10(ce):.2f} dB), fine {fe:.4f} ({10*np.log10(fe):.2f} dB)')
ok('V007e grossa >= 1/3 e fine >= 0,7',ce>=1/3 and fe>=.7)
# media sui blocchi (t_k uniforme su [-30,30]): 1 - pi^2 eps^2 Ttot^2 Tb^2 / 36
for nm,eps,Tb in(('grossa',.005,3.),('fine',.001,10.)): print(f'   media sui blocchi {nm}: 1-Var = {1-np.pi**2*eps**2*60**2*Tb**2/36:.3f}')
