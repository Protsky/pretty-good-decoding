import Mathlib

/-!
# V025-ALG — S1b: parte puramente algebrica/analitica del diagramma di fase (nessuna dipendenza probabilistica)

Soglie in unità di `√(2 ln M)` al quadrato, con `K = M^α`:
`ρ_SM(α) = (1 − √(α/2))²` (somma dei massimi), `ρ_mid(α) = (1 − α)/2`, `ρ_opt(α) = (√(1+α) − √α)²` (regime basso).

* `gap_square`, `gap_nonneg`, `gap_eq_zero_iff` (V025-ALG a): `ρ_SM − ρ_mid = (√α − 1/√2)² ≥ 0`, nulla solo in `α = 1/2`.
* `tangent_half` (V025-ALG b): `ρ_SM` e `ρ_mid` hanno la stessa derivata (−1/2) in `α = 1/2`.
* `low_regime`, `low_regime_strict` (V025-ALG c): per `0 ≤ α ≤ 1/3`, `ρ_SM(α) ≥ ρ_opt(α)`, stretta per `α > 0`.
* `continuity_regimes` (V025-ALG d): `ρ_opt(1/3) = 1/3 = ρ_mid(1/3)`.
-/

open Real

namespace PGD

/-- V025a: `(1 − √(α/2))² − (1−α)/2 = (√α − 1/√2)²`. -/
theorem gap_square {α : ℝ} (hα : 0 ≤ α) :
    (1 - Real.sqrt (α / 2)) ^ 2 - (1 - α) / 2 = (Real.sqrt α - 1 / Real.sqrt 2) ^ 2 := by
  have h2 : (0:ℝ) < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
  have hs2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have hsa : Real.sqrt α ^ 2 = α := Real.sq_sqrt hα
  have hhalf : Real.sqrt (α / 2) = Real.sqrt α / Real.sqrt 2 := Real.sqrt_div' α (by norm_num)
  rw [hhalf]
  field_simp
  nlinarith [hs2, hsa]

theorem gap_nonneg {α : ℝ} (hα : 0 ≤ α) : (1 - α) / 2 ≤ (1 - Real.sqrt (α / 2)) ^ 2 := by
  have := gap_square hα
  nlinarith [sq_nonneg (Real.sqrt α - 1 / Real.sqrt 2)]

