# Risultati dimostrati formalmente (Lean)

Progetto: `lean/pgdproofs` (Lean 4 v4.37.0-rc2 + Mathlib). Compilazione: `lake build`; controllo degli assiomi: `lake env lean Axioms.lean`.
Tutti i teoremi sotto dipendono solo dagli assiomi standard `propext`, `Classical.choice`, `Quot.sound`; nessun `sorry`/`admit`.
Una dimostrazione certifica il **modello** (formule), non che il modello descriva il canale fisico.

| ID | Teorema Lean (`Pgdproofs/Basic.lean`) | Enunciato | Data |
|---|---|---|---|
| V001 | `PGD.llr_single`, `PGD.llr_joint_eq_sum` | BPSK, rumore gaussiano indipendente, guadagno noto: la LLR congiunta di n osservazioni è la somma delle LLR, = Σ 2a·y_k/s_k² | 2026-12-04 |
| V004c | `PGD.log_one_add_gt` | log(1+x) > x/(1+x) per x > 0 | 2026-12-04 |
| V004b | `PGD.hasDerivAt_cap`, `PGD.capacity_slope_pos` | d/dB [B·log(1+c/B)] = log(1+c/B) − (c/B)/(1+c/B) > 0 | 2026-12-04 |
| V004 | `PGD.capacity_strictMonoOn` | a potenza fissa C(B) = B·log(1+P/(N0·B)) è strettamente crescente su B > 0 | 2026-12-04 |
| V004a | `PGD.capacity_tendsto` | B·log(1+c/B) → c per B → ∞ (in bit: P/(N0 ln 2)) | 2026-12-04 |
| V002a | `PGD.sigInv_mul_sig`, `PGD.llr_correlated` | due rami, rumore gaussiano con varianza s² e correlazione ρ (\|ρ\|<1): Σ⁻¹ esplicita e LLR ottima = 2a(y₁+y₂)/(s²(1+ρ)) = 2a·1ᵀΣ⁻¹y | 2026-12-04 |
| V002b | `PGD.snr_correlated` | SNR combinato a²·1ᵀΣ⁻¹1 = 2a²/(s²(1+ρ)) | 2026-12-04 |

