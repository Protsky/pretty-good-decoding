import Mathlib
import Pgdproofs.SearchPrice

/-!
# V011 — coda di Chernoff per somme di esponenziali (toglie l'ipotesi sulle code di V008/V010)

In V008c e V010c la coda di una cella di ricerca era un'ipotesi dichiarata. Qui la si dimostra per il modello del
ricevitore: la statistica di una cella sotto solo rumore è la somma di `n` blocchi non coerenti, ciascuno con legge
esponenziale di media 1 (`expMeasure 1` di Mathlib), indipendenti.

* `chernoff_general` (V011a): `P(X ≥ a) ≤ e^{-t a} · E[e^{tX}]` per `t ≥ 0` (Mathlib `measure_ge_le_exp_mul_mgf`).
* `exp_mgf_integral`, `mgf_expMeasure_one` (V011b): per `t < 1`, `E[e^{tX}] = 1/(1-t)` se `X ~ Exp(1)`.
* `mgf_sum_exp` (V011c): somma di `n` esponenziali indipendenti: `E[e^{tS}] = (1/(1-t))^n`.
* `tail_sum_exp` (V011d): `P(S ≥ n(1+δ)) ≤ exp(-n(δ - log(1+δ)))` (scelta `t = δ/(1+δ)`), cioè esattamente
  l'esponente `chernoff_exponent` di V008b; con `union_bound_fin` dà la soglia di ricerca senza ipotesi sulle code.
-/

open Real MeasureTheory ProbabilityTheory BigOperators Set

namespace PGD

