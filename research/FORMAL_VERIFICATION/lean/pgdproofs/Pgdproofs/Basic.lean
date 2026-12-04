import Mathlib

/-!
# PGD — risultati formalizzati

* V001: con rumore gaussiano indipendente (BPSK, guadagno `a` noto, varianze `s k ^ 2`)
  la LLR congiunta di `n` osservazioni è la somma delle LLR delle singole osservazioni,
  e vale `∑ 2 a y_k / s_k²`.
* V004c: per `x > 0`, `log (1 + x) > x / (1 + x)` (passo chiave di V004: la capacità a potenza
  fissa `B log(1 + P/(N0 B))` è crescente nella banda).

Una dimostrazione certifica il modello matematico, non la fisica del canale.
-/

open Real Finset

namespace PGD

/-- Log-verosimiglianza gaussiana (a meno di costanti che non dipendono dal simbolo `x`). -/
noncomputable def logp (a y s x : ℝ) : ℝ := -(y - a * x) ^ 2 / (2 * s ^ 2)

/-- V001a: LLR di una singola osservazione. -/
theorem llr_single (a y s : ℝ) (hs : s ≠ 0) :
    logp a y s 1 - logp a y s (-1) = 2 * a * y / s ^ 2 := by
  unfold logp
  field_simp
  ring

/-- V001: con osservazioni indipendenti la log-verosimiglianza congiunta è la somma delle
log-verosimiglianze; quindi la LLR congiunta è la somma delle LLR, pari a `∑ 2 a y_k / s_k²`. -/
theorem llr_joint_eq_sum {n : ℕ} (a : ℝ) (y s : Fin n → ℝ) (hs : ∀ k, s k ≠ 0) :
    (∑ k, logp a (y k) (s k) 1) - (∑ k, logp a (y k) (s k) (-1))
      = ∑ k, 2 * a * y k / s k ^ 2 := by
  rw [← Finset.sum_sub_distrib]
  exact Finset.sum_congr rfl (fun k _ => llr_single a (y k) (s k) (hs k))

/-- V004c: `log (1 + x) > x / (1 + x)` per `x > 0`. -/
theorem log_one_add_gt (x : ℝ) (hx : 0 < x) : x / (1 + x) < log (1 + x) := by
  have h1 : 0 < 1 + x := by linarith
  have hpos : 0 < 1 / (1 + x) := by positivity
  have hne : 1 / (1 + x) ≠ 1 := by
    rw [ne_eq, div_eq_one_iff_eq h1.ne']
    linarith
  have key := Real.log_lt_sub_one_of_pos hpos hne
  rw [one_div, Real.log_inv] at key
  have : (1 + x)⁻¹ - 1 = -(x / (1 + x)) := by
    field_simp
    ring
  linarith

/-- V004 (forma completa): `g(x) = log(1+x) - x/(1+x)` è positiva per `x > 0`,
cioè `dC/dB · ln 2 > 0` con `x = P/(N0 B)`. -/
theorem capacity_slope_pos (P N0 B : ℝ) (hP : 0 < P) (hN : 0 < N0) (hB : 0 < B) :
    0 < log (1 + P / (N0 * B)) - (P / (N0 * B)) / (1 + P / (N0 * B)) := by
  have hx : 0 < P / (N0 * B) := by positivity
  linarith [log_one_add_gt _ hx]

/-- Derivata di `B ↦ B log(1 + c/B)` per `B > 0`. -/
theorem hasDerivAt_cap (c B : ℝ) (hc : 0 < c) (hB : 0 < B) :
    HasDerivAt (fun B => B * log (1 + c / B))
      (log (1 + c / B) - (c / B) / (1 + c / B)) B := by
  have h1 : 0 < 1 + c / B := by positivity
  have hd : HasDerivAt (fun B => 1 + c / B) (-c / B ^ 2) B := by
    have := (hasDerivAt_inv hB.ne').const_mul c
    simpa [div_eq_mul_inv, neg_div, mul_neg] using this.const_add 1
  have hl := hd.log h1.ne'
  have hm := (hasDerivAt_id' B).mul hl
  convert hm using 1
  field_simp
  ring

/-- V004 (forma completa): a potenza fissa `C(B) = B log(1 + P/(N0 B))` (in nat) è strettamente
crescente nella banda `B > 0`. -/
theorem capacity_strictMonoOn (c : ℝ) (hc : 0 < c) :
    StrictMonoOn (fun B => B * log (1 + c / B)) (Set.Ioi 0) := by
  apply strictMonoOn_of_deriv_pos (convex_Ioi 0)
  · intro B hB
    exact (hasDerivAt_cap c B hc hB).continuousAt.continuousWithinAt
  · intro B hB
    rw [interior_Ioi] at hB
    rw [(hasDerivAt_cap c B hc hB).deriv]
    have hx : 0 < c / B := div_pos hc hB
    linarith [log_one_add_gt _ hx]

end PGD
