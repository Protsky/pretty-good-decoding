"""Verifiche simboliche indipendenti delle formule usate nella ricerca PGD. Ogni test stampa OK o FALLITO."""
import sympy as sp
ok=lambda name,cond: print(('OK      ' if cond else 'FALLITO ')+name)
# V001 — sufficienza della somma delle LLR con rumore gaussiano indipendente (BPSK x=+-1, y_k = a x + n_k, n_k ~ N(0,s_k^2))
a,y1,y2,s1,s2=sp.symbols('a y1 y2 s1 s2',positive=True)
def logp(y,x,s): return -(y-a*x)**2/(2*s**2)
L_joint=sp.simplify((logp(y1,1,s1)+logp(y2,1,s2))-(logp(y1,-1,s1)+logp(y2,-1,s2)))
L_sum=2*a*y1/s1**2+2*a*y2/s2**2
ok('V001 LLR congiunta = somma delle LLR (indipendenza, gaussiano)',sp.simplify(L_joint-L_sum)==0)
# V002 — rumore correlato: LLR ottima = 2 a 1^T S^-1 y ; SNR effettivo con varianze uguali e correlazione rho = 2a^2/(s^2(1+rho))
r,s,yy1,yy2=sp.symbols('rho s yy1 yy2',real=True)
S=sp.Matrix([[s**2,r*s**2],[r*s**2,s**2]]); y=sp.Matrix([yy1,yy2]); one=sp.Matrix([1,1])
def lq(x): v=y-a*x*one; return (-(v.T*S.inv()*v)/2)[0]
Lc=sp.simplify(lq(1)-lq(-1)); ok('V002a LLR correlata = 2a 1^T S^-1 y',sp.simplify(Lc-(2*a*(one.T*S.inv()*y)[0]))==0)
snr=sp.simplify(a**2*(one.T*S.inv()*one)[0]); ok('V002b SNR combinato = 2 a^2 / (s^2 (1+rho))',sp.simplify(snr-2*a**2/(s**2*(1+r)))==0)
# V003 — Cramer-Rao frequenza, tono complesso su [-T/2,T/2], AWGN con densita' N0: var(f) >= 6/((2pi)^2 (E/N0) T^2), E=A^2 T
A,T,N0,t=sp.symbols('A T N0 t',positive=True)
Iff=2*A**2/N0*sp.integrate((2*sp.pi*t)**2,(t,-T/2,T/2)); Ifp=2*A**2/N0*sp.integrate(2*sp.pi*t,(t,-T/2,T/2)); Ipp=2*A**2/N0*T
J=sp.Matrix([[Iff,Ifp],[Ifp,Ipp]]); crb_f=sp.simplify(J.inv()[0,0]); E=A**2*T
ok('V003a termine incrociato nullo (finestra centrata)',sp.simplify(Ifp)==0)
ok('V003b CRB(f) = 6/((2pi)^2 (E/N0) T^2)',sp.simplify(crb_f-6/((2*sp.pi)**2*(E/N0)*T**2))==0)
# V003c — finestra NON centrata [0,T]: il risultato resta uguale solo se si stima anche la fase (verifica del caso limite)
Iff2=2*A**2/N0*sp.integrate((2*sp.pi*t)**2,(t,0,T)); Ifp2=2*A**2/N0*sp.integrate(2*sp.pi*t,(t,0,T)); J2=sp.Matrix([[Iff2,Ifp2],[Ifp2,Ipp]])
ok('V003c invarianza della CRB(f) alla posizione della finestra con fase incognita',sp.simplify(J2.inv()[0,0]-crb_f)==0)
ok('V003d con fase NOTA e finestra [0,T] la CRB e piu piccola (controesempio alla formula usata)',sp.simplify(1/Iff2-crb_f)!=0)
# V004 — capacita' a potenza fissa: C(B)=B log2(1+P/(N0 B)) crescente in B e con limite P/(N0 ln2)
B,P=sp.symbols('B P',positive=True)
C=B*sp.log(1+P/(N0*B))/sp.log(2)
ok('V004a limite B->inf = P/(N0 ln 2)',sp.simplify(sp.limit(C,B,sp.oo)-P/(N0*sp.log(2)))==0)
dC=sp.simplify(sp.diff(C,B)); x=sp.symbols('x',positive=True)   # con x=P/(N0 B): dC/dB*ln2 = ln(1+x) - x/(1+x) > 0
g=sp.log(1+x)-x/(1+x); ok('V004b dC/dB = (ln(1+x)-x/(1+x))/ln2 con x=P/(N0 B)',sp.simplify(dC*sp.log(2)-g.subs(x,P/(N0*B)))==0)
ok('V004c g(0)=0 e dg/dx = x/(1+x)^2 > 0  =>  C crescente in B',sp.simplify(g.subs(x,0))==0 and sp.simplify(sp.diff(g,x)-x/(1+x)**2)==0)
