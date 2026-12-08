"""S2: potenza ottima dei livelli di una scala a degrado graduale con SNR sconosciuto (regime a basso SNR).
Livello con soglia u e quota di potenza rho(u): a basso SNR rende ~ u*rho(u) (tasso lineare nella potenza ricevuta).
Ricevitore con SNR s decodifica i livelli con u <= s: R(s) = int_0^s u rho(u) du. Distorsione D = R^-gamma.
Minimizza E_s[D(R(s))] con int rho = 1, s log-uniforme su [s0, s1]. Previsione (Eulero-Lagrange): R(s) ∝ s^(1/(1+gamma))
dove il vincolo di monotonia non e' attivo. Problema convesso: ottimizzazione numerica su griglia logaritmica."""
import numpy as np
from scipy.optimize import minimize
n=120; s=np.logspace(0,3,n); w=np.ones(n)/n                 # log-uniforme: pesi uguali su griglia log
du=np.diff(np.concatenate([[0],s]))
def R_of(x):
    rho=np.exp(x); rho=rho/np.sum(rho*du)                     # densita' normalizzata (int rho = 1)
    return np.cumsum(s*rho*du)
for g in (.5,1.,1.5):
    f=lambda x: np.sum(w*R_of(x)**(-g))
    x=minimize(f,np.zeros(n),method='L-BFGS-B',options=dict(maxiter=5000)).x
    R=R_of(x); i=slice(n//5,4*n//5)
    slope=np.polyfit(np.log(s[i]),np.log(R[i]),1)[0]
    print(f'gamma={g}: pendenza log R / log s nella zona centrale = {slope:.3f}  (previsione 1/(1+gamma) = {1/(1+g):.3f})')
