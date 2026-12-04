import Mathlib
import Pgdproofs.MaxSumPhaseAlg

/-!
# V025-PROB — S1b: catena probabilistica per il test somma-dei-massimi (importa ALG, non viceversa)

Notazione: `M` celle per registrazione, `LM = ln M > 0`, `K = M^α = e^{α·LM}` registrazioni, `x = μ/√(2 ln M)`.

**Ipotesi (tutte esplicite negli enunciati, nessuna nascosta in un o(1)):**
* (P1, coda gaussiana del vantaggio per registrazione) `Δ ≤ C·e^{−(1−x)²·LM}` con `C > 0`.
* (P2, necessità del successo, da V015e/V022c) `Δ ≥ cσ/√K` con `cσ > 0`; con `K = e^{α·LM}` diventa
  `Δ ≥ cσ·e^{−(α/2)·LM}` (`need_of_K`).
* Il termine che asintoticamente è "o(1)" è la quantità esplicita `ε(M) = (log C − log(cσ))/LM`.

* `need_of_K` (V025-PROB e1): `cσ/√(e^{α LM}) = cσ·e^{−(α/2) LM}`.
* `maxsum_threshold` (V025-PROB e2): da P1 e P2 (forma esponenziale), `x ≥ 1 − √(α/2 + ε(M))`.
* `maxsum_threshold_K` (V025-PROB e3): la stessa conclusione con P2 nella forma `Δ ≥ cσ/√K`, `K = e^{α LM}`.
-/

open Real

namespace PGD

/-- V025-PROB e1: con `K = e^{α·LM}`, `cσ/√K = cσ·e^{−(α/2)·LM}`. -/
theorem need_of_K (cs α LM : ℝ) : cs / Real.sqrt (exp (α * LM)) = cs * exp (-(α / 2 * LM)) := by
  have h : Real.sqrt (exp (α * LM)) = exp (α / 2 * LM) := by
    rw [show exp (α * LM) = exp (α / 2 * LM) ^ 2 by rw [← Real.exp_nat_mul]; ring_nf,
      Real.sqrt_sq (Real.exp_pos _).le]
  rw [h, Real.exp_neg, div_eq_mul_inv]

/-- V025-PROB e2: soglia del test somma-dei-massimi (ipotesi P1, P2 in forma esponenziale). -/
theorem maxsum_threshold {Δ C cs x α LM : ℝ} (hC : 0 < C) (hcs : 0 < cs) (hLM : 0 < LM)
    (hup : Δ ≤ C * exp (-((1 - x) ^ 2 * LM))) (hneed : cs * exp (-(α / 2 * LM)) ≤ Δ) :
    1 - Real.sqrt (α / 2 + (Real.log C - Real.log cs) / LM) ≤ x := by
  have h1 : cs * exp (-(α / 2 * LM)) ≤ C * exp (-((1 - x) ^ 2 * LM)) := hneed.trans hup
  have h2 := Real.log_le_log (by positivity) h1
  rw [Real.log_mul hcs.ne' (Real.exp_pos _).ne', Real.log_mul hC.ne' (Real.exp_pos _).ne',
    Real.log_exp, Real.log_exp] at h2
  have h3 : (1 - x) ^ 2 ≤ α / 2 + (Real.log C - Real.log cs) / LM := by
    have : (1 - x) ^ 2 * LM ≤ (α / 2 + (Real.log C - Real.log cs) / LM) * LM := by
      rw [add_mul, div_mul_cancel₀ _ hLM.ne']; linarith
    exact le_of_mul_le_mul_right this hLM
  have h4 := Real.abs_le_sqrt h3
  have := le_abs_self (1 - x)
  linarith

/-- V025-PROB e3: come e2 con P2 nella forma `Δ ≥ cσ/√K`, `K = e^{α·LM}`. -/
theorem maxsum_threshold_K {Δ C cs x α LM : ℝ} (hC : 0 < C) (hcs : 0 < cs) (hLM : 0 < LM)
    (hup : Δ ≤ C * exp (-((1 - x) ^ 2 * LM))) (hneed : cs / Real.sqrt (exp (α * LM)) ≤ Δ) :
    1 - Real.sqrt (α / 2 + (Real.log C - Real.log cs) / LM) ≤ x :=
  maxsum_threshold hC hcs hLM hup (by rw [← need_of_K]; exact hneed)

end PGD
