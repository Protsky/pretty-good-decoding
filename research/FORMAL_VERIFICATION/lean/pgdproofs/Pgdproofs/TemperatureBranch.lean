import Mathlib
import Pgdproofs.MaxSumPhaseAlg

/-!
# V027 — S1c: ramo ad alta temperatura (algebra della derivazione euristica §7.1 di `S1b_TEOREMA.md`)

Solo algebra reale; importa `MaxSumPhaseAlg` (anch'esso solo algebra). Le disuguaglianze sugli esponenti da cui si parte
(confronto fra il guadagno del segnale e le fluttuazioni della funzione di partizione a temperatura `c`) **non sono
dimostrate qui**: sono il punto di partenza euristico della §7.1.

* `branch_from_exponents` (V027a): per `c > 0`,
  `α + 2c√ρ − 1 ≥ α/2 + c² − 1/2 ⇔ √ρ ≥ c/2 + (1−α)/(4c)`.
* `branch_amgm`, `branch_min_eq`, `branch_min_unique` (V027b): per `α < 1`, `c/2 + (1−α)/(4c) ≥ √((1−α)/2)` per ogni
  `c > 0`, con uguaglianza solo in `c* = √((1−α)/2)`.
* `branch_opt_eq_mid` (V027c): il minimo `ρ` ammesso dal ramo è `(1−α)/2 = ρ_mid`; a `c*` vale `c* = √ρ` (θ* = μ).
* `branch_validity` (V027d): `c* ≤ 1/√2` per `α ∈ [0,1)`.
* `frozen_gap` (V027e): `ρ_SM(α) − (√((1−α)/2))² = (√α − 1/√2)²` per `0 ≤ α ≤ 1` (con V025-ALG a).
-/

open Real

namespace PGD

/-- V027a: equivalenza fra la disuguaglianza sugli esponenti e la forma `√ρ ≥ c/2 + (1−α)/(4c)` (`s = √ρ`). -/
theorem branch_from_exponents {α s c : ℝ} (hc : 0 < c) :
    α / 2 + c ^ 2 - 1 / 2 ≤ α + 2 * c * s - 1 ↔ c / 2 + (1 - α) / (4 * c) ≤ s := by
  have e : c / 2 + (1 - α) / (4 * c) = (2 * c ^ 2 + (1 - α)) / (4 * c) := by field_simp; ring
  rw [e, div_le_iff₀ (by positivity)]
  constructor <;> intro h <;> nlinarith

/-- V027b: AM-GM: `c/2 + (1−α)/(4c) ≥ √((1−α)/2)`. -/
theorem branch_amgm {α c : ℝ} (hα : α < 1) (hc : 0 < c) :
    Real.sqrt ((1 - α) / 2) ≤ c / 2 + (1 - α) / (4 * c) := by
  set k := (1 - α) / 2 with hk
  have hk0 : 0 < k := by rw [hk]; linarith
  have hs2 : Real.sqrt k ^ 2 = k := Real.sq_sqrt hk0.le
  have e : c / 2 + (1 - α) / (4 * c) = (c ^ 2 + k) / (2 * c) := by rw [hk]; field_simp; ring
  rw [e, le_div_iff₀ (by positivity)]
  nlinarith [sq_nonneg (c - Real.sqrt k)]

/-- V027b: il minimo è raggiunto in `c* = √((1−α)/2)`. -/
theorem branch_min_eq {α : ℝ} (hα : α < 1) :
    Real.sqrt ((1 - α) / 2) / 2 + (1 - α) / (4 * Real.sqrt ((1 - α) / 2)) = Real.sqrt ((1 - α) / 2) := by
  have hk0 : 0 < (1 - α) / 2 := by linarith
  have hs : 0 < Real.sqrt ((1 - α) / 2) := Real.sqrt_pos.mpr hk0
  have hs2 : Real.sqrt ((1 - α) / 2) ^ 2 = (1 - α) / 2 := Real.sq_sqrt hk0.le
  field_simp
  nlinarith [hs2]

/-- V027b: unicità del minimo. -/
theorem branch_min_unique {α c : ℝ} (hα : α < 1) (hc : 0 < c)
    (h : c / 2 + (1 - α) / (4 * c) = Real.sqrt ((1 - α) / 2)) : c = Real.sqrt ((1 - α) / 2) := by
  set k := (1 - α) / 2 with hk
  have hk0 : 0 < k := by rw [hk]; linarith
  have hs2 : Real.sqrt k ^ 2 = k := Real.sq_sqrt hk0.le
  have e : c / 2 + (1 - α) / (4 * c) = (c ^ 2 + k) / (2 * c) := by rw [hk]; field_simp; ring
  rw [e, div_eq_iff (by positivity)] at h
  have : (c - Real.sqrt k) ^ 2 = 0 := by nlinarith
  have := pow_eq_zero_iff two_ne_zero |>.mp this
  linarith

/-- V027c: il ramo ammette `ρ` solo se `ρ ≥ (1−α)/2`; il valore `(1−α)/2` è raggiunto con `c* = √ρ`. -/
theorem branch_opt_eq_mid {α ρ c : ℝ} (hα : α < 1) (hρ : 0 ≤ ρ) (hc : 0 < c)
    (h : c / 2 + (1 - α) / (4 * c) ≤ Real.sqrt ρ) : (1 - α) / 2 ≤ ρ := by
  have h1 := (branch_amgm hα hc).trans h
  have h2 : Real.sqrt ((1 - α) / 2) ^ 2 ≤ Real.sqrt ρ ^ 2 := pow_le_pow_left₀ (Real.sqrt_nonneg _) h1 2
  rwa [Real.sq_sqrt (by linarith), Real.sq_sqrt hρ] at h2

/-- V027c: con `ρ = (1−α)/2` e `c* = √ρ` la disuguaglianza del ramo vale con uguaglianza (θ* = μ). -/
theorem branch_opt_attained {α : ℝ} (hα : α < 1) :
    Real.sqrt ((1 - α) / 2) / 2 + (1 - α) / (4 * Real.sqrt ((1 - α) / 2)) = Real.sqrt ((1 - α) / 2) :=
  branch_min_eq hα

/-- V027d: `c* = √((1−α)/2) ≤ 1/√2` per `0 ≤ α`. -/
theorem branch_validity {α : ℝ} (hα0 : 0 ≤ α) : Real.sqrt ((1 - α) / 2) ≤ 1 / Real.sqrt 2 := by
  have : Real.sqrt ((1 - α) / 2) ≤ Real.sqrt (1 / 2) := Real.sqrt_le_sqrt (by linarith)
  rwa [Real.sqrt_div' 1 (by norm_num), Real.sqrt_one] at this

/-- V027e: `ρ_SM(α) − (√((1−α)/2))² = (√α − 1/√2)²` per `0 ≤ α ≤ 1`. -/
theorem frozen_gap {α : ℝ} (hα0 : 0 ≤ α) (hα1 : α ≤ 1) :
    (1 - Real.sqrt (α / 2)) ^ 2 - Real.sqrt ((1 - α) / 2) ^ 2 = (Real.sqrt α - 1 / Real.sqrt 2) ^ 2 := by
  rw [Real.sq_sqrt (by linarith)]
  exact gap_square hα0

end PGD
