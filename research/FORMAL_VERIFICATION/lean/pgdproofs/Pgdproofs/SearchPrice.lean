import Mathlib
import Pgdproofs.DopplerRate

/-!
# V008 — il prezzo della ricerca (T1, `MATHEMATICAL_DERIVATIONS/T1_prezzo_della_ricerca.md`)

Pezzi certificati della legge "l'energia d'aggancio cresce come log del numero di ipotesi" e della scala √K
del ricevitore congiunto.

* `union_bound_fin` (V008a): limite d'unione su una famiglia finita di eventi (le `M·J` celle di ricerca).
* `chernoff_exponent_pos`, `chernoff_exponent_ge` (V008b): l'esponente di Chernoff della coda di una somma di
  esponenziali, `f(δ) = δ - log(1+δ)`, è positivo e vale almeno `δ²/(2(1+δ))`.
* `union_threshold_nec`, `union_threshold_suff` (V008c): `M·e^{-n f} ≤ ε` se e solo se `n f ≥ log M + log(1/ε)`:
  il prezzo della ricerca cresce come `log M`.
* `sqrtK_min`, `sqrtK_double` (V008d): se la soglia è `λ K ≥ c √(nb K)`, la `λ` minima è `c √nb / √K`;
  raddoppiando `K` si divide per `√2` (−1,5 dB per raddoppio).
* `grid_freq_loss`, `grid_freq_project` (V008e): con scarto di frequenza `|d| ≤ s/2` su un blocco `T`, la potenza
  coerente garantita è `≥ 1 - π² s² T² / 12`; con il passo 0,06 Hz e blocchi da 59,7/6 s è `≥ 0,7`.

Lean certifica il modello (statistiche e code come ipotesi dichiarate), non il canale fisico.
-/

open Real MeasureTheory BigOperators

namespace PGD

/-- V008a: limite d'unione su `Fin M`. -/
theorem union_bound_fin {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) {M : ℕ} (A : Fin M → Set Ω) :
    μ (⋃ i, A i) ≤ ∑ i, μ (A i) :=
  measure_iUnion_fintype_le μ A

/-- V008b: l'esponente di Chernoff `δ - log(1+δ)` è positivo per `δ > 0`. -/
theorem chernoff_exponent_pos {δ : ℝ} (hδ : 0 < δ) : 0 < δ - Real.log (1 + δ) := by
  have h1 : (0 : ℝ) < 1 + δ := by linarith
  have h2 : 1 + δ ≠ 1 := by linarith
  have := Real.log_lt_sub_one_of_pos h1 h2
  linarith

