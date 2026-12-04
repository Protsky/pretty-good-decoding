import Mathlib
import Pgdproofs.LadderDensity

/-!
# V017 — teorema di sistema: quanto valgono più passaggi con aggancio congiunto contro separato

Sistema con `K` passaggi: aggancio (pilota `p`) + dati (`S ≥ b/((1−p)K)`, V009).

* `joint_req_le`, `joint_req_tendsto` (V017a): con aggancio congiunto (`S ≥ a/(p√K)`) l'SNR richiesto minimo
  `S*(K) = (a√K + b)/K` (V009a) è `≤ (a+b)/√K` per `K ≥ 1` e tende a 0.
* `separate_req_ge` (V017b): se la soglia del separato soddisfa `thr ≥ λ₁ − κ·log K ≥ 0` (ipotesi, da V014e/V015e)
  e serve `S ≥ thr/p`, allora per ogni `p ∈ (0,1]` e ogni vincolo dei dati l'SNR richiesto è `≥ λ₁ − κ·log K`.
* `gain_ratio` (V017c): `S_sep/S*_joint ≥ (λ₁ − κ log K)·K/(a√K + b)`.
* `gain_sqrtK` (V017d): nel regime `1 ≤ K ≤ e^{λ₁/(2κ)}` il guadagno del congiunto è `≥ (λ₁/2)·√K/(a+b)`: cresce almeno
  come `√K` finché la soglia del separato resta positiva. Oltre `e^{λ₁/κ}` l'ipotesi lineare in `log K` non dice nulla.
-/

open Real Filter Topology

namespace PGD

/-- V017a: `(a√K + b)/K ≤ (a+b)/√K` per `K ≥ 1`. -/
theorem joint_req_le {a b K : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (hK : 1 ≤ K) :
    (a * Real.sqrt K + b) / K ≤ (a + b) / Real.sqrt K := by
  have hK0 : 0 < K := by linarith
  have hs : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK0
  have hs2 : Real.sqrt K ^ 2 = K := Real.sq_sqrt hK0.le
  have hs1 : 1 ≤ Real.sqrt K := by rw [show (1:ℝ) = Real.sqrt 1 by simp]; exact Real.sqrt_le_sqrt hK
  rw [div_le_div_iff₀ hK0 hs]
  nlinarith [mul_le_mul_of_nonneg_left hs1 hb]

/-- V017a: `S*(K) → 0` (come `1/√K`). -/
theorem joint_req_tendsto {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    Tendsto (fun K : ℝ => (a * Real.sqrt K + b) / K) atTop (𝓝 0) := by
  have hup : Tendsto (fun K : ℝ => (a + b) / Real.sqrt K) atTop (𝓝 0) := by
    have := (tendsto_inv_atTop_zero.comp Real.tendsto_sqrt_atTop).const_mul (a + b)
    simpa [div_eq_mul_inv] using this
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hup
  · filter_upwards [eventually_gt_atTop 0] with K hK
    positivity
  · filter_upwards [eventually_ge_atTop 1] with K hK
    exact joint_req_le ha hb hK

/-- V017b: con soglia del separato `thr ≥ λ₁ − κ log K ≥ 0`, l'SNR richiesto è `≥ λ₁ − κ log K` per ogni `p ∈ (0,1]`. -/
theorem separate_req_ge {lam1 κ K thr p D : ℝ} (hthr : lam1 - κ * Real.log K ≤ thr)
    (hpos : 0 ≤ lam1 - κ * Real.log K) (hp0 : 0 < p) (hp1 : p ≤ 1) :
    lam1 - κ * Real.log K ≤ max (thr / p) D := by
  apply le_max_of_le_left
  rw [le_div_iff₀ hp0]
  nlinarith

/-- V017c: rapporto fra SNR richiesto dal separato e dal congiunto. -/
theorem gain_ratio {a b K lam1 κ Ssep : ℝ} (ha : 0 < a) (hb : 0 < b) (hK : 0 < K)
    (hsep : lam1 - κ * Real.log K ≤ Ssep) :
    (lam1 - κ * Real.log K) * K / (a * Real.sqrt K + b) ≤ Ssep / ((a * Real.sqrt K + b) / K) := by
  have hden : 0 < a * Real.sqrt K + b := by positivity
  rw [div_div_eq_mul_div, div_le_div_iff_of_pos_right hden]
  nlinarith

/-- V017d: nel regime `1 ≤ K ≤ e^{λ₁/(2κ)}` il guadagno del congiunto sul separato è `≥ (λ₁/2)·√K/(a+b)`. -/
theorem gain_sqrtK {a b K lam1 κ Ssep : ℝ} (ha : 0 < a) (hb : 0 < b) (hK : 1 ≤ K) (hκ : 0 < κ)
    (hlam : 0 < lam1) (hreg : K ≤ Real.exp (lam1 / (2 * κ))) (hsep : lam1 - κ * Real.log K ≤ Ssep) :
    lam1 / 2 * Real.sqrt K / (a + b) ≤ Ssep / ((a * Real.sqrt K + b) / K) := by
  have hK0 : 0 < K := by linarith
  have hs : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK0
  have hs2 : Real.sqrt K ^ 2 = K := Real.sq_sqrt hK0.le
  have hs1 : 1 ≤ Real.sqrt K := by rw [show (1:ℝ) = Real.sqrt 1 by simp]; exact Real.sqrt_le_sqrt hK
  -- λ₁ − κ log K ≥ λ₁/2
  have hlog : Real.log K ≤ lam1 / (2 * κ) := by
    have := Real.log_le_log hK0 hreg; rwa [Real.log_exp] at this
  have hhalf : lam1 / 2 ≤ lam1 - κ * Real.log K := by
    have : κ * Real.log K ≤ κ * (lam1 / (2 * κ)) := mul_le_mul_of_nonneg_left hlog hκ.le
    have e : κ * (lam1 / (2 * κ)) = lam1 / 2 := by field_simp
    linarith
  -- K/(a√K + b) ≥ √K/(a+b)
  have hden : 0 < a * Real.sqrt K + b := by positivity
  have hfrac : Real.sqrt K / (a + b) ≤ K / (a * Real.sqrt K + b) := by
    rw [div_le_div_iff₀ (by positivity) hden]
    nlinarith [mul_le_mul_of_nonneg_left hs1 hb.le]
  have hr := gain_ratio ha hb hK0 hsep
  calc lam1 / 2 * Real.sqrt K / (a + b) = lam1 / 2 * (Real.sqrt K / (a + b)) := by ring
    _ ≤ (lam1 - κ * Real.log K) * (K / (a * Real.sqrt K + b)) :=
        mul_le_mul hhalf hfrac (by positivity) (by linarith)
    _ = (lam1 - κ * Real.log K) * K / (a * Real.sqrt K + b) := by ring
    _ ≤ Ssep / ((a * Real.sqrt K + b) / K) := hr

end PGD
