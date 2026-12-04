"""V024 (S1, ago in K pagliai; Lean: Pgdproofs/NeedleHaystacks.lean). Modello gaussiano: M celle N(0,1), una con media mu.
1) Monte Carlo di E0[L^2] contro 1 + (e^{mu^2}-1)/M (M = 10, 100) e di E0[L_K^2] contro (1+chi2)^K.
2) Confine d'impossibilita' (chi2_K <= e^delta - 1, delta = 0,1): mu^2_LR = log(1 + delta*M/K); regimi K <= M: ~log(M/K),
   K >= M: ~M/K.
3) Test massimo-poi-somma (V021c/V024f): mu_max ~ z*sigma*M/sqrt(K) con sigma = std(max di M - cella del segnale | mu=0)
   ~ sqrt(2*Var(max di M normali)), z = 1: rapporto di potenza mu_max^2/mu_LR^2 (cresce ~ M nel regime K >= M).
Confronto qualitativo con 014_search_price/s1_lr.py (modello Gamma: stesse tendenze, pendenza del LR esatto ~1,5 dB per
raddoppio a K grande, il massimo resta sotto)."""
import numpy as np
rng=np.random.default_rng(24)
print('--- 1) secondo momento del rapporto di verosimiglianza sotto H0')
for M in (10,100):
    for mu in (.5,1.,1.5):
        X=rng.standard_normal((400000,M)); L=np.exp(mu*X-mu**2/2).mean(1)
        th=1+(np.exp(mu**2)-1)/M
        LK=L.reshape(-1,4).prod(1)
        print(f'M={M:4d} mu={mu:3.1f}: E0[L^2] MC {np.mean(L**2):.4f}  formula {th:.4f} | K=4: E0[L_K^2] MC {np.mean(LK**2):.4f}  (1+chi2)^4 {th**4:.4f}')
print('--- 2-3) confini (delta = 0,1)')
d=.1
for M in (100,1000):
    mx=rng.standard_normal((20000,M)).max(1); sig=np.sqrt(2*mx.var())
    print(f'M={M}: sigma per registrazione ~ {sig:.3f}')
    for K in (1,4,16,64,256,1024,4096):
        m2lr=np.log(1+d*M/K); mmax=sig*M/np.sqrt(K); m2max=mmax**2
        print(f'  K={K:5d}: mu^2 LR (impossibile sotto) {m2lr:8.4f} ({10*np.log10(m2lr):6.2f} dB) | massimo (serve sopra) mu^2 ~ {m2max:10.3g}'
              f' ({10*np.log10(m2max):6.2f} dB) | rapporto {10*np.log10(m2max/m2lr):6.2f} dB')
print('Nota: il confine del massimo vale nel regime a piccolo segnale (V021); a K piccolo il massimo funziona con mu ~ sqrt(2 ln M)')
print('(regime a grande segnale), quindi il rapporto qui e\' rilevante solo per K grande. La legge 10log10(M) del rapporto e\' visibile:')
print('da M=100 a M=1000 il rapporto cresce di ~10 dB a K fisso grande.')
