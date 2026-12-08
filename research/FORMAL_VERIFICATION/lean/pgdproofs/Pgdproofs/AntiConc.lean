import Mathlib
import Pgdproofs.SeparateLimit

/-!
# V015 — anti-concentrazione: sotto ~√K deviazioni standard il ricevitore separato sbaglia con probabilità costante

Chiude (con ipotesi sui momenti dichiarate) il criterio "Δ ≥ c/√K" lasciato come ipotesi in V014e.

* `pz_integral`, `sq_le_of_forall` (V015a): Paley–Zygmund senza Cauchy–Schwarz: per `Z ≥ 0`, `s ≥ 0`,
  `(E Z − s)² ≤ E[Z²]·P(Z > s)` (se `E Z ≥ s`).
* `abs_moment_lower` (V015b): sostituto di Hölder: `E|X| ≥ V·√(V/Q)` con `V = E X²`, `Q ≥ E X⁴`
  (da `x² ≤ (2/3)u|x| + x⁴/(3u²)`).
* `anticoncentration` (V015c): per `X` di media 0, `E X² = V > 0`, `E X⁴ ≤ Q`, `0 ≤ a ≤ B := V√(V/Q)/2`:
  `P(X ≥ a) ≥ (B − a)²/V`.
* `anticonc_sum` (V015d): se `V = Kσ²` e `Q ≤ C·K²σ⁴` (vale per somme di `K` termini indipendenti, `C = 3 + curtosi`;
  qui **ipotesi dichiarata**) e `a ≤ c√K σ` con `c ≤ 1/(2√C)`, allora `P(X ≥ a) ≥ (1/(2√C) − c)²`.
* `separate_C1` (V015e, teorema finale C1 per il ricevitore separato): con `D = Σ_k (Y'_k − Y_k) = −KΔ + X`
  (profilo sbagliato meno giusto), se l'errore `P(D ≥ 0)` è `< (1/(2√C) − c)²` allora `Δ > cσ/√K`; insieme al
  limite V014d sull'eccesso dà `λ ≥ λ₁ − log K/(2θn)`.

Ipotesi residue (dichiarate negli enunciati): varianza per registrazione `σ² > 0` della differenza dei massimi
(per il massimo di `M` esponenziali vale `Σ 1/i² ≥ 1`, rappresentazione di Rényi, non formalizzata), quarto momento
`≤ C K² σ⁴` (indipendenza fra registrazioni, non formalizzata), modello gaussiano del segnale (V012/V014).
-/

open Real MeasureTheory ProbabilityTheory BigOperators Set

namespace PGD

/-- Passo reale: se `A ≤ B/(2u) + u·P/2` per ogni `u > 0`, con `A ≥ 0`, `B ≥ 0`, `P ≥ 0`, allora `A² ≤ B·P`. -/
theorem sq_le_of_forall {A B P : ℝ} (hA : 0 ≤ A) (hB : 0 ≤ B) (hP : 0 ≤ P)
    (h : ∀ u : ℝ, 0 < u → A ≤ B / (2 * u) + u * P / 2) : A ^ 2 ≤ B * P := by
  rcases hA.eq_or_lt with h0 | hApos
  · rw [← h0]; nlinarith
  rcases hP.eq_or_lt with hP0 | hPpos
  · -- P = 0: A ≤ B/(2u) per ogni u, impossibile per u grande con A > 0
    exfalso
    have h1 := h ((B + 1) / A) (by positivity)
    rw [← hP0, mul_zero, zero_div, add_zero] at h1
    have e : B / (2 * ((B + 1) / A)) = A * B / (2 * (B + 1)) := by field_simp
    rw [e] at h1
    have : A * B / (2 * (B + 1)) < A := by rw [div_lt_iff₀ (by positivity)]; nlinarith
    linarith
  · have := h (A / P) (div_pos hApos hPpos)
    have e1 : A / P * P / 2 = A / 2 := by field_simp
    have e2 : B / (2 * (A / P)) = B * P / (2 * A) := by field_simp
    rw [e1, e2] at this
    have : A / 2 ≤ B * P / (2 * A) := by linarith
    rw [le_div_iff₀ (by positivity)] at this
    nlinarith

