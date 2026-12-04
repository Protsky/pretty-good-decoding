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

Ancora da formalizzare: V003 (limite di Cramér-Rao della frequenza), oggi SYMBOLICALLY VERIFIED.
