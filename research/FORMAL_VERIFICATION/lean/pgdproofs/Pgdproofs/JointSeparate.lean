import Mathlib
import Pgdproofs.SearchPrice

/-!
# V010 — ricerca separata contro congiunta (congettura C1) e costo per bit della firma (H26)

* `max_sum_le_sum_max` (V010a): il massimo della somma sui passaggi è ≤ della somma dei massimi per passaggio:
  il ricevitore separato (somma dei massimi) gonfia sempre il rumore rispetto al congiunto.
* `excess_ratio`, `excess_ge`, `excess_eq_iff` (V010b): modello degli eccessi di rumore `e_sep = K u`,
  `e_joint = √K u`: rapporto `√K`, `e_sep ≥ e_joint`, uguaglianza se e solo se `K = 1`.
* `subgauss_max` (V010c): con la coda sub-gaussiana per cella come **ipotesi**
  (`P(X_c ≥ m + s) ≤ exp(-s²/(2σ²))`), il limite d'unione (V008a) dà
  `P(∃ c, X_c ≥ m + σ √(2 log(M/ε))) ≤ ε`.
* `bit_cost_ratio`, `bit_cost_pow2` (V010d, H26): con esponente di soglia `L(J) = log M + log J + c`:
  `L(J)/L(1) ≤ 1 + log J / log M`; con `J = 2^B`: `L = log M + B log 2 + c` (ogni bit costa `log 2`).

Lean certifica il modello (code e statistiche come ipotesi dichiarate), non il canale fisico.
-/

open Real MeasureTheory BigOperators

namespace PGD

/-- V010a: `max_c Σ_k X k c ≤ Σ_k max_c X k c` (insieme delle celle non vuoto). -/
theorem max_sum_le_sum_max {K M : ℕ} (hM : 0 < M) (X : Fin K → Fin M → ℝ) :
    (Finset.univ : Finset (Fin M)).sup' ⟨⟨0, hM⟩, Finset.mem_univ _⟩ (fun c => ∑ k, X k c)
      ≤ ∑ k, (Finset.univ : Finset (Fin M)).sup' ⟨⟨0, hM⟩, Finset.mem_univ _⟩ (fun c => X k c) := by
  apply Finset.sup'_le
  intro c _
  apply Finset.sum_le_sum
  intro k _
  exact Finset.le_sup' (fun c => X k c) (Finset.mem_univ c)

/-- V010b: `e_sep / e_joint = √K` con `e_sep = K u`, `e_joint = √K u`. -/
theorem excess_ratio {K u : ℝ} (hK : 1 ≤ K) (hu : 0 < u) : (K * u) / (Real.sqrt K * u) = Real.sqrt K := by
  have hK0 : 0 < K := by linarith
  have hs : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK0
  have hKK : K = Real.sqrt K * Real.sqrt K := (Real.mul_self_sqrt hK0.le).symm
  field_simp
  nth_rewrite 1 [hKK]
  ring

/-- V010b: `e_sep ≥ e_joint` per `K ≥ 1`. -/
theorem excess_ge {K u : ℝ} (hK : 1 ≤ K) (hu : 0 < u) : Real.sqrt K * u ≤ K * u := by
  have hs : Real.sqrt K ≤ K := by
    rw [Real.sqrt_le_left (by linarith)]
    nlinarith
  exact mul_le_mul_of_nonneg_right hs hu.le

/-- V010b: uguaglianza se e solo se `K = 1`. -/
theorem excess_eq_iff {K u : ℝ} (hK : 1 ≤ K) (hu : 0 < u) : K * u = Real.sqrt K * u ↔ K = 1 := by
  constructor
  · intro h
    have h1 : K = Real.sqrt K := mul_right_cancel₀ hu.ne' h
    have h2 : K ^ 2 = K := by
      nth_rewrite 1 [h1]
      exact Real.sq_sqrt (by linarith)
    have : K * (K - 1) = 0 := by nlinarith
    rcases mul_eq_zero.mp this with h3 | h3
    · linarith
    · linarith
  · intro h; subst h; simp

