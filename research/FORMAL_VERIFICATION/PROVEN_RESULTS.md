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

Nota V003: Lean verifica gli integrali e l'algebra a partire dalle espressioni dell'informazione di Fisher (modello del tono complesso in AWGN); non deriva quelle espressioni dalla densità. V003c/d (finestra non centrata) restano SYMBOLICALLY VERIFIED.