| V003a/b | `PGD.fisher_cross_zero`, `PGD.fisher_ff`, `PGD.crb_freq` | finestra centrata [−T/2, T/2], fase incognita: I_fφ = 0 e CRB(f) = [J⁻¹]₀₀ = 6/((2π)²(E/N0)T²), E = A²T | 2026-12-04 |
| V005 | `PGD.ladder_mean`, `PGD.ladder_bounds`, `PGD.ladder_antitone` | scala di profili a passo D, regime lineare: frazione media di byte = (1−e^(−aD))/(aD), compresa fra il caso peggiore e^(−aD) e 1, strettamente decrescente in D | 2026-12-04 |
| V006a/c | `PGD.mean_t2`, `PGD.mean_t4`, `PGD.var_t2`, `PGD.cos_ge_one_sub`, `PGD.rate_half` | Doppler variabile r su finestra coerente T: Var(πrt²) = π²r²T⁴/180; cos x ≥ 1 − x²/2; il limite 1 − Var(φ) vale 1/2 per r = √90/(πT²) (0,054 Hz/s a 7,5 s; 0,00084 Hz/s a 60 s). Il passaggio |E e^{jφ}|² ≥ 1 − Var(φ) per la media complessa non è formalizzato (verificato numericamente con Fresnel, `sympy/v006_doppler_rate.py`) | 2026-12-04 |
| V007a | `PGD.coherence_ge`, `PGD.coherence_sq_ge` (`Pgdproofs/DopplerRate.lean`) | Per n fasi campionate e ogni costante c: ‖Σe^{jφ_k}‖/n ≥ 1 − Σ(φ_k−c)²/(2n) e (‖Σe^{jφ_k}‖/n)² ≥ 1 − Σ(φ_k−c)²/n, cioè |E e^{jφ}|² ≥ 1 − Var(φ) per la **media campionata** che il ricevitore calcola: chiude il passo di V006 che era solo numerico (per la media continua resta l'approssimazione campioni→integrale) | 2026-12-04 |
| V007b | `PGD.grid_cover`, `PGD.grid_index_bound` | Griglia rc + mΔ: punto a distanza ≤ Δ/2 da ogni r; se |r − rc| ≤ MΔ l'indice è in [−M, M] (fra i 2M+1 punti esplorati) | 2026-12-04 |
| V007c/d | `PGD.residual_var_le`, `PGD.lin_phase_var` | Con |ε| ≤ Δ/2: π²ε²T⁴/180 ≤ π²Δ²T⁴/720; fase lineare 2πδt su finestra centrata T: media del quadrato π²δ²T²/3 | 2026-12-04 |
| V007e | `PGD.coarse_edge`, `PGD.fine_edge` | Numeri del ricevitore con ricerca della velocità del Doppler (trama 60 s, blocco al bordo t=30 s): griglia grossa 0,01 Hz/s con blocchi da 3 s → 1 − Var ≥ 1/3; fine 0,002 Hz/s con blocchi da 10 s → ≥ 0,7 | 2026-12-04 |
| V008a | `PGD.union_bound_fin` (`Pgdproofs/SearchPrice.lean`) | Limite d'unione su una famiglia finita di eventi Fin M: μ(⋃A_i) ≤ Σμ(A_i) (le M·J celle di ricerca di T1) | 2026-12-04 |
| V008b | `PGD.chernoff_exponent_pos`, `PGD.chernoff_exponent_ge` | Esponente di Chernoff della coda di una somma di esponenziali: δ − log(1+δ) > 0 per δ > 0 e ≥ δ²/(2(1+δ)) per δ ≥ 0 | 2026-12-04 |
| V008c | `PGD.union_threshold_nec`, `PGD.union_threshold_suff` | M·e^{−nf} ≤ ε ⇒ nf ≥ log M − log ε; nf ≥ log M + log(1/ε) ⇒ M·e^{−nf} ≤ ε: il prezzo della ricerca cresce come log M (le code per ogni cella sono ipotesi dichiarate, non dimostrate qui) | 2026-12-04 |
| V008d | `PGD.sqrtK_min`, `PGD.sqrtK_double` | λK ≥ c√(nb·K) ⇔ λ ≥ c√nb/√K; raddoppiando K la soglia minima si divide per √2 (−1,5 dB per raddoppio, ricevitore congiunto) | 2026-12-04 |
| V008e | `PGD.grid_freq_loss`, `PGD.grid_freq_project` | Con varianza di fase ≤ π²d²T²/3 e |d| ≤ s/2 (V007d) la potenza coerente della media campionata è ≥ 1 − π²s²T²/12 (via V007a); passo 0,06 Hz, blocchi 59,7/6 s → ≥ 0,7 (valore vero 0,707) | 2026-12-04 |
| V009a | `PGD.pilot_opt`, `PGD.pilot_opt_eq` (+ forme `_r` con r=√K) (`Pgdproofs/PilotLaw.lean`) | Modello C2: S_req(p,K)=max(a/(p√K), b/((1−p)K)), a,b,K>0, 0<p<1. Per ogni p: S_req ≥ (a√K+b)/K; a p*=a√K/(a√K+b) vale l'uguaglianza (pilota ottimo e SNR minimo) | 2026-12-04 |
| V009b | `PGD.pilot_opt_mono` | p*(K) è crescente in K: con più registrazioni conviene una quota di pilota maggiore | 2026-12-04 |
| V009c | `PGD.regime_bounds` | 1/2 ≤ S*(2K)/S*(K) ≤ 1/√2 per ogni K>0: ogni raddoppio delle registrazioni vale fra −1,5 dB (aggancio dominante, K grande) e −3 dB (dati dominanti, K piccolo) | 2026-12-04 |
| V009d | `PGD.separate_cap` | Se l'aggancio separato richiede S ≥ a0/p con a0 indipendente da K, allora S_req ≥ a0 per ogni K e p∈(0,1]: le registrazioni in più non scendono sotto a0 | 2026-12-04 |
| V010a | `PGD.max_sum_le_sum_max` (`Pgdproofs/JointSeparate.lean`) | max_c Σ_k X_k(c) ≤ Σ_k max_c X_k(c) per ogni tabella finita (M>0 celle): la somma dei massimi per passaggio (ricevitore separato) non è mai sotto il massimo della somma (congiunto) | 2026-12-04 |
| V010b | `PGD.excess_ratio`, `PGD.excess_ge`, `PGD.excess_eq_iff` | Modello degli eccessi di rumore e_sep = K·u, e_joint = √K·u (K ≥ 1, u > 0): rapporto √K, e_sep ≥ e_joint, uguaglianza sse K = 1 | 2026-12-04 |
| V010c | `PGD.subgauss_max` | Con coda sub-gaussiana per cella come ipotesi (P(X_c ≥ m+s) ≤ exp(−s²/(2σ²)), s ≥ 0) e limite d'unione (V008a): P(∃c: X_c ≥ m + σ√(2 log(M/ε))) ≤ ε per 0 < ε ≤ M | 2026-12-04 |
| V010d | `PGD.bit_cost_ratio`, `PGD.bit_cost_pow2` | H26: con esponente di soglia L(J) = log M + log J + c (M > 1, J ≥ 1, c ≥ 0): L(J)/L(1) ≤ 1 + log J/log M; con J = 2^B, L = log M + B·log 2 + c (ogni bit della firma costa log 2 nell'esponente) | 2026-12-04 |
| V011a | `PGD.chernoff_general` (`Pgdproofs/ChernoffTail.lean`) | Chernoff: P(X ≥ a) ≤ e^{−ta}·E[e^{tX}] per t ≥ 0 e e^{tX} integrabile (da Mathlib `measure_ge_le_exp_mul_mgf`) | 2026-12-04 |
| V011b | `PGD.exp_mgf_integral`, `PGD.mgf_expMeasure_one`, `PGD.integrable_exp_expMeasure_one` | Legge esponenziale di media 1 (`expMeasure 1` di Mathlib): per t < 1, E[e^{tX}] = 1/(1−t) ed e^{tX} è integrabile | 2026-12-04 |
| V011c | `PGD.mgf_sum_exp` | Somma di n esponenziali di media 1 indipendenti: E[e^{tS}] = (1/(1−t))^n per t < 1 | 2026-12-04 |
| V011d | `PGD.tail_sum_exp` | Coda della statistica di una cella sotto solo rumore (n blocchi non coerenti): P(S ≥ n(1+δ)) ≤ exp(−n(δ − log(1+δ))) per δ > 0, con l'esponente di V008b. Toglie l'ipotesi sulle code di V008c per il modello a blocchi esponenziali (resta ipotesi in V010c, coda sub-gaussiana) | 2026-12-04 |
| V012a | `PGD.signal_lower_tail` (`Pgdproofs/SignalTail.lean`) | Cella del segnale nel modello gaussiano dichiarato (n blocchi indipendenti N(m, v), v > 0): P(S ≤ n·m − n·s) ≤ exp(−n s²/(2v)) per s ≥ 0 (Chernoff inferiore con t = −s/v) | 2026-12-04 |
| V012b | `PGD.acquisition_error_le` | **T1, raggiungibilità**: MJ celle di rumore (somme di n esponenziali di media 1, V011) e una cella del segnale (n blocchi N(1+λ, v)), soglia τ = n(1+δ) con 1+δ = 1+λ−s: P(qualche rumore ≥ τ oppure segnale ≤ τ) ≤ MJ·exp(−n(δ − log(1+δ))) + exp(−n s²/(2v)). Nessuna indipendenza fra celle richiesta (limite d'unione) | 2026-12-04 |
| V012c | `PGD.acquisition_error_le_eps` | Se i due termini sono ≤ ε/2, l'errore d'aggancio è ≤ ε | 2026-12-04 |
| V012d | `PGD.acquisition_sufficient`, `PGD.exp_le_of_log_le` | Condizione sufficiente esplicita (δ = s = λ/2): n λ²/(8(1+λ/2)) ≥ log(2MJ/ε) e n λ²/(8v) ≥ log(2/ε) ⇒ errore ≤ ε. Il prezzo della ricerca entra solo come log(MJ) | 2026-12-04 |
| V013a | `PGD.lamStar_root`, `PGD.lamStar_sufficient`, `PGD.lamStar_nonneg` (`Pgdproofs/UncertaintyValue.lean`) | λ*(n,L) = (2L + √(4L² + 8nL))/n risolve n λ² = 8(1+λ/2)L (condizione di V012d, L = log(2MJ/ε)); ogni λ ≥ λ* la soddisfa | 2026-12-04 |
| V013b | `PGD.lamStar_strictMono`, `PGD.uncertainty_monotone` | λ* cresce strettamente con L, quindi con il numero di celle M (per 2M₁J/ε ≥ 1) | 2026-12-04 |
| V013c | `PGD.known_timing_gain`, `PGD.num_sqrt_form`, `PGD.num_lin_form` | Valore della conoscenza: per 0 < L' < L, L'/L ≤ λ*(L')/λ*(L) ≤ √(L'/L) < 1. Ridurre l'incertezza fa guadagnare fra 5·log10(L/L') dB (minimo garantito) e 10·log10(L/L') dB | 2026-12-04 |
| V013d | `PGD.log_shrink` | Passare da Md a md celle di ritardo (tempi noti): log(2(M·md/Md)J/ε) = log(2MJ/ε) − log(Md/md) | 2026-12-04 |
| V014a | `PGD.max_le_add_excess`, `PGD.sum_max_le` (`Pgdproofs/SeparateLimit.lean`) | Ricevitore separato, deterministico: max(S,N) ≤ N + (S−N)⁺; Σ_k max(S_k,N_k) ≤ Σ_k N_k + Σ_k (S_k−N_k)⁺ (il vantaggio del profilo giusto è al più la somma degli eccessi del segnale sopra il massimo del rumore della singola registrazione) | 2026-12-04 |
| V014b | `PGD.pos_le_exp`, `PGD.excess_pointwise` | x⁺ ≤ e^{θx}/(e·θ) (θ > 0); per N ≥ 0, t ≥ 0: (S−N)⁺ ≤ e^{θ(S−t)}/(e·θ) + t·1{N<t} | 2026-12-04 |
| V014c | `PGD.excess_expect_le` | E[(S−N)⁺] ≤ e^{−θt}·E[e^{θS}]/(e·θ) + t·η se P(N < t) ≤ η, N ≥ 0 misurabile, e^{θS} integrabile (t = soglia dei valori estremi del rumore) | 2026-12-04 |
| V014d | `PGD.excess_gauss` | Con il segnale gaussiano di V012 (n blocchi N(1+λ, v) indipendenti): E[(S−N)⁺] ≤ e^{nvθ²/2}/(e·θ)·e^{−θ(t − n(1+λ))} + t·η | 2026-12-04 |
| V014e | `PGD.separate_threshold_logK` | Catena verso C1 (ipotesi dichiarate: Δ ≤ t·η + C·e^{−θ(t−n(1+λ))}, necessità Δ ≥ c/√K, t·η ≤ c/(2√K)): λ ≥ (t−n)/n + log(c/(2C))/(θn) − log K/(2θn). La soglia del separato scende solo linearmente in log K (contro 1/√K del congiunto, V008d) | 2026-12-04 |
| V015a | `PGD.pz_integral`, `PGD.sq_le_of_forall` (`Pgdproofs/AntiConc.lean`) | Paley–Zygmund senza Cauchy–Schwarz: Z ≥ 0 misurabile, Z e Z² integrabili, 0 ≤ s ≤ E Z: (E Z − s)² ≤ E[Z²]·P(Z > s) | 2026-12-04 |
| V015b | `PGD.abs_moment_lower`, `PGD.holder_step` | Sostituto di Hölder: E|X| ≥ V·√(V/Q) con V = E X² > 0, E X⁴ ≤ Q (da x² ≤ (2/3)u|x| + x⁴/(3u²)) | 2026-12-04 |
| V015c | `PGD.anticoncentration` | Anti-concentrazione: X misurabile di media 0, E X² = V > 0, E X⁴ ≤ Q, 0 ≤ a ≤ B = V√(V/Q)/2 ⇒ P(X ≥ a) ≥ (B − a)²/V | 2026-12-04 |
| V015d | `PGD.anticonc_sum` | Somma di K registrazioni (ipotesi dichiarate V = Kσ², Q ≤ C·K²σ⁴): se a ≤ c√K·σ con 0 ≤ c ≤ 1/(2√C) allora P(X ≥ a) ≥ (1/(2√C) − c)² | 2026-12-04 |
| V015e | `PGD.separate_C1` | **C1 per il ricevitore separato**: D = −KΔ + X (sbagliato meno giusto); se P(D ≥ 0) < (1/(2√C) − c)² allora Δ > cσ/√K. Chiude il criterio Δ ≥ c/√K, ipotesi di V014e. Ipotesi residue: σ² > 0 per registrazione (Rényi: Var max = Σ 1/i², non formalizzata), E X⁴ ≤ C K² σ⁴ (indipendenza, non formalizzata), segnale gaussiano (V012) | 2026-12-04 |
| V016a | `PGD.ladder_integral`, `PGD.ladder_eff` (`Pgdproofs/LadderDensity.lean`) | T3, scala di profili: ∫₀ᴰ e^{−βu}du = (1−e^{−βD})/β; efficienza media η(D) = (1−e^{−βD})/(βD) (byte ∝ e^{βt}, perdita u uniforme in [0,D)) | 2026-12-04 |
| V016b | `PGD.exp_neg_le_quad`, `PGD.exp_neg_ge_cubic`, `PGD.eff_bounds` | 1 − x + x²/2 − x³/6 ≤ e^{−x} ≤ 1 − x + x²/2 (x ≥ 0); con x = βD > 0: 1 − x/2 ≤ η ≤ 1 − x/2 + x²/6 | 2026-12-04 |
| V016c | `PGD.eff_antitone`, `PGD.halving_bounds` | η decresce col passo; con ℓ = 1 − η e 0 < x ≤ 3: (1 − x/6)·ℓ(x)/2 ≤ ℓ(x/2) e ℓ(x/2)·(1 − x/3) ≤ ℓ(x)/2 (dimezzare il passo dimezza la perdita a meno di fattori espliciti) | 2026-12-04 |
| V016d | `PGD.ladder_opt` | Perdita totale L(D) = A·D + c·log(R/D) (A, c, R > 0): minimo globale su D > 0 in D* = c/A (da log y ≤ y − 1, senza derivate). Il termine c·log J vale solo nel regime limitato dall'aggancio (profili profondi) | 2026-12-04 |
| V017a | `PGD.joint_req_le`, `PGD.joint_req_tendsto` (`Pgdproofs/PassCap.lean`) | Sistema con K passaggi e aggancio congiunto: S*(K) = (a√K + b)/K ≤ (a+b)/√K per K ≥ 1, e S*(K) → 0 | 2026-12-04 |
| V017b | `PGD.separate_req_ge` | Aggancio separato con soglia thr ≥ λ₁ − κ log K ≥ 0 (ipotesi, da V014e/V015e) e S ≥ thr/p: per ogni p ∈ (0,1] e ogni vincolo dei dati, S_req ≥ λ₁ − κ log K | 2026-12-04 |
| V017c | `PGD.gain_ratio` | S_sep/S*_joint ≥ (λ₁ − κ log K)·K/(a√K + b) | 2026-12-04 |
| V017d | `PGD.gain_sqrtK` | Nel regime 1 ≤ K ≤ e^{λ₁/(2κ)}: S_sep/S*_joint ≥ (λ₁/2)·√K/(a+b) (il guadagno del congiunto cresce almeno come √K finché la soglia del separato resta positiva) | 2026-12-04 |
| V018a | `PGD.lamG_sufficient` (`Pgdproofs/BeaconCert.lean`) | Soglia generale λ_G(n,L,c) = (4cL + √(16c²L² + 8nL))/n (radice di nλ² = 8(1+cλ)L): λ ≥ λ_G ⇒ L ≤ nλ²/(8(1+cλ)) | 2026-12-04 |
| V018b | `PGD.beacon_cert` | **Beacon certificato**: MJ celle di rumore (V011), segnale gaussiano N(1+λ, v) con v ≤ 1+2λ (varianza vera del blocco), n = nb·K blocchi a incognite comuni, 0 < ε ≤ 1: se λ ≥ λ*(n, log(2MJ/ε)) e λ ≥ λ_G(n, log(2/ε), 2) allora P(messaggio sbagliato o mancato) ≤ ε | 2026-12-04 |
| V018c | `PGD.cn0_cert` | Conversione: λ = (C/N0)·T/nb, quindi basta C/N0 ≥ λ_cert·nb/T | 2026-12-04 |
| V018d | `PGD.beacon_bits_marginal` | Costo dei bit: λ*(n, L₀ + B log 2) ≤ λ*(n, L₀)·(1 + B log 2/L₀) (ogni bit costa al più 10·log10(1 + log 2/L₀) dB, L₀ = log(2M/ε)) | 2026-12-04 |
| V019a | `PGD.energy_eq`, `PGD.energy_bounds`, `PGD.energy_upper_rel` (`Pgdproofs/BreakEven.lean`) | T4 — forma asintotica nota (Chandar–Tchamkerten–Tse 2013); qui versione a blocco finito certificata. Energia certificata E = n·λ*(n,L) = 2L + √(4L²+8nL): 4L ≤ E ≤ 4L + 2n = 4L(1+ρ), ρ = n/(2L) | 2026-12-04 |
| V019b | `PGD.breakeven_lower`, `PGD.breakeven_upper`, `PGD.breakeven_short` | Con L(B) = (B + B_be)·log 2, B_be = log₂(2M/ε): E/B ≥ 4 log 2·(B+B_be)/B; per B ≥ B_be, E/B ≤ 8 log 2·(1+ρ); per k·B ≤ B_be, E/B ≥ 4 log 2·(k+1) ("farsi trovare costa B_be bit") | 2026-12-04 |
| V019c | `PGD.beacon_upgrade` | E(B₂)/E(B₁) ≤ (B₂+B_be)/(B₁+B_be)·(1 + n/(2L(B₂))) | 2026-12-04 |
| V020a | `PGD.one_sub_pow_le_exp`, `PGD.private_threshold` (`Pgdproofs/PrivateCommon.lean`) | C1g, parte privata: (1−x)^m ≤ e^{−mx} (0 ≤ x ≤ 1); con t_p = log(Mp/log(1/η)) e log(1/η) ≤ Mp: (1 − e^{−t_p})^{Mp} ≤ η (soglia dei valori estremi del massimo di Mp celle; P(N<t) ≤ (1−e^{−t})^{Mp} resta ipotesi dichiarata: indipendenza delle celle) | 2026-12-04 |
| V020b | `PGD.private_floor`, `PGD.private_floor_mono` | Catena V014e con t = t_p: λ ≥ (t_p − n)/n + log(c/(2C))/(θn) − log K/(2θn); l'intercetta cresce con log Mp e non dipende da Mc. Non è un pavimento indipendente da K: la discesa resta logaritmica | 2026-12-04 |
| V020c | `PGD.exp_sup_le_sum`, `PGD.mgf_max_le` | e^{θ·max_c x_c} ≤ Σ_c e^{θ x_c}; E[e^{θ max_c X_c}] ≤ Σ_c E[e^{θ X_c}] | 2026-12-04 |
| V020d | `PGD.common_sufficient`, `PGD.common_per_recording` | θτ ≥ log(2Mc/ε) + K log G ⇒ Mc e^{−θτ} G^K ≤ ε/2; per registrazione: log Mc/K + log G + log(2/ε)/K ≤ θτ/K (la parte comune pesa log Mc/K, la privata G = Mp(1−θ)^{−n} pesa log Mp per registrazione) | 2026-12-04 |
| V020e | `PGD.c1g_upper` | Limite superiore C1g a livello di eventi: code di Chernoff delle celle comuni sbagliate ≤ e^{−θτ}G^K (da V020c + indipendenza fra registrazioni, dichiarata) e coda inferiore del segnale ≤ ε/2 (V012a) ⇒ errore ≤ ε | 2026-12-04 |
| V021a | `PGD.max_shift_ge`, `PGD.max_shift_le` (`Pgdproofs/Crossover.lean`) | Deterministico, δ ≥ 0: max(a,b) + δ·1{b ≤ a} ≤ max(a+δ, b) ≤ max(a,b) + δ·1{b ≤ a+δ} | 2026-12-04 |
| V021b | `PGD.small_signal_ge`, `PGD.small_signal_le` | Regime a piccolo segnale (modello dichiarato: cella del segnale = cella di rumore S₀ spostata di δ = nλ; E[max(S₀,N)] = E[N']): δ·P(N ≤ S₀) ≤ Δ ≤ δ·P(N ≤ S₀+δ); con P(N ≤ S₀) = 1/Mp (scambiabilità, verificata numericamente) il vantaggio per registrazione è ≥ δ/Mp | 2026-12-04 |
| V021c | `PGD.small_signal_need` | Con V015e (Δ > cσ/√K) e P(N ≤ S₀+δ) ≤ q(1+γ): δ > cσ/(√K·q(1+γ)), cioè δ ≳ cσ·Mp/√K: legge √K con perdita ∝ Mp rispetto al congiunto | 2026-12-04 |
| V021d | `PGD.crossover_low`, `PGD.crossover_high`, `PGD.crossover_window` | λ_ls = λ₁ − κ log K (V014e), λ_ss = A/√K: per 1 ≤ K ≤ (A/λ₁)², λ_ls ≤ λ_ss (regime logaritmico); per (2A/λ₁)² ≤ K ≤ e^{λ₁/(2κ)}, λ_ss ≤ λ_ls (regime √K); il crossover K_c sta in [(A/λ₁)², (2A/λ₁)²] se K_c ≤ e^{λ₁/(2κ)}. Con A ∝ Mp, K_c ∝ Mp² | 2026-12-04 |

Nota V003: Lean verifica gli integrali e l'algebra a partire dalle espressioni dell'informazione di Fisher (modello del tono complesso in AWGN); non deriva quelle espressioni dalla densità. V003c/d (finestra non centrata) restano SYMBOLICALLY VERIFIED.