/-- V010c: massimo di `M` celle con coda sub-gaussiana (ipotesi per cella) e limite d'unione:
`P(∃ c, X_c ≥ m + σ √(2 log(M/ε))) ≤ ε`, per `0 < ε ≤ M`. -/
theorem subgauss_max {Ω : Type*} [MeasurableSpace Ω] (P : Measure Ω) {M : ℕ} (hM : 0 < M)
    (X : Fin M → Ω → ℝ) (m σ ε : ℝ) (hσ : 0 < σ) (hε : 0 < ε) (hεM : ε ≤ M)
    (htail : ∀ (c : Fin M) (s : ℝ), 0 ≤ s →
      P {ω | m + s ≤ X c ω} ≤ ENNReal.ofReal (Real.exp (-(s ^ 2) / (2 * σ ^ 2)))) :
    P (⋃ c, {ω | m + σ * Real.sqrt (2 * Real.log (M / ε)) ≤ X c ω}) ≤ ENNReal.ofReal ε := by
  have hMr : (0 : ℝ) < M := by exact_mod_cast hM
  set s := σ * Real.sqrt (2 * Real.log (M / ε)) with hs
  have hlog : 0 ≤ Real.log (M / ε) := Real.log_nonneg (by rw [le_div_iff₀ hε]; linarith)
  have hs0 : 0 ≤ s := by positivity
  have hexp : Real.exp (-(s ^ 2) / (2 * σ ^ 2)) = ε / M := by
    have : s ^ 2 = σ ^ 2 * (2 * Real.log (M / ε)) := by
      rw [hs, mul_pow, Real.sq_sqrt (by linarith)]
    rw [this]
    have e : -(σ ^ 2 * (2 * Real.log (M / ε))) / (2 * σ ^ 2) = -Real.log (M / ε) := by
      field_simp
    rw [e, Real.exp_neg, Real.exp_log (by positivity)]
    field_simp
  calc P (⋃ c, {ω | m + s ≤ X c ω})
      ≤ ∑ c, P {ω | m + s ≤ X c ω} := union_bound_fin P _
    _ ≤ ∑ _c : Fin M, ENNReal.ofReal (ε / M) := by
        apply Finset.sum_le_sum; intro c _; rw [← hexp]; exact htail c s hs0
    _ = ENNReal.ofReal ε := by
        rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
        rw [← ENNReal.ofReal_natCast, ← ENNReal.ofReal_mul hMr.le]
        congr 1
        field_simp

/-- V010d (H26): `L(J)/L(1) ≤ 1 + log J / log M` con `L(J) = log M + log J + c`. -/
theorem bit_cost_ratio {M J c : ℝ} (hM : 1 < M) (hJ : 1 ≤ J) (hc : 0 ≤ c) :
    (Real.log M + Real.log J + c) / (Real.log M + Real.log 1 + c) ≤ 1 + Real.log J / Real.log M := by
  have hlM : 0 < Real.log M := Real.log_pos hM
  have hlJ : 0 ≤ Real.log J := Real.log_nonneg hJ
  rw [Real.log_one, add_zero]
  have hD : 0 < Real.log M + c := by linarith
  have e : (Real.log M + Real.log J + c) / (Real.log M + c) = 1 + Real.log J / (Real.log M + c) := by
    field_simp; ring
  rw [e]
  have : Real.log J / (Real.log M + c) ≤ Real.log J / Real.log M :=
    div_le_div_of_nonneg_left hlJ hlM (by linarith)
  linarith

/-- V010d (H26): con `J = 2^B` l'esponente è `log M + B log 2 + c`: ogni bit costa `log 2`, indipendentemente da `B`. -/
theorem bit_cost_pow2 (M c : ℝ) (B : ℕ) :
    Real.log M + Real.log ((2 : ℝ) ^ B) + c = Real.log M + B * Real.log 2 + c := by
  rw [Real.log_pow]

end PGD
