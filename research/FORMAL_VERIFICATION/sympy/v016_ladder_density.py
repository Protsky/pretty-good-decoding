"""V016 (T3): densita' ottima della scala di profili (Lean: Pgdproofs/LadderDensity.lean).
eta(D) = (1 - e^{-beta D})/(beta D), beta = 0,213/dB (B ∝ SNR^0,92). Perdita in dB equivalenti per gradino:
L(D) = A*D + c*log(R/D), A = 10*log10(e)*beta/(2*0,92) (dB di SNR persi in media per dB di passo, prima approssimazione),
c = costo delle firme per nat di J (da V010d: 0,13-0,21 dB per raddoppio di J -> c = 0,13/ln2 ... 0,21/ln2).
Minimo (Lean V016d): D* = c/A, J* = R/D*. Valido SOLO nel regime limitato dall'aggancio (profili profondi): sopra
la soglia d'aggancio il costo delle firme e' ~0 e conviene la scala piu' fitta possibile."""
import numpy as np, sympy as sp
x,b,D=sp.symbols('x beta D',positive=True)
eta=(1-sp.exp(-b*D))/(b*D); u=sp.symbols('u',positive=True)
print('integrale (1/D)∫_0^D e^{-beta u} du == forma chiusa:',sp.simplify(sp.integrate(sp.exp(-b*u),(u,0,D))/D-eta)==0)
beta=.213
tab={5.:.632,2.5:.798,2.:.839,1.:.925,.5:.975}
print('passo  formula  tabella(calcolo.txt)  limiti Lean [1-x/2, 1-x/2+x^2/6]')
for d,t in tab.items():
    xx=beta*d; e=(1-np.exp(-xx))/xx; lo,hi=1-xx/2,1-xx/2+xx**2/6; assert lo<=e<=hi
    print(f'{d:4.1f} dB  {e:6.3f}   {t:6.3f}    [{lo:.3f}, {hi:.3f}]')
xs=np.linspace(1e-3,3,3000); l=lambda z:1-(1-np.exp(-z))/z
v1=np.sum((1-xs/6)*l(xs)/2>l(xs/2)+1e-15); v2=np.sum(l(xs/2)*(1-xs/3)>l(xs)/2+1e-15)
print('violazioni dei limiti di dimezzamento (x in (0,3]):',int(v1),int(v2))
A=10*np.log10(np.e)*beta/(2*.92); R=25.
print(f'A = {A:.3f} dB per dB di passo')
for cb in (.13,.17,.21):
    c=cb/np.log(2); Ds=c/A; J=R/Ds
    Lf=lambda d: A*d+c*np.log(R/d); grid=np.linspace(.05,10,20000); assert Lf(Ds)<=Lf(grid).min()+1e-9
    print(f'costo firme {cb:.2f} dB/bit -> c = {c:.3f} dB/nat:  D* = {Ds:.2f} dB, J* = R/D* = {J:.0f} profili, L(D*) = {Lf(Ds):.2f} dB'
          f'  (passo 1 dB: {Lf(1.):.2f}, 2,5 dB: {Lf(2.5):.2f}, 5 dB: {Lf(5.):.2f})')
print('Confronto con calcolo.txt: oggi 0,5–1 dB (26–51 profili) danno 92,5–97,5% dei byte; D* ~ 0,4–0,6 dB e J* ~ 40–65:')
print('nel regime limitato dall aggancio l ottimo e piu fitto di 1 dB, ma la perdita totale cambia poco (L(D) piatta: passo 1 dB costa 0,05-0,13 dB piu di D*).')
