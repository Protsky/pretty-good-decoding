"""V027 (S1c): algebra del ramo ad alta temperatura (Lean: Pgdproofs/TemperatureBranch.lean). Le disuguaglianze sugli
esponenti (euristica §7.1 di S1b_TEOREMA.md) NON sono dimostrate: qui si verifica solo l'algebra che ne segue."""
import sympy as sp, numpy as np
a,c,s=sp.symbols('alpha c s',real=True)
lhs=a+2*c*s-1-(a/2+c**2-sp.Rational(1,2)); br=c/2+(1-a)/(4*c)
print('equivalenza: (esponenti) = 2c*(s - ramo):',sp.simplify(lhs-2*c*(s-br))==0)
cs=sp.sqrt((1-a)/2); print('minimo in c*:',sp.simplify(br.subs(c,cs)-cs)==0)
print('derivata del ramo in c*:',sp.simplify(sp.diff(br,c).subs(c,cs)))
rng=np.random.default_rng(27); v=0
for _ in range(100000):
    al=rng.uniform(0,.999); cc=rng.uniform(1e-3,5); k=(1-al)/2
    v+= cc/2+(1-al)/(4*cc) < np.sqrt(k)-1e-12
print('violazioni AM-GM su 100000 casi:',v)
print(' alpha   c* = sqrt((1-alpha)/2)   <= 1/sqrt2   rho_branch=(1-alpha)/2   rho_SM   rho_SM - rho_branch  (sqrt a - 1/sqrt2)^2')
for al in (0,1/3,.5,.75,.9,.99):
    k=(1-al)/2; sm=(1-np.sqrt(al/2))**2
    print(f'{al:5.2f}   {np.sqrt(k):.4f}                 {np.sqrt(k)<=1/np.sqrt(2)+1e-12}     {k:.4f}               {sm:.4f}   {sm-k:.4f}              {(np.sqrt(al)-1/np.sqrt(2))**2:.4f}')
print('Lettura: il ramo ottimo riproduce rho_mid = (1-alpha)/2 con temperatura ottima theta* = mu (c* = sqrt(rho));')
print('il test congelato (somma dei massimi) paga (sqrt(alpha) - 1/sqrt(2))^2, nullo solo in alpha = 1/2 (tangenza, V025).')