/-- V008b: `δ - log(1+δ) ≥ δ² / (2(1+δ))` per `δ ≥ 0`. -/
theorem chernoff_exponent_ge {δ : ℝ} (hδ : 0 ≤ δ) :
    δ ^ 2 / (2 * (1 + δ)) ≤ δ - Real.log (1 + δ) := by
  -- g(x) = x - log(1+x) - x²/(2(1+x)) ha g(0)=0 e g'(x) = x²/(2(1+x)²) ≥ 0
  have key : ∀ x : ℝ, 0 ≤ x → x ^ 2 / (2 * (1 + x)) ≤ x - Real.log (1 + x) := by
    intro x hx
    -- log(1+x) ≤ x - x²/(2(1+x)) = x(2+x)/(2(1+x)); equivalently log y ≤ (y² - 1)/(2y) per y = 1+x ≥ 1
    set y := 1 + x with hy
    have hy1 : 1 ≤ y := by linarith
    have hypos : 0 < y := by linarith
    -- log y ≤ (y - 1/y)/2 per y ≥ 1: segue da log y = 2 log √y ≤ 2(√y - 1)... usiamo la forma integrale via monotonia
    have hlog : Real.log y ≤ (y - y⁻¹) / 2 := by
      -- h(t) = (t - 1/t)/2 - log t, h(1) = 0, h'(t) = (1 + 1/t²)/2 - 1/t = (t-1)²/(2t²) ≥ 0
      let h : ℝ → ℝ := fun t => (t - t⁻¹) / 2 - Real.log t
      have hmono : MonotoneOn h (Set.Ici 1) := by
        apply monotoneOn_of_deriv_nonneg (convex_Ici 1)
        · apply ContinuousOn.sub
          · apply ContinuousOn.div_const
            apply ContinuousOn.sub continuousOn_id
            apply ContinuousOn.inv₀ continuousOn_id
            intro t ht; simp only [Set.mem_Ici] at ht; exact ne_of_gt (lt_of_lt_of_le one_pos ht)
          · apply ContinuousOn.log continuousOn_id
            intro t ht; simp only [Set.mem_Ici] at ht; simp; linarith
        · intro t ht
          rw [interior_Ici] at ht
          simp only [Set.mem_Ioi] at ht
          have ht0 : t ≠ 0 := by linarith
          apply DifferentiableAt.differentiableWithinAt
          apply DifferentiableAt.sub
          · apply DifferentiableAt.div_const
            exact differentiableAt_id.sub (differentiableAt_inv ht0)
          · exact Real.differentiableAt_log ht0
        · intro t ht
          rw [interior_Ici] at ht
          simp only [Set.mem_Ioi] at ht
          have ht0 : t ≠ 0 := by linarith
          have hd : deriv h t = (1 + (t ^ 2)⁻¹) / 2 - t⁻¹ := by
            have h1 : HasDerivAt (fun t : ℝ => t - t⁻¹) (1 - (-(t ^ 2)⁻¹)) t :=
              (hasDerivAt_id t).sub (hasDerivAt_inv ht0)
            have h2 : HasDerivAt (fun t : ℝ => (t - t⁻¹) / 2) ((1 - (-(t ^ 2)⁻¹)) / 2) t :=
              h1.div_const 2
            have h3 : HasDerivAt h ((1 - (-(t ^ 2)⁻¹)) / 2 - t⁻¹) t :=
              h2.sub (Real.hasDerivAt_log ht0)
            rw [h3.deriv]; ring
          rw [hd]
          have htp : 0 < t := by linarith
          have : (1 + (t ^ 2)⁻¹) / 2 - t⁻¹ = (t - 1) ^ 2 / (2 * t ^ 2) := by
            field_simp; ring
          rw [this]; positivity
      have := hmono (Set.mem_Ici.mpr le_rfl) (Set.mem_Ici.mpr hy1) hy1
      simp only [h, inv_one, sub_self, zero_div, Real.log_one] at this
      linarith
    have e : y - y⁻¹ = (x ^ 2 + 2 * x) / (1 + x) := by
      rw [hy]; field_simp; ring
    have e2 : x - (x ^ 2 + 2 * x) / (1 + x) / 2 = x ^ 2 / (2 * (1 + x)) := by
      field_simp; ring
    rw [e] at hlog
    linarith
  exact key δ hδ

/-- V008c (necessità): se `M e^{-n f} ≤ ε` allora `n f ≥ log M - log ε`. -/
theorem union_threshold_nec {M ε nf : ℝ} (hM : 0 < M) (_hε : 0 < ε) (h : M * Real.exp (-nf) ≤ ε) :
    Real.log M - Real.log ε ≤ nf := by
  have hpos : 0 < M * Real.exp (-nf) := by positivity
  have := Real.log_le_log hpos h
  rw [Real.log_mul hM.ne' (Real.exp_pos _).ne', Real.log_exp] at this
  linarith