/-- V011a: limite di Chernoff generico. -/
theorem chernoff_general {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (X : Ω → ℝ) {t : ℝ} (ht : 0 ≤ t) (a : ℝ) (h_int : Integrable (fun ω => exp (t * X ω)) μ) :
    μ.real {ω | a ≤ X ω} ≤ exp (-t * a) * mgf X μ t :=
  measure_ge_le_exp_mul_mgf a ht h_int

/-- V011b (integrale): `∫_0^∞ e^{tx} e^{-x} dx = 1/(1-t)` per `t < 1`. -/
theorem exp_mgf_integral {t : ℝ} (ht : t < 1) :
    ∫ x in Ioi (0:ℝ), exp (t * x) * exp (-x) = 1 / (1 - t) := by
  have h : ∀ x : ℝ, exp (t * x) * exp (-x) = exp ((t - 1) * x) := by
    intro x; rw [← Real.exp_add]; ring_nf
  simp_rw [h]
  rw [integral_exp_mul_Ioi (by linarith) 0, mul_zero, Real.exp_zero, neg_div, ← div_neg, neg_sub]

/-- La densità di `expMeasure 1`, come funzione reale: `x ↦ 1_{x ≥ 0} e^{-x}`. -/
lemma gammaPDF_one_one_toReal (x : ℝ) :
    (gammaPDF 1 1 x).toReal = (Ici (0:ℝ)).indicator (fun x => exp (-x)) x := by
  by_cases hx : 0 ≤ x
  · rw [indicator_of_mem (show x ∈ Ici (0:ℝ) from hx), gammaPDF_eq]
    simp only [hx, ite_true]
    simp only [Real.one_rpow, Real.Gamma_one, div_one, sub_self, Real.rpow_zero, mul_one, one_mul]
    exact ENNReal.toReal_ofReal (Real.exp_pos _).le
  · rw [indicator_of_notMem (show x ∉ Ici (0:ℝ) from hx), gammaPDF_eq]
    simp only [hx, ite_false]
    simp

/-- V011b: funzione generatrice dei momenti della legge esponenziale di media 1. -/
theorem mgf_expMeasure_one {t : ℝ} (ht : t < 1) : mgf id (expMeasure 1) t = 1 / (1 - t) := by
  have hm : Measurable (gammaPDF 1 1) := (measurable_gammaPDFReal 1 1).ennreal_ofReal
  rw [mgf, expMeasure, gammaMeasure,
    integral_withDensity_eq_integral_toReal_smul hm (ae_of_all _ fun x => ENNReal.ofReal_lt_top)]
  have hf : (fun x : ℝ => (gammaPDF 1 1 x).toReal • exp (t * id x))
      = (Ici (0:ℝ)).indicator (fun x => exp (t * x) * exp (-x)) := by
    funext x
    rw [gammaPDF_one_one_toReal, smul_eq_mul, id]
    by_cases hx : 0 ≤ x
    · rw [indicator_of_mem (show x ∈ Ici (0:ℝ) from hx), indicator_of_mem (show x ∈ Ici (0:ℝ) from hx)]
      ring
    · rw [indicator_of_notMem (show x ∉ Ici (0:ℝ) from hx), indicator_of_notMem (show x ∉ Ici (0:ℝ) from hx)]
      ring
  rw [hf, integral_indicator measurableSet_Ici, integral_Ici_eq_integral_Ioi, exp_mgf_integral ht]

/-- `e^{tX}` è integrabile per `X ~ Exp(1)` e `t < 1` (la sua media è `1/(1-t) ≠ 0`). -/
lemma integrable_exp_expMeasure_one {t : ℝ} (ht : t < 1) :
    Integrable (fun x => exp (t * x)) (expMeasure 1) := by
  apply Integrable.of_integral_ne_zero
  have := mgf_expMeasure_one ht
  rw [mgf] at this
  simp only [id] at this
  rw [this]
  have : (0:ℝ) < 1 - t := by linarith
  positivity

/-- V011c: somma di `n` esponenziali di media 1 indipendenti: `E[e^{tS}] = (1/(1-t))^n`. -/
theorem mgf_sum_exp {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} {n : ℕ}
    (X : Fin n → Ω → ℝ) (hmeas : ∀ i, Measurable (X i)) (hind : iIndepFun X μ)
    (hlaw : ∀ i, μ.map (X i) = expMeasure 1) {t : ℝ} (ht : t < 1) :
    mgf (∑ i, X i) μ t = (1 / (1 - t)) ^ n := by
  rw [hind.mgf_sum hmeas Finset.univ]
  have : ∀ i, mgf (X i) μ t = 1 / (1 - t) := by
    intro i
    rw [← mgf_id_map (hmeas i).aemeasurable, hlaw i, mgf_expMeasure_one ht]
  simp [this]

/-- V011d: coda di Chernoff della somma di `n` esponenziali: `P(S ≥ n(1+δ)) ≤ exp(-n(δ - log(1+δ)))`. -/
theorem tail_sum_exp {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {n : ℕ}
    (X : Fin n → Ω → ℝ) (hmeas : ∀ i, Measurable (X i)) (hind : iIndepFun X μ)
    (hlaw : ∀ i, μ.map (X i) = expMeasure 1) {δ : ℝ} (hδ : 0 < δ) :
    μ.real {ω | n * (1 + δ) ≤ (∑ i, X i) ω} ≤ exp (-(n * (δ - Real.log (1 + δ)))) := by
  have h1 : (0:ℝ) < 1 + δ := by linarith
  set t := δ / (1 + δ) with ht_def
  have ht0 : 0 ≤ t := by positivity
  have ht1 : t < 1 := by rw [ht_def, div_lt_one h1]; linarith
  have hint : Integrable (fun ω => exp (t * (∑ i, X i) ω)) μ := by
    have := hind.integrable_exp_mul_sum (t := t) hmeas (s := Finset.univ) (fun i _ => by
      have hi := integrable_exp_expMeasure_one ht1
      rw [← hlaw i] at hi
      exact (integrable_map_measure (by fun_prop) (hmeas i).aemeasurable).1 hi)
    simpa using this
  have hc := chernoff_general μ (∑ i, X i) ht0 (n * (1 + δ)) hint
  rw [mgf_sum_exp X hmeas hind hlaw ht1] at hc
  have h1t : 1 / (1 - t) = 1 + δ := by
    rw [ht_def]; field_simp; ring
  have hta : t * (n * (1 + δ)) = n * δ := by
    rw [ht_def]; field_simp
  rw [h1t, neg_mul, hta] at hc
  have hp : (1 + δ) ^ n = exp (n * Real.log (1 + δ)) := by
    rw [← Real.exp_log (pow_pos h1 n), Real.log_pow]
  rw [hp, ← Real.exp_add] at hc
  calc μ.real {ω | n * (1 + δ) ≤ (∑ i, X i) ω} ≤ exp (-(n * δ) + n * Real.log (1 + δ)) := hc
    _ = exp (-(n * (δ - Real.log (1 + δ)))) := by ring_nf

end PGD