theorem gap_eq_zero_iff {α : ℝ} (hα : 0 ≤ α) :
    (1 - Real.sqrt (α / 2)) ^ 2 = (1 - α) / 2 ↔ α = 1 / 2 := by
  have hg := gap_square hα
  constructor
  · intro h
    have h0 : (Real.sqrt α - 1 / Real.sqrt 2) ^ 2 = 0 := by linarith
    have h1 : Real.sqrt α - 1 / Real.sqrt 2 = 0 := pow_eq_zero_iff two_ne_zero |>.mp h0
    have h1' : Real.sqrt α = 1 / Real.sqrt 2 := by linarith
    have := congrArg (· ^ 2) h1'
    rw [Real.sq_sqrt hα, div_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2)] at this
    linarith
  · intro h
    subst h
    rw [show (1 / 2 : ℝ) / 2 = (1 / 2) ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
    norm_num

/-- V025b: stessa derivata (−1/2) in `α = 1/2`. -/
theorem tangent_half :
    HasDerivAt (fun α : ℝ => (1 - Real.sqrt (α / 2)) ^ 2) (-1 / 2) (1 / 2) ∧
      HasDerivAt (fun α : ℝ => (1 - α) / 2) (-1 / 2) (1 / 2) := by
  constructor
  · have hd : HasDerivAt (fun α : ℝ => α / 2) (1 / 2) (1 / 2) := (hasDerivAt_id (1 / 2 : ℝ)).div_const 2
    have hq : (fun α : ℝ => α / 2) (1 / 2) ≠ 0 := by norm_num
    have hs := hd.sqrt hq
    have h4 : Real.sqrt ((fun α : ℝ => α / 2) (1 / 2)) = 1 / 2 := by
      show Real.sqrt ((1 / 2 : ℝ) / 2) = 1 / 2
      rw [show (1 / 2 : ℝ) / 2 = (1 / 2) ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
    rw [h4] at hs
    have h6 := ((hasDerivAt_const (1 / 2 : ℝ) (1 : ℝ)).sub hs).pow 2
    convert h6 using 1
    have h4' : Real.sqrt ((1 / 2 : ℝ) / 2) = 1 / 2 := h4
    simp only [Pi.sub_apply, h4']
    norm_num
  · have := ((hasDerivAt_const (1 / 2 : ℝ) (1 : ℝ)).sub (hasDerivAt_id (1 / 2 : ℝ))).div_const 2
    convert this using 1
    all_goals norm_num

/-- V025c: per `0 ≤ α ≤ 1/3`, `ρ_opt(α) ≤ ρ_SM(α)`. -/
theorem low_regime {α : ℝ} (hα : 0 ≤ α) (h3 : α ≤ 1 / 3) :
    (Real.sqrt (1 + α) - Real.sqrt α) ^ 2 ≤ (1 - Real.sqrt (α / 2)) ^ 2 := by
  set a := Real.sqrt α with ha
  set r := Real.sqrt 2 with hr
  have ha0 : 0 ≤ a := Real.sqrt_nonneg _
  have ha2 : a ^ 2 = α := Real.sq_sqrt hα
  have hr2 : r ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have hr0 : 0 < r := Real.sqrt_pos.mpr (by norm_num)
  have hr1 : 1.41 < r := by
    rw [hr, show (1.41 : ℝ) = Real.sqrt (1.41 ^ 2) by rw [Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  have hr3 : r < 1.42 := by
    rw [hr, show (1.42 : ℝ) = Real.sqrt (1.42 ^ 2) by rw [Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  have ha58 : a ≤ 0.58 := by nlinarith
  have hhalf : Real.sqrt (α / 2) = a / r := Real.sqrt_div' α (by norm_num)
  rw [hhalf]
  -- base di sinistra ≥ 0
  have hB2 : 0 ≤ Real.sqrt (1 + α) - a := by
    have : Real.sqrt α ≤ Real.sqrt (1 + α) := Real.sqrt_le_sqrt (by linarith)
    linarith
  -- √(1+α) ≤ 1 + a − a/r
  have hT : 0 ≤ 1 + a - a / r := by
    have : a / r ≤ a := div_le_self ha0 (by linarith)
    linarith
  have hsq : 1 + α ≤ (1 + a - a / r) ^ 2 := by
    rw [← ha2]
    have e : (1 + a - a / r) ^ 2 * r ^ 2 = (r + a * (r - 1)) ^ 2 := by field_simp; ring
    have key : 2 * (1 + a ^ 2) ≤ (r + a * (r - 1)) ^ 2 := by nlinarith [mul_nonneg ha0 ha0]
    have : (1 + a ^ 2) * r ^ 2 ≤ (1 + a - a / r) ^ 2 * r ^ 2 := by rw [e, hr2]; linarith
    exact le_of_mul_le_mul_right this (by positivity)
  have hsqrt : Real.sqrt (1 + α) ≤ 1 + a - a / r := by
    calc Real.sqrt (1 + α) ≤ Real.sqrt ((1 + a - a / r) ^ 2) := Real.sqrt_le_sqrt hsq
      _ = 1 + a - a / r := Real.sqrt_sq hT
  have hbase : Real.sqrt (1 + α) - a ≤ 1 - a / r := by linarith
  exact pow_le_pow_left₀ hB2 hbase 2

/-- V025c: stretta per `0 < α ≤ 1/3`. -/
theorem low_regime_strict {α : ℝ} (hα : 0 < α) (h3 : α ≤ 1 / 3) :
    (Real.sqrt (1 + α) - Real.sqrt α) ^ 2 < (1 - Real.sqrt (α / 2)) ^ 2 := by
  set a := Real.sqrt α with ha
  set r := Real.sqrt 2 with hr
  have ha0 : 0 < a := Real.sqrt_pos.mpr hα
  have ha2 : a ^ 2 = α := Real.sq_sqrt hα.le
  have hr2 : r ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have hr0 : 0 < r := Real.sqrt_pos.mpr (by norm_num)
  have hr1 : 1.41 < r := by
    rw [hr, show (1.41 : ℝ) = Real.sqrt (1.41 ^ 2) by rw [Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  have hr3 : r < 1.42 := by
    rw [hr, show (1.42 : ℝ) = Real.sqrt (1.42 ^ 2) by rw [Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  have ha58 : a ≤ 0.58 := by nlinarith
  have hhalf : Real.sqrt (α / 2) = a / r := Real.sqrt_div' α (by norm_num)
  rw [hhalf]
  have hB2 : 0 ≤ Real.sqrt (1 + α) - a := by
    have : Real.sqrt α ≤ Real.sqrt (1 + α) := Real.sqrt_le_sqrt (by linarith)
    linarith
  have hT : 0 ≤ 1 + a - a / r := by
    have : a / r ≤ a := div_le_self ha0.le (by linarith)
    linarith
  have hsq : 1 + α < (1 + a - a / r) ^ 2 := by
    rw [← ha2]
    have e : (1 + a - a / r) ^ 2 * r ^ 2 = (r + a * (r - 1)) ^ 2 := by field_simp; ring
    have key : 2 * (1 + a ^ 2) < (r + a * (r - 1)) ^ 2 := by nlinarith [mul_pos ha0 ha0]
    have : (1 + a ^ 2) * r ^ 2 < (1 + a - a / r) ^ 2 * r ^ 2 := by rw [e, hr2]; linarith
    exact lt_of_mul_lt_mul_right this (by positivity)
  have hsqrt : Real.sqrt (1 + α) < 1 + a - a / r := by
    calc Real.sqrt (1 + α) < Real.sqrt ((1 + a - a / r) ^ 2) := Real.sqrt_lt_sqrt (by linarith) hsq
      _ = 1 + a - a / r := Real.sqrt_sq hT
  have hbase : Real.sqrt (1 + α) - a < 1 - a / r := by linarith
  exact pow_lt_pow_left₀ hbase hB2 (by norm_num)

/-- V025d: continuità dei regimi in `α = 1/3`: `ρ_opt(1/3) = 1/3 = ρ_mid(1/3)`. -/
theorem continuity_regimes :
    (Real.sqrt (1 + 1 / 3) - Real.sqrt (1 / 3)) ^ 2 = 1 / 3 ∧ (1 - (1 / 3 : ℝ)) / 2 = 1 / 3 := by
  refine ⟨?_, by norm_num⟩
  have h : Real.sqrt (1 + 1 / 3 : ℝ) = 2 * Real.sqrt (1 / 3) := by
    rw [show (1 + 1 / 3 : ℝ) = 2 ^ 2 * (1 / 3) by norm_num, Real.sqrt_mul (by norm_num), Real.sqrt_sq (by norm_num)]
  rw [h, show 2 * Real.sqrt (1 / 3 : ℝ) - Real.sqrt (1 / 3) = Real.sqrt (1 / 3) by ring,
    Real.sq_sqrt (by norm_num)]

end PGD