/-- V008c (sufficienza): se `n f ≥ log M + log(1/ε)` allora `M e^{-n f} ≤ ε`. -/
theorem union_threshold_suff {M ε nf : ℝ} (hM : 0 < M) (hε : 0 < ε)
    (h : Real.log M + Real.log (1 / ε) ≤ nf) : M * Real.exp (-nf) ≤ ε := by
  have h1 : Real.log (1 / ε) = -Real.log ε := by rw [one_div, Real.log_inv]
  rw [h1] at h
  have : M * Real.exp (-nf) ≤ M * Real.exp (-(Real.log M - Real.log ε)) := by
    apply mul_le_mul_of_nonneg_left _ hM.le
    exact Real.exp_le_exp.mpr (by linarith)
  have e : M * Real.exp (-(Real.log M - Real.log ε)) = ε := by
    rw [neg_sub, Real.exp_sub, Real.exp_log hε, Real.exp_log hM]
    field_simp
  linarith

/-- V008d: `λ K ≥ c √(nb K)` equivale a `λ ≥ c √nb / √K`. -/
theorem sqrtK_min {lam c nb K : ℝ} (hnb : 0 ≤ nb) (hK : 0 < K) :
    c * Real.sqrt (nb * K) ≤ lam * K ↔ c * Real.sqrt nb / Real.sqrt K ≤ lam := by
  have hsK : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK
  have hKK : K = Real.sqrt K * Real.sqrt K := (Real.mul_self_sqrt hK.le).symm
  rw [Real.sqrt_mul hnb, div_le_iff₀ hsK]
  constructor
  · intro h
    have : c * Real.sqrt nb * Real.sqrt K ≤ lam * Real.sqrt K * Real.sqrt K := by
      rw [mul_assoc lam, ← hKK]; linarith
    exact le_of_mul_le_mul_right this hsK
  · intro h
    have := mul_le_mul_of_nonneg_right h hsK.le
    rw [mul_assoc lam, ← hKK] at this
    linarith

/-- V008d: la soglia minima `c √nb / √K` si divide per `√2` raddoppiando `K`. -/
theorem sqrtK_double {c nb K : ℝ} (_hK : 0 < K) :
    c * Real.sqrt nb / Real.sqrt (2 * K) = c * Real.sqrt nb / Real.sqrt K / Real.sqrt 2 := by
  rw [Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 2)]
  rw [div_div, mul_comm (Real.sqrt K)]

/-- V008e: con varianza della fase non oltre quella di uno scarto `|d| ≤ s/2` (V007d: `π² d² T² / 3`),
la potenza coerente della media campionata è `≥ 1 - π² s² T² / 12` (via V007a). -/
theorem grid_freq_loss {n : ℕ} (hn : 0 < n) (φ : Fin n → ℝ) (c d s T : ℝ) (hd : |d| ≤ s / 2)
    (hV : (∑ k, (φ k - c) ^ 2) / n ≤ π ^ 2 * d ^ 2 * T ^ 2 / 3) :
    1 - π ^ 2 * s ^ 2 * T ^ 2 / 12 ≤ (‖∑ k, Complex.exp ((φ k : ℂ) * Complex.I)‖ / n) ^ 2 := by
  have h := coherence_sq_ge hn φ c
  have hd2 : d ^ 2 ≤ s ^ 2 / 4 := by
    have h0 : 0 ≤ |d| := abs_nonneg d
    have : |d| ^ 2 ≤ (s / 2) ^ 2 := pow_le_pow_left₀ h0 hd 2
    rw [sq_abs] at this; linarith
  have hp : 0 ≤ π ^ 2 * T ^ 2 := by positivity
  have : π ^ 2 * d ^ 2 * T ^ 2 / 3 ≤ π ^ 2 * s ^ 2 * T ^ 2 / 12 := by nlinarith
  linarith

/-- V008e (numero del progetto): passo 0,06 Hz, blocchi da 59,7/6 s: `1 - π² s² T² / 12 ≥ 0,7`. -/
theorem grid_freq_project : 0.7 ≤ 1 - π ^ 2 * (0.06 : ℝ) ^ 2 * (59.7 / 6) ^ 2 / 12 := by
  have := Real.pi_lt_d4
  have : 0 < π := Real.pi_pos
  nlinarith

end PGD
