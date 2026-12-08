import Mathlib
import Pgdproofs.Crossover

/-!
# V022 — togliere le ipotesi d'indipendenza dichiarate (V015d/e, V020a/d)

* `variance_sum_iid`, `second_moment_sum` (V022a): varianza / momento secondo della somma di `K` variabili
  indipendenti (iIndepFun) di media 0: `= K σ²` (scarica `V = Kσ²` di V015d).
* `fourth_moment_step`, `fourth_moment_sum` (V022b): momento quarto della somma di `K` indipendenti centrate con
  `E X² = σ²`, `E X⁴ = μ₄`: `E[(ΣX)⁴] = K μ₄ + 3K(K−1)σ⁴` (espansione con l'indipendenza).
* `fourth_le_CK2` e `separate_C1_iid` (V022c): `E[(ΣX)⁴] ≤ C K² σ⁴` con `C = max(3, μ₄/σ⁴)`; teorema C1 per il
  ricevitore separato (V015e) senza le due ipotesi sui momenti della somma (solo indipendenza + momenti finiti).
* `mgf_sum_le_pow`, `tail_sum_le` (V022d): mgf della somma di `K` indipendenti `≤ G^K` e coda di Chernoff
  `P(ΣY ≥ τ) ≤ e^{−θτ} G^K` (scarica l'ipotesi di V020d/e).
* `max_lt_measure` (V022e): `P(max_c X_c < t) = ∏_c P(X_c < t)` per celle indipendenti; con legge comune `F(t)^{Mp}`
  (scarica l'ipotesi di V020a, a meno di `P(X_c < t) ≤ 1 − e^{−t}`).
-/

open Real MeasureTheory ProbabilityTheory BigOperators Set

namespace PGD

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω}

/-- `f^k` integrabile se `f ∈ L⁴` e `k ≤ 4` (misura finita). -/
lemma int_pow_of_memLp4 [IsFiniteMeasure μ] {f : Ω → ℝ} (hf : MemLp f 4 μ) (hfm : Measurable f) {k : ℕ}
    (hk : k ≤ 4) : Integrable (fun ω => f ω ^ k) μ := by
  have hk' : MemLp f k μ := hf.mono_exponent (by exact_mod_cast hk)
  have h := hk'.integrable_norm_pow'
  refine h.mono' (hfm.pow_const k).aestronglyMeasurable (ae_of_all _ fun ω => ?_)
  simp [norm_pow]

/-- `E[S^a X^b] = E[S^a] E[X^b]` per `S ⟂ X`. -/
lemma indep_pow_mul {S X : Ω → ℝ} (hSX : IndepFun S X μ) (hS : Measurable S) (hX : Measurable X) (a b : ℕ) :
    ∫ ω, S ω ^ a * X ω ^ b ∂μ = (∫ ω, S ω ^ a ∂μ) * ∫ ω, X ω ^ b ∂μ := by
  have h := hSX.comp (measurable_id.pow_const a) (measurable_id.pow_const b)
  exact h.integral_fun_mul_eq_mul_integral (hS.pow_const a).aestronglyMeasurable (hX.pow_const b).aestronglyMeasurable

lemma int_pow_mul [IsFiniteMeasure μ] {S X : Ω → ℝ} (hSX : IndepFun S X μ) (hS : Measurable S) (hX : Measurable X)
    (hS4 : MemLp S 4 μ) (hX4 : MemLp X 4 μ) {a b : ℕ} (ha : a ≤ 4) (hb : b ≤ 4) :
    Integrable (fun ω => S ω ^ a * X ω ^ b) μ :=
  (hSX.comp (measurable_id.pow_const a) (measurable_id.pow_const b)).integrable_mul
    (int_pow_of_memLp4 hS4 hS ha) (int_pow_of_memLp4 hX4 hX hb)

/-- V022b (passo): `E[(S+X)⁴] = E S⁴ + 6 E S² E X² + E X⁴` per `S ⟂ X` centrate in `L⁴`. -/
theorem fourth_moment_step [IsProbabilityMeasure μ] {S X : Ω → ℝ} (hSX : IndepFun S X μ) (hS : Measurable S)
    (hX : Measurable X) (hS4 : MemLp S 4 μ) (hX4 : MemLp X 4 μ) (hS0 : ∫ ω, S ω ∂μ = 0)
    (hX0 : ∫ ω, X ω ∂μ = 0) :
    ∫ ω, (S ω + X ω) ^ 4 ∂μ
      = ∫ ω, S ω ^ 4 ∂μ + 6 * (∫ ω, S ω ^ 2 ∂μ) * (∫ ω, X ω ^ 2 ∂μ) + ∫ ω, X ω ^ 4 ∂μ := by
  have hA : Integrable (fun ω => S ω ^ 4 * X ω ^ 0) μ := int_pow_mul hSX hS hX hS4 hX4 (by norm_num) (by norm_num)
  have hB : Integrable (fun ω => 4 * (S ω ^ 3 * X ω ^ 1)) μ :=
    (int_pow_mul hSX hS hX hS4 hX4 (a := 3) (b := 1) (by norm_num) (by norm_num)).const_mul 4
  have hC : Integrable (fun ω => 6 * (S ω ^ 2 * X ω ^ 2)) μ :=
    (int_pow_mul hSX hS hX hS4 hX4 (a := 2) (b := 2) (by norm_num) (by norm_num)).const_mul 6
  have hD : Integrable (fun ω => 4 * (S ω ^ 1 * X ω ^ 3)) μ :=
    (int_pow_mul hSX hS hX hS4 hX4 (a := 1) (b := 3) (by norm_num) (by norm_num)).const_mul 4
  have hE : Integrable (fun ω => S ω ^ 0 * X ω ^ 4) μ := int_pow_mul hSX hS hX hS4 hX4 (by norm_num) (by norm_num)
  have hAB : Integrable (fun ω => S ω ^ 4 * X ω ^ 0 + 4 * (S ω ^ 3 * X ω ^ 1)) μ := hA.add hB
  have hABC : Integrable (fun ω => S ω ^ 4 * X ω ^ 0 + 4 * (S ω ^ 3 * X ω ^ 1) + 6 * (S ω ^ 2 * X ω ^ 2)) μ :=
    hAB.add hC
  have hABCD : Integrable (fun ω => S ω ^ 4 * X ω ^ 0 + 4 * (S ω ^ 3 * X ω ^ 1) + 6 * (S ω ^ 2 * X ω ^ 2)
      + 4 * (S ω ^ 1 * X ω ^ 3)) μ := hABC.add hD
  calc ∫ ω, (S ω + X ω) ^ 4 ∂μ
      = ∫ ω, (S ω ^ 4 * X ω ^ 0 + 4 * (S ω ^ 3 * X ω ^ 1) + 6 * (S ω ^ 2 * X ω ^ 2)
          + 4 * (S ω ^ 1 * X ω ^ 3) + S ω ^ 0 * X ω ^ 4) ∂μ := by
        congr 1; funext ω; ring
    _ = (∫ ω, S ω ^ 4 * X ω ^ 0 ∂μ) + 4 * (∫ ω, S ω ^ 3 * X ω ^ 1 ∂μ) + 6 * (∫ ω, S ω ^ 2 * X ω ^ 2 ∂μ)
          + 4 * (∫ ω, S ω ^ 1 * X ω ^ 3 ∂μ) + ∫ ω, S ω ^ 0 * X ω ^ 4 ∂μ := by
        rw [integral_add hABCD hE, integral_add hABC hD, integral_add hAB hC, integral_add hA hB,
          integral_const_mul, integral_const_mul, integral_const_mul]
    _ = _ := by
        rw [indep_pow_mul hSX hS hX 4 0, indep_pow_mul hSX hS hX 3 1, indep_pow_mul hSX hS hX 2 2,
          indep_pow_mul hSX hS hX 1 3, indep_pow_mul hSX hS hX 0 4]
        simp only [pow_zero, pow_one, integral_const, probReal_univ, smul_eq_mul, mul_one, hS0, hX0]
        ring

/-- Passo del secondo momento: `E[(S+X)²] = E S² + E X²` per `S ⟂ X` centrate in `L⁴`. -/
theorem second_moment_step [IsProbabilityMeasure μ] {S X : Ω → ℝ} (hSX : IndepFun S X μ) (hS : Measurable S)
    (hX : Measurable X) (hS4 : MemLp S 4 μ) (hX4 : MemLp X 4 μ) (hS0 : ∫ ω, S ω ∂μ = 0)
    (hX0 : ∫ ω, X ω ∂μ = 0) :
    ∫ ω, (S ω + X ω) ^ 2 ∂μ = ∫ ω, S ω ^ 2 ∂μ + ∫ ω, X ω ^ 2 ∂μ := by
  have hA : Integrable (fun ω => S ω ^ 2 * X ω ^ 0) μ := int_pow_mul hSX hS hX hS4 hX4 (by norm_num) (by norm_num)
  have hB : Integrable (fun ω => 2 * (S ω ^ 1 * X ω ^ 1)) μ :=
    (int_pow_mul hSX hS hX hS4 hX4 (a := 1) (b := 1) (by norm_num) (by norm_num)).const_mul 2
  have hC : Integrable (fun ω => S ω ^ 0 * X ω ^ 2) μ := int_pow_mul hSX hS hX hS4 hX4 (by norm_num) (by norm_num)
  have hAB : Integrable (fun ω => S ω ^ 2 * X ω ^ 0 + 2 * (S ω ^ 1 * X ω ^ 1)) μ := hA.add hB
  calc ∫ ω, (S ω + X ω) ^ 2 ∂μ
      = ∫ ω, (S ω ^ 2 * X ω ^ 0 + 2 * (S ω ^ 1 * X ω ^ 1) + S ω ^ 0 * X ω ^ 2) ∂μ := by
        congr 1; funext ω; ring
    _ = (∫ ω, S ω ^ 2 * X ω ^ 0 ∂μ) + 2 * (∫ ω, S ω ^ 1 * X ω ^ 1 ∂μ) + ∫ ω, S ω ^ 0 * X ω ^ 2 ∂μ := by
        rw [integral_add hAB hC, integral_add hA hB, integral_const_mul]
    _ = _ := by
        rw [indep_pow_mul hSX hS hX 2 0, indep_pow_mul hSX hS hX 1 1, indep_pow_mul hSX hS hX 0 2]
        simp only [pow_zero, pow_one, integral_const, probReal_univ, smul_eq_mul, mul_one, hS0, hX0]
        ring

/-- V022a/b: momenti della somma su un insieme finito di indici indipendenti, centrati, in `L⁴`. -/
theorem moments_sum [IsProbabilityMeasure μ] {ι : Type*} [DecidableEq ι] (X : ι → Ω → ℝ)
    (hm : ∀ i, Measurable (X i)) (hind : iIndepFun X μ) (h4 : ∀ i, MemLp (X i) 4 μ)
    (h0 : ∀ i, ∫ ω, X i ω ∂μ = 0) {σ2 m4 : ℝ} (h2 : ∀ i, ∫ ω, X i ω ^ 2 ∂μ = σ2)
    (hq : ∀ i, ∫ ω, X i ω ^ 4 ∂μ = m4) (s : Finset ι) :
    MemLp (fun ω => ∑ j ∈ s, X j ω) 4 μ ∧ ∫ ω, (∑ j ∈ s, X j ω) ∂μ = 0 ∧
      ∫ ω, (∑ j ∈ s, X j ω) ^ 2 ∂μ = s.card * σ2 ∧
      ∫ ω, (∑ j ∈ s, X j ω) ^ 4 ∂μ = s.card * m4 + 3 * s.card * (s.card - 1) * σ2 ^ 2 := by
  induction s using Finset.induction_on with
  | empty => simp
  | insert i s hi ih =>
    obtain ⟨hL, hE, hV, hQ⟩ := ih
    have hSm : Measurable (fun ω => ∑ j ∈ s, X j ω) := Finset.measurable_sum s fun j _ => hm j
    have hind' : IndepFun (fun ω => ∑ j ∈ s, X j ω) (X i) μ := by
      have := hind.indepFun_finsetSum_of_notMem hm hi
      convert this using 1; funext ω; simp [Finset.sum_apply]
    have e : ∀ ω, ∑ j ∈ insert i s, X j ω = (∑ j ∈ s, X j ω) + X i ω := by
      intro ω; rw [Finset.sum_insert hi, add_comm]
    simp_rw [e]
    have hc : ((insert i s).card : ℝ) = s.card + 1 := by rw [Finset.card_insert_of_notMem hi]; push_cast; ring
    refine ⟨hL.add (h4 i), ?_, ?_, ?_⟩
    · rw [integral_add (hL.integrable (by norm_num)) ((h4 i).integrable (by norm_num)), hE, h0 i, add_zero]
    · rw [second_moment_step hind' hSm (hm i) hL (h4 i) hE (h0 i), hV, h2 i, hc]; ring
    · rw [fourth_moment_step hind' hSm (hm i) hL (h4 i) hE (h0 i), hQ, hV, h2 i, hq i, hc]; ring

/-- V022b: `E[(Σ_{i<K} X_i)⁴] = K μ₄ + 3K(K−1)σ⁴`. -/
theorem fourth_moment_sum [IsProbabilityMeasure μ] {K : ℕ} (X : Fin K → Ω → ℝ) (hm : ∀ i, Measurable (X i))
    (hind : iIndepFun X μ) (h4 : ∀ i, MemLp (X i) 4 μ) (h0 : ∀ i, ∫ ω, X i ω ∂μ = 0) {σ2 m4 : ℝ}
    (h2 : ∀ i, ∫ ω, X i ω ^ 2 ∂μ = σ2) (hq : ∀ i, ∫ ω, X i ω ^ 4 ∂μ = m4) :
    ∫ ω, (∑ i, X i ω) ^ 4 ∂μ = K * m4 + 3 * K * (K - 1) * σ2 ^ 2 := by
  have := (moments_sum X hm hind h4 h0 h2 hq Finset.univ).2.2.2
  simpa using this

/-- V022a: `E[(Σ_{i<K} X_i)²] = K σ²`. -/
theorem second_moment_sum [IsProbabilityMeasure μ] {K : ℕ} (X : Fin K → Ω → ℝ) (hm : ∀ i, Measurable (X i))
    (hind : iIndepFun X μ) (h4 : ∀ i, MemLp (X i) 4 μ) (h0 : ∀ i, ∫ ω, X i ω ∂μ = 0) {σ2 m4 : ℝ}
    (h2 : ∀ i, ∫ ω, X i ω ^ 2 ∂μ = σ2) (hq : ∀ i, ∫ ω, X i ω ^ 4 ∂μ = m4) :
    ∫ ω, (∑ i, X i ω) ^ 2 ∂μ = K * σ2 := by
  have := (moments_sum X hm hind h4 h0 h2 hq Finset.univ).2.2.1
  simpa using this

/-- V022a (forma con la varianza di Mathlib): `Var(ΣX) = Σ Var(X_i)` per indipendenti in `L²`. -/
theorem variance_sum_iid [IsProbabilityMeasure μ] {K : ℕ} (X : Fin K → Ω → ℝ) (hm : ∀ i, Measurable (X i))
    (hind : iIndepFun X μ) (h2 : ∀ i, MemLp (X i) 2 μ) {v : ℝ} (hv : ∀ i, variance (X i) μ = v) :
    variance (∑ i, X i) μ = K * v := by
  rw [IndepFun.variance_sum (fun i _ => h2 i) (fun i _ j _ hij => hind.indepFun hij)]
  simp [hv]

/-- V022c: `K μ₄ + 3K(K−1)σ⁴ ≤ C K² σ⁴` con `C = max(3, μ₄/σ⁴)` (per `K ≥ 1`, `σ2 > 0`, `μ₄ ≥ 0`). -/
theorem fourth_le_CK2 {K σ2 m4 : ℝ} (hK : 1 ≤ K) (hσ : 0 < σ2) (hm4 : 0 ≤ m4) :
    K * m4 + 3 * K * (K - 1) * σ2 ^ 2 ≤ max 3 (m4 / σ2 ^ 2) * K ^ 2 * σ2 ^ 2 := by
  set C := max 3 (m4 / σ2 ^ 2)
  have hC3 : 3 ≤ C := le_max_left _ _
  have hCm : m4 / σ2 ^ 2 ≤ C := le_max_right _ _
  have hm : m4 ≤ C * σ2 ^ 2 := by rw [div_le_iff₀ (by positivity)] at hCm; linarith
  have hK0 : 0 ≤ K := by linarith
  have h1 : K * m4 ≤ K * (C * σ2 ^ 2) := mul_le_mul_of_nonneg_left hm hK0
  have hp : 0 ≤ K * (K - 1) * σ2 ^ 2 := mul_nonneg (mul_nonneg hK0 (by linarith)) (by positivity)
  have h2 := mul_le_mul_of_nonneg_right hC3 hp
  have e1 : 3 * (K * (K - 1) * σ2 ^ 2) = 3 * K * (K - 1) * σ2 ^ 2 := by ring
  have e2 : K * (C * σ2 ^ 2) + C * (K * (K - 1) * σ2 ^ 2) = C * K ^ 2 * σ2 ^ 2 := by ring
  linarith

/-- V022c: C1 per il ricevitore separato con sole ipotesi di indipendenza e momenti finiti delle registrazioni. -/
theorem separate_C1_iid [IsProbabilityMeasure μ] {K : ℕ} (hK : 1 ≤ K) (X : Fin K → Ω → ℝ)
    (hm : ∀ i, Measurable (X i)) (hind : iIndepFun X μ) (h4 : ∀ i, MemLp (X i) 4 μ)
    (h0 : ∀ i, ∫ ω, X i ω ∂μ = 0) {σ2 m4 c Δ : ℝ} (hσ : 0 < σ2) (h2 : ∀ i, ∫ ω, X i ω ^ 2 ∂μ = σ2)
    (hq : ∀ i, ∫ ω, X i ω ^ 4 ∂μ = m4) (hc : 0 ≤ c)
    (hcC : c ≤ 1 / (2 * Real.sqrt (max 3 (m4 / σ2 ^ 2)))) (hΔ : 0 ≤ Δ)
    (herr : μ.real {ω | 0 ≤ -(K * Δ) + ∑ i, X i ω} < (1 / (2 * Real.sqrt (max 3 (m4 / σ2 ^ 2))) - c) ^ 2) :
    c * Real.sqrt σ2 / Real.sqrt K < Δ := by
  obtain ⟨hL, hE, hV, hQ⟩ := moments_sum X hm hind h4 h0 h2 hq Finset.univ
  simp only [Finset.card_univ, Fintype.card_fin] at hV hQ
  have hKr : (1 : ℝ) ≤ K := by exact_mod_cast hK
  have hm4 : 0 ≤ m4 := by rw [← hq ⟨0, by omega⟩]; exact integral_nonneg fun ω => by positivity
  have hSm : Measurable (fun ω => ∑ i, X i ω) := Finset.measurable_sum _ fun i _ => hm i
  have hsσ : Real.sqrt σ2 ^ 2 = σ2 := Real.sq_sqrt hσ.le
  have hCpos : (0:ℝ) < max 3 (m4 / σ2 ^ 2) := lt_of_lt_of_le (by norm_num) (le_max_left _ _)
  apply separate_C1 (C := max 3 (m4 / σ2 ^ 2)) (σ := Real.sqrt σ2) (K := (K:ℝ)) μ (fun ω => ∑ i, X i ω) hSm
    (hL.integrable (by norm_num)) (int_pow_of_memLp4 hL hSm (by norm_num)) (int_pow_of_memLp4 hL hSm (by norm_num)) hE
    (by linarith : (0:ℝ) < K) (Real.sqrt_pos.mpr hσ) hCpos
  · rw [hV, hsσ]
  · rw [hQ, show Real.sqrt σ2 ^ 4 = σ2 ^ 2 by rw [show (4:ℕ) = 2 * 2 from rfl, pow_mul, hsσ]]
    exact fourth_le_CK2 hKr hσ hm4
  · exact hc
  · exact hcC
  · exact hΔ
  · exact herr

/-- V022d: mgf della somma di `K` indipendenti, ciascuna con mgf `≤ G`: `≤ G^K`. -/
theorem mgf_sum_le_pow [IsProbabilityMeasure μ] {K : ℕ} (Y : Fin K → Ω → ℝ) (hm : ∀ i, Measurable (Y i))
    (hind : iIndepFun Y μ) {θ G : ℝ} (hG : ∀ i, mgf (Y i) μ θ ≤ G) :
    mgf (∑ i, Y i) μ θ ≤ G ^ K := by
  rw [hind.mgf_sum hm Finset.univ]
  calc ∏ i, mgf (Y i) μ θ ≤ ∏ _i : Fin K, G :=
        Finset.prod_le_prod₀ (fun i _ => mgf_nonneg) (fun i _ => hG i)
    _ = G ^ K := by simp

/-- V022d: coda di Chernoff della somma: `P(ΣY ≥ τ) ≤ e^{−θτ} G^K` (θ ≥ 0, `e^{θY_i}` integrabili). -/
theorem tail_sum_le [IsProbabilityMeasure μ] {K : ℕ} (Y : Fin K → Ω → ℝ) (hm : ∀ i, Measurable (Y i))
    (hind : iIndepFun Y μ) {θ G τ : ℝ} (hθ : 0 ≤ θ) (hint : ∀ i, Integrable (fun ω => exp (θ * Y i ω)) μ)
    (hG : ∀ i, mgf (Y i) μ θ ≤ G) :
    μ.real {ω | τ ≤ (∑ i, Y i) ω} ≤ exp (-(θ * τ)) * G ^ K := by
  have hI : Integrable (fun ω => exp (θ * (∑ i, Y i) ω)) μ :=
    hind.integrable_exp_mul_sum hm (s := Finset.univ) (fun i _ => hint i)
  have h := measure_ge_le_exp_mul_mgf (X := ∑ i, Y i) τ hθ hI
  refine h.trans ?_
  rw [neg_mul]
  exact mul_le_mul_of_nonneg_left (mgf_sum_le_pow Y hm hind hG) (Real.exp_pos _).le

/-- V022e: `P(max_c X_c < t) = ∏_c P(X_c < t)` per celle indipendenti. -/
theorem max_lt_measure [IsProbabilityMeasure μ] {Mp : ℕ} (hMp : 0 < Mp) (X : Fin Mp → Ω → ℝ)
    (hm : ∀ c, Measurable (X c)) (hind : iIndepFun X μ) (t : ℝ) :
    μ {ω | Finset.univ.sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hMp⟩⟩) (fun c => X c ω) < t}
      = ∏ c, μ {ω | X c ω < t} := by
  have hset : {ω | Finset.univ.sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hMp⟩⟩) (fun c => X c ω) < t}
      = ⋂ c ∈ (Finset.univ : Finset (Fin Mp)), X c ⁻¹' (Iio t) := by
    ext ω; simp [Finset.sup'_lt_iff]
  rw [hset, hind.measure_inter_preimage_eq_mul Finset.univ (fun c _ => measurableSet_Iio)]
  rfl

/-- V022e: con legge comune `P(X_c < t) = F` per ogni cella: `P(max < t) = F^{Mp}`. -/
theorem max_lt_real_pow [IsProbabilityMeasure μ] {Mp : ℕ} (hMp : 0 < Mp) (X : Fin Mp → Ω → ℝ)
    (hm : ∀ c, Measurable (X c)) (hind : iIndepFun X μ) (t F : ℝ) (hF : ∀ c, μ.real {ω | X c ω < t} = F) :
    μ.real {ω | Finset.univ.sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hMp⟩⟩) (fun c => X c ω) < t} = F ^ Mp := by
  rw [measureReal_def, max_lt_measure hMp X hm hind t, ENNReal.toReal_prod]
  simp only [← measureReal_def, hF, Finset.prod_const, Finset.card_univ, Fintype.card_fin]

end PGD