/-- V015a: Paley–Zygmund (forma integrale, senza Cauchy–Schwarz). -/
theorem pz_integral {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (Z : Ω → ℝ) (hZm : Measurable Z) (_hZ0 : ∀ ω, 0 ≤ Z ω) (hZi : Integrable Z μ)
    (hZ2 : Integrable (fun ω => Z ω ^ 2) μ) {s : ℝ} (hs : 0 ≤ s) (hEs : s ≤ ∫ ω, Z ω ∂μ) :
    (∫ ω, Z ω ∂μ - s) ^ 2 ≤ (∫ ω, Z ω ^ 2 ∂μ) * μ.real {ω | s < Z ω} := by
  have hset : MeasurableSet {ω | s < Z ω} := measurableSet_lt measurable_const hZm
  apply sq_le_of_forall (by linarith) (integral_nonneg fun ω => by positivity) measureReal_nonneg
  intro u hu
  have hpt : ∀ ω, Z ω ≤ s + Z ω ^ 2 / (2 * u) + {ω | s < Z ω}.indicator (fun _ => u / 2) ω := by
    intro ω
    have hq : 0 ≤ Z ω ^ 2 / (2 * u) := by positivity
    by_cases h : s < Z ω
    · rw [indicator_of_mem (show ω ∈ {ω | s < Z ω} from h)]
      have : Z ω ≤ Z ω ^ 2 / (2 * u) + u / 2 := by
        rw [div_add_div _ _ (by positivity) (by norm_num), le_div_iff₀ (by positivity)]
        nlinarith [sq_nonneg (Z ω - u)]
      linarith
    · rw [indicator_of_notMem (show ω ∉ {ω | s < Z ω} from h)]; have := not_lt.mp h; linarith
  have i1 : Integrable (fun ω => s + Z ω ^ 2 / (2 * u)) μ := (integrable_const s).add (hZ2.div_const _)
  have i2 : Integrable (fun ω => {ω | s < Z ω}.indicator (fun _ => u / 2) ω) μ :=
    (integrable_const _).indicator hset
  have hint : Integrable (fun ω => s + Z ω ^ 2 / (2 * u) + {ω | s < Z ω}.indicator (fun _ => u / 2) ω) μ :=
    i1.add i2
  have hI : ∫ ω, (s + Z ω ^ 2 / (2 * u) + {ω | s < Z ω}.indicator (fun _ => u / 2) ω) ∂μ
      = s + (∫ ω, Z ω ^ 2 ∂μ) / (2 * u) + μ.real {ω | s < Z ω} * (u / 2) := by
    rw [integral_add i1 i2, integral_add (integrable_const s) (hZ2.div_const _), integral_const, integral_div,
      integral_indicator_const _ hset]
    simp [smul_eq_mul]
  have := integral_mono hZi hint hpt
  rw [hI] at this
  have e : μ.real {ω | s < Z ω} * (u / 2) = u * μ.real {ω | s < Z ω} / 2 := by ring
  rw [e] at this
  linarith

/-- Passo reale di V015b: da `V ≤ (2/3)uA + Q/(3u²)` per ogni `u > 0` segue `V·√(V/Q) ≤ A`. -/
theorem holder_step {A V Q : ℝ} (hV : 0 < V) (hQ : 0 < Q)
    (h : ∀ u : ℝ, 0 < u → V ≤ 2 / 3 * u * A + Q / (3 * u ^ 2)) : V * Real.sqrt (V / Q) ≤ A := by
  set u := Real.sqrt (Q / V) with hu
  have hu0 : 0 < u := Real.sqrt_pos.mpr (div_pos hQ hV)
  have hu2 : u ^ 2 = Q / V := Real.sq_sqrt (div_pos hQ hV).le
  have h1 := h u hu0
  have h2 : Q / (3 * u ^ 2) = V / 3 := by rw [hu2]; field_simp
  rw [h2] at h1
  have h3 : V ≤ u * A := by linarith
  have h4 : Real.sqrt (V / Q) * u = 1 := by
    rw [hu, ← Real.sqrt_mul (div_pos hV hQ).le]; rw [show V / Q * (Q / V) = 1 by field_simp]; simp
  have hs0 : 0 ≤ Real.sqrt (V / Q) := Real.sqrt_nonneg _
  calc V * Real.sqrt (V / Q) ≤ (u * A) * Real.sqrt (V / Q) := mul_le_mul_of_nonneg_right h3 hs0
    _ = A * (Real.sqrt (V / Q) * u) := by ring
    _ = A := by rw [h4, mul_one]

/-- V015b: `E|X| ≥ V·√(V/Q)` con `V = E X²`, `E X⁴ ≤ Q`. -/
theorem abs_moment_lower {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (X : Ω → ℝ) (hXi : Integrable X μ) (hX2 : Integrable (fun ω => X ω ^ 2) μ)
    (hX4 : Integrable (fun ω => X ω ^ 4) μ) {Q : ℝ} (hQ : 0 < Q) (hQ4 : ∫ ω, X ω ^ 4 ∂μ ≤ Q)
    (hV : 0 < ∫ ω, X ω ^ 2 ∂μ) :
    (∫ ω, X ω ^ 2 ∂μ) * Real.sqrt ((∫ ω, X ω ^ 2 ∂μ) / Q) ≤ ∫ ω, |X ω| ∂μ := by
  apply holder_step hV hQ
  intro u hu
  have hpt : ∀ ω, X ω ^ 2 ≤ 2 / 3 * u * |X ω| + X ω ^ 4 / (3 * u ^ 2) := by
    intro ω
    have ht : 0 ≤ |X ω| := abs_nonneg _
    have e2 : X ω ^ 2 = |X ω| ^ 2 := (sq_abs _).symm
    have e4 : X ω ^ 4 = |X ω| ^ 4 := by rw [show (4:ℕ) = 2 * 2 from rfl, pow_mul, pow_mul, sq_abs]
    rw [e2, e4, ← sub_nonneg]
    have : 2 / 3 * u * |X ω| + |X ω| ^ 4 / (3 * u ^ 2) - |X ω| ^ 2
        = |X ω| * (|X ω| - u) ^ 2 * (|X ω| + 2 * u) / (3 * u ^ 2) := by field_simp; ring
    rw [this]; positivity
  have hint : Integrable (fun ω => 2 / 3 * u * |X ω| + X ω ^ 4 / (3 * u ^ 2)) μ :=
    (hXi.abs.const_mul _).add (hX4.div_const _)
  have := integral_mono hX2 hint hpt
  rw [integral_add (hXi.abs.const_mul _) (hX4.div_const _), integral_const_mul, integral_div] at this
  have : (∫ ω, X ω ^ 4 ∂μ) / (3 * u ^ 2) ≤ Q / (3 * u ^ 2) := by gcongr
  linarith

/-- V015c: anti-concentrazione per una variabile di media 0. -/
theorem anticoncentration {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (X : Ω → ℝ) (hXm : Measurable X) (hXi : Integrable X μ) (hX2 : Integrable (fun ω => X ω ^ 2) μ)
    (hX4 : Integrable (fun ω => X ω ^ 4) μ) (hmean : ∫ ω, X ω ∂μ = 0) {Q a : ℝ} (hQ : 0 < Q)
    (hQ4 : ∫ ω, X ω ^ 4 ∂μ ≤ Q) (hV : 0 < ∫ ω, X ω ^ 2 ∂μ) (ha : 0 ≤ a)
    (haB : a ≤ (∫ ω, X ω ^ 2 ∂μ) * Real.sqrt ((∫ ω, X ω ^ 2 ∂μ) / Q) / 2) :
    ((∫ ω, X ω ^ 2 ∂μ) * Real.sqrt ((∫ ω, X ω ^ 2 ∂μ) / Q) / 2 - a) ^ 2 / (∫ ω, X ω ^ 2 ∂μ)
      ≤ μ.real {ω | a ≤ X ω} := by
  set V := ∫ ω, X ω ^ 2 ∂μ
  set B := V * Real.sqrt (V / Q) / 2
  set Z : Ω → ℝ := fun ω => max (X ω) 0
  have hZm : Measurable Z := hXm.max measurable_const
  have hZi : Integrable Z μ := hXi.sup (integrable_const 0)
  have hZ2 : Integrable (fun ω => Z ω ^ 2) μ :=
    hX2.mono (by fun_prop) (ae_of_all _ fun ω => by
      simp only [Real.norm_eq_abs, Z]
      rw [abs_of_nonneg (sq_nonneg _), abs_of_nonneg (sq_nonneg _)]
      rcases le_total (X ω) 0 with h | h
      · rw [max_eq_right h]; nlinarith [sq_nonneg (X ω)]
      · rw [max_eq_left h])
  -- E Z = E|X|/2 ≥ B
  have hEZ : ∫ ω, Z ω ∂μ = (∫ ω, |X ω| ∂μ) / 2 := by
    have : ∀ ω, Z ω = (|X ω| + X ω) / 2 := by
      intro ω; simp only [Z]
      rcases le_total (X ω) 0 with h | h
      · rw [max_eq_right h, abs_of_nonpos h]; ring
      · rw [max_eq_left h, abs_of_nonneg h]; ring
    simp_rw [this]
    rw [integral_div, integral_add hXi.abs hXi, hmean, add_zero]
  have hA := abs_moment_lower μ X hXi hX2 hX4 hQ hQ4 hV
  have hEZB : B ≤ ∫ ω, Z ω ∂μ := by rw [hEZ]; simp only [B]; linarith
  have hpz := pz_integral μ Z hZm (fun ω => le_max_right _ _) hZi hZ2 ha (haB.trans hEZB)
  -- E Z² ≤ V
  have hZ2V : ∫ ω, Z ω ^ 2 ∂μ ≤ V := by
    apply integral_mono hZ2 hX2
    intro ω; simp only [Z]
    rcases le_total (X ω) 0 with h | h
    · rw [max_eq_right h]; nlinarith [sq_nonneg (X ω)]
    · rw [max_eq_left h]
  -- {s < Z} ⊆ {a ≤ X}
  have hsub : μ.real {ω | a < Z ω} ≤ μ.real {ω | a ≤ X ω} := by
    refine measureReal_mono (fun ω hω => ?_) (measure_ne_top _ _)
    simp only [Set.mem_ofPred_eq, Z] at hω ⊢
    rcases le_total (X ω) 0 with h | h
    · rw [max_eq_right h] at hω; linarith
    · rw [max_eq_left h] at hω; linarith
  have hBa : 0 ≤ B - a := by linarith
  have h1 : (B - a) ^ 2 ≤ (∫ ω, Z ω ∂μ - a) ^ 2 := by
    apply pow_le_pow_left₀ hBa; linarith
  have h2 : (∫ ω, Z ω ∂μ - a) ^ 2 ≤ V * μ.real {ω | a ≤ X ω} :=
    hpz.trans (mul_le_mul hZ2V hsub measureReal_nonneg hV.le)
  rw [div_le_iff₀ hV]; nlinarith

/-- V015d: specializzazione a una somma di `K` registrazioni (`V = Kσ²`, `Q ≤ C K² σ⁴`, ipotesi dichiarate). -/
theorem anticonc_sum {V Q K σ C a c : ℝ} (hK : 0 < K) (hσ : 0 < σ) (hC : 0 < C) (hVdef : V = K * σ ^ 2)
    (hQ : 0 < Q) (hQC : Q ≤ C * K ^ 2 * σ ^ 4) (ha : 0 ≤ a) (hc : 0 ≤ c)
    (hcC : c ≤ 1 / (2 * Real.sqrt C)) (hac : a ≤ c * Real.sqrt K * σ) :
    a ≤ V * Real.sqrt (V / Q) / 2 ∧ (1 / (2 * Real.sqrt C) - c) ^ 2 ≤ (V * Real.sqrt (V / Q) / 2 - a) ^ 2 / V := by
  have hV : 0 < V := by rw [hVdef]; positivity
  have hsK := Real.sqrt_pos.mpr hK
  have hsC := Real.sqrt_pos.mpr hC
  -- V √(V/Q) / 2 ≥ √K σ /(2√C)
  have hB : Real.sqrt K * σ / (2 * Real.sqrt C) ≤ V * Real.sqrt (V / Q) / 2 := by
    have h1 : V / (C * K ^ 2 * σ ^ 4) ≤ V / Q := div_le_div_of_nonneg_left hV.le hQ hQC
    have h2 : Real.sqrt (V / (C * K ^ 2 * σ ^ 4)) ≤ Real.sqrt (V / Q) := Real.sqrt_le_sqrt h1
    have h3 : Real.sqrt (V / (C * K ^ 2 * σ ^ 4)) = 1 / (Real.sqrt C * Real.sqrt K * σ) := by
      rw [hVdef]
      have : K * σ ^ 2 / (C * K ^ 2 * σ ^ 4) = (1 / (Real.sqrt C * Real.sqrt K * σ)) ^ 2 := by
        rw [div_pow, mul_pow, mul_pow, Real.sq_sqrt hC.le, Real.sq_sqrt hK.le]; field_simp
      rw [this, Real.sqrt_sq (by positivity)]
    rw [h3] at h2
    have h4 : V * (1 / (Real.sqrt C * Real.sqrt K * σ)) = Real.sqrt K * σ / Real.sqrt C := by
      rw [hVdef]; field_simp; rw [Real.sq_sqrt hK.le]
    have : V * (1 / (Real.sqrt C * Real.sqrt K * σ)) ≤ V * Real.sqrt (V / Q) :=
      mul_le_mul_of_nonneg_left h2 hV.le
    rw [h4] at this
    have e : Real.sqrt K * σ / (2 * Real.sqrt C) = Real.sqrt K * σ / Real.sqrt C / 2 := by ring
    rw [e]; linarith
  have hcs : c * Real.sqrt K * σ ≤ Real.sqrt K * σ / (2 * Real.sqrt C) := by
    have := mul_le_mul_of_nonneg_right hcC (by positivity : (0:ℝ) ≤ Real.sqrt K * σ)
    calc c * Real.sqrt K * σ = c * (Real.sqrt K * σ) := by ring
      _ ≤ 1 / (2 * Real.sqrt C) * (Real.sqrt K * σ) := this
      _ = Real.sqrt K * σ / (2 * Real.sqrt C) := by ring
  refine ⟨by linarith, ?_⟩
  -- (B − a) ≥ √K σ (1/(2√C) − c) ≥ 0
  have hge : Real.sqrt K * σ * (1 / (2 * Real.sqrt C) - c) ≤ V * Real.sqrt (V / Q) / 2 - a := by
    have : Real.sqrt K * σ * (1 / (2 * Real.sqrt C) - c) = Real.sqrt K * σ / (2 * Real.sqrt C) - c * Real.sqrt K * σ := by
      ring
    rw [this]; linarith
  have hnn : 0 ≤ Real.sqrt K * σ * (1 / (2 * Real.sqrt C) - c) := by
    apply mul_nonneg (by positivity); linarith
  have hsq := pow_le_pow_left₀ hnn hge 2
  rw [le_div_iff₀ hV]
  have eV : (Real.sqrt K * σ * (1 / (2 * Real.sqrt C) - c)) ^ 2 = (1 / (2 * Real.sqrt C) - c) ^ 2 * V := by
    rw [hVdef, mul_pow, mul_pow, Real.sq_sqrt hK.le]; ring
  rw [eV] at hsq; exact hsq

/-- V015e (teorema C1 per il ricevitore separato). `D = −KΔ + X` con `X` di media 0, varianza `Kσ²`, quarto momento
`≤ C K² σ⁴`. Se l'errore `P(D ≥ 0)` è minore di `p₀ = (1/(2√C) − c)²` (con `0 ≤ c ≤ 1/(2√C)`) allora il vantaggio
per registrazione supera `cσ/√K`. -/
theorem separate_C1 {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (X : Ω → ℝ) (hXm : Measurable X) (hXi : Integrable X μ) (hX2 : Integrable (fun ω => X ω ^ 2) μ)
    (hX4 : Integrable (fun ω => X ω ^ 4) μ) (hmean : ∫ ω, X ω ∂μ = 0) {K σ C c Δ : ℝ} (hK : 0 < K) (hσ : 0 < σ)
    (hC : 0 < C) (hVdef : ∫ ω, X ω ^ 2 ∂μ = K * σ ^ 2) (hQC : ∫ ω, X ω ^ 4 ∂μ ≤ C * K ^ 2 * σ ^ 4)
    (hc : 0 ≤ c) (hcC : c ≤ 1 / (2 * Real.sqrt C)) (hΔ : 0 ≤ Δ)
    (herr : μ.real {ω | 0 ≤ -(K * Δ) + X ω} < (1 / (2 * Real.sqrt C) - c) ^ 2) :
    c * σ / Real.sqrt K < Δ := by
  by_contra hcon0
  have hcon := not_lt.mp hcon0
  have hsK := Real.sqrt_pos.mpr hK
  set a := K * Δ
  have ha : 0 ≤ a := by positivity
  have hac : a ≤ c * Real.sqrt K * σ := by
    have : K * Δ ≤ K * (c * σ / Real.sqrt K) := mul_le_mul_of_nonneg_left hcon hK.le
    have e : K * (c * σ / Real.sqrt K) = c * Real.sqrt K * σ := by
      field_simp; rw [Real.sq_sqrt hK.le]; ring
    linarith
  have hQ : 0 < C * K ^ 2 * σ ^ 4 := by positivity
  obtain ⟨haB, hp⟩ := anticonc_sum hK hσ hC hVdef hQ le_rfl ha hc hcC hac
  have hV : 0 < ∫ ω, X ω ^ 2 ∂μ := by rw [hVdef]; positivity
  have hanti := anticoncentration μ X hXm hXi hX2 hX4 hmean hQ hQC hV ha haB
  have hset : {ω | 0 ≤ -(K * Δ) + X ω} = {ω | a ≤ X ω} := by
    ext ω; simp only [Set.mem_ofPred_eq, a]; constructor <;> intro h <;> linarith
  rw [hset] at herr
  linarith

end PGD
