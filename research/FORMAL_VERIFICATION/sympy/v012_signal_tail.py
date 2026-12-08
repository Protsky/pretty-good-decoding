"""V012: controllo numerico del teorema T1 di raggiungibilita' (Lean: Pgdproofs/SignalTail.lean).
Soglia tau = n(1+lam/2) (delta = s = lam/2). Errore simulato: rumore = MJ celle indipendenti somme di n Exp(1) (coda esatta
Gamma, P(max >= tau) = 1-(1-sf)^MJ); segnale = MC con il blocco vero |sqrt(lam)+Z|^2 (Z gaussiana complessa standard) e con
il modello gaussiano N(1+lam, v), v = 1+2*lam (varianza vera del blocco). Limite: MJ*exp(-n f(lam/2)) + exp(-n (lam/2)^2/(2v))."""
import numpy as np
from scipy import stats
rng=np.random.default_rng(12); out=[]; viol_g=0; viol_t=0
for n in (6,20,60):
    for MJ in (1e2,1e4,1e8):
        for lam in (.5,1.,2.,4.):
            d=lam/2; v=1+2*lam; tau=n*(1+d)
            pn=1-(1-stats.gamma(n).sf(tau))**MJ if stats.gamma(n).sf(tau)*MJ<1e-3 else -np.expm1(MJ*np.log1p(-stats.gamma(n).sf(tau)))
            Z=(rng.standard_normal((100000,n))+1j*rng.standard_normal((100000,n)))/np.sqrt(2)
            ps_true=float(np.mean((np.abs(np.sqrt(lam)+Z)**2).sum(1)<=tau))
            ps_gau=float(stats.norm(n*(1+lam),np.sqrt(n*v)).cdf(tau))
            bound=MJ*np.exp(-n*(d-np.log1p(d)))+np.exp(-n*d**2/(2*v))
            e_t=min(1.,pn+ps_true); e_g=min(1.,pn+ps_gau)
            viol_t+=e_t>bound*(1+1e-9) and bound<1; viol_g+=e_g>bound*(1+1e-9) and bound<1
            out.append(f'n={n:2d} MJ={MJ:.0e} lam={lam:3.1f}  errore(blocco vero) {e_t:.2e}  errore(modello gauss.) {e_g:.2e}  limite {min(bound,9.99):.2e}')
print('\n'.join(out)); print('violazioni (limite < 1): blocco vero',viol_t,'| modello gaussiano',viol_g,'su',len(out))
