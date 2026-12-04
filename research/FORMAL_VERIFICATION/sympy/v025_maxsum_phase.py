"""V025 (S1b): diagramma di fase del test somma-dei-massimi. Lean: Pgdproofs/MaxSumPhaseAlg.lean (ALG, a-d) e
Pgdproofs/MaxSumPhaseProb.lean (PROB, e). Unita': soglie mu^2/(2 ln M), K = M^alpha.
rho_SM = (1 - sqrt(alpha/2))^2, rho_mid = (1 - alpha)/2, rho_opt = (sqrt(1+alpha) - sqrt(alpha))^2 (regime alpha <= 1/3)."""
import sympy as sp, numpy as np
a=sp.symbols('alpha',nonnegative=True)
rSM=(1-sp.sqrt(a/2))**2; rmid=(1-a)/2; ropt=(sp.sqrt(1+a)-sp.sqrt(a))**2
print('gap_square:',sp.simplify(sp.expand(rSM-rmid-(sp.sqrt(a)-1/sp.sqrt(2))**2))==0)
print('derivate in 1/2:',sp.simplify(sp.diff(rSM,a).subs(a,sp.Rational(1,2))),sp.diff(rmid,a))
print('continuita in 1/3: rho_opt =',sp.nsimplify(sp.simplify(ropt.subs(a,sp.Rational(1,3)))),' rho_mid =',rmid.subs(a,sp.Rational(1,3)))
xs=np.linspace(1e-4,1/3,2000); f=lambda e,v: np.array([float(e.subs(a,t)) for t in v])
d=f(rSM,xs[::50])-f(ropt,xs[::50]); print('low_regime: min(rho_SM - rho_opt) su (0,1/3] =',d.min(),'(>0 atteso)')
print(' alpha   rho_SM   rho_mid  rho_opt(<=1/3)  [rho_SM in dB sopra il miglior regime]')
for t in (0,.1,.2,1/3,.5,.75,1.,1.5,2.):
    sm=float(rSM.subs(a,t)); md=float(rmid.subs(a,t)); op=float(ropt.subs(a,t)) if t<=1/3 else md
    best=op if t<=1/3 else md
    print(f'{t:5.3f}  {sm:7.4f}  {md:7.4f}  {op:7.4f}   {10*np.log10(sm/best) if best>0 else float("inf"):6.2f} dB')
print('Lettura: somma-dei-massimi coincide (al primo ordine) con rho_mid solo in alpha=1/2 (tangenza); sotto alpha=1/3')
print('perde contro rho_opt; per alpha -> 2 rho_SM -> 0 come rho_mid -> -1/2: oltre alpha=1 il regime medio non e\' piu\' la soglia.')
print('Confronto con 014_search_price/s1b_fase.py: previsione dello script mu ~ (1-sqrt(alpha/2)) sqrt(2 ln M) per alpha < 2,')
print('cioe\' rho_SM; la parte PROB di Lean la riproduce (V025-PROB e2) con il termine esplicito eps(M) = (log C - log c sigma)/ln M.')
