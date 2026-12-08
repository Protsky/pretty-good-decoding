"""V028 (S2): potenza ottima dei livelli (Lean: Pgdproofs/LadderPower.lean).
Verifica simbolica di V028d/e e confronto con la soluzione numerica di 017_ladder_power/variazionale.py; controllo numerico
della disuguaglianza tangente V028a e della sufficienza KKT V028c su un problema discreto piccolo."""
import sympy as sp, numpy as np
from scipy.optimize import minimize
C,g,s,u=sp.symbols('C gamma s u',positive=True)
R=C*s**(1/(1+g)); lam=g*C**(-(1+g))
print('stazionarieta: gamma*(1/s)*R^(-gamma-1) - lam/s^2 =',sp.simplify(sp.powsimp(g*(1/s)*R**(-g-1)-lam/s**2,force=True)))
rho=sp.diff(C*u**(1/(1+g)),u)/u
print('densita: R\'(u)/u - C/(1+gamma) u^(1/(1+gamma)-2) =',sp.simplify(rho-C/(1+g)*u**(1/(1+g)-2)))
print('distorsione: R^-gamma / (C^-gamma s^(-gamma/(1+gamma))) =',sp.simplify(sp.powsimp(R**(-g)/(C**(-g)*s**(-g/(1+g))),force=True)))
rng=np.random.default_rng(28); v=0
for _ in range(100000):
    x,y,gg=rng.uniform(.01,10),rng.uniform(.01,10),rng.uniform(.05,3)
    v+= y**-gg < x**-gg-gg*x**(-gg-1)*(y-x)-1e-12
print('violazioni della tangente V028a su 100000 casi:',v)
# problema discreto: KKT numerico e controllo che sia ottimo globale
N=8; uu=np.linspace(1,8,N); w=np.ones(N); gg=1.
Rf=lambda p: np.cumsum(uu*p); Jf=lambda p: np.sum(w*Rf(p)**-gg)
r=minimize(Jf,np.ones(N)/N,method='SLSQP',bounds=[(0,1)]*N,constraints=[dict(type='eq',fun=lambda p:p.sum()-1)],options=dict(ftol=1e-14,maxiter=1000))
p=np.clip(r.x,0,None); p=p/p.sum(); Rk=Rf(p)
grad=np.array([-gg*np.sum([w[k]*Rk[k]**(-gg-1)*uu[i] for k in range(i,N)]) for i in range(N)])
print('p* =',np.round(p,4)); print('g  =',np.round(grad,4))
act=p>1e-4; lamv=-grad[act].mean()
print('KKT: g_i sui livelli attivi (dovrebbero essere uguali a -lambda):',np.round(grad[act],5),' min g su tutti >= -lambda:',grad.min()>=-lamv-1e-4)
others=[Jf(q) for q in rng.dirichlet(np.ones(N),20000)]
print(f'J(p*) = {Jf(p):.6f} <= min su 20000 punti casuali del simplesso {min(others):.6f}: {Jf(p)<=min(others)+1e-9}')
print('--- confronto con 017_ladder_power/variazionale.py (pendenza log R/log s attesa 1/(1+gamma))')
n=120; ss=np.logspace(0,3,n); ww=np.ones(n)/n; du=np.diff(np.concatenate([[0],ss]))
def R_of(x):
    r=np.exp(x); r=r/np.sum(r*du); return np.cumsum(ss*r*du)
for G in (.5,1.,1.5):
    x=minimize(lambda x: np.sum(ww*R_of(x)**(-G)),np.zeros(n),method='L-BFGS-B',options=dict(maxiter=5000)).x
    Rr=R_of(x); i=slice(n//5,4*n//5); sl=np.polyfit(np.log(ss[i]),np.log(Rr[i]),1)[0]
    print(f'gamma={G}: pendenza numerica {sl:.3f}  previsione 1/(1+gamma) = {1/(1+G):.3f}  | esponente distorsione gamma/(1+gamma) = {G/(1+G):.3f}')
