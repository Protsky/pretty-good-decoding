import Mathlib
import Pgdproofs.OscillatorLaw

/-!
# V024 — S1: un ago in K pagliai (limite d'impossibilità col secondo momento del rapporto di verosimiglianza)

Modello gaussiano: per registrazione `M` celle iid `N(0,1)` sotto H0; sotto H1 una cella uniforme ha media `μ`.
Rapporto di verosimiglianza per registrazione `L = (1/M) Σ_c exp(μX_c − μ²/2)`; con `K` registrazioni indipendenti
`L_K = ∏_k L^{(k)}`.

* `cell_mean_one`, `cell_sq_mean` (V024a): `E₀[e^{μX−μ²/2}] = 1`, `E₀[e^{2(μX−μ²/2)}] = e^{μ²}` (mgf gaussiana).
* `second_moment_one` (V024b): `E₀[L²] = 1 + (e^{μ²} − 1)/M` (indipendenza delle celle per i termini incrociati).
* `second_moment_K` (V024c): `E₀[L_K²] = (1 + (e^{μ²}−1)/M)^K` (indipendenza fra registrazioni).
* `chi2_le_of_small`, `impossibility_tv` (V024d): se `K(e^{μ²}−1)/M ≤ δ` allora `χ² = E₀[L_K²] − 1 ≤ e^δ − 1`; con la
  disuguaglianza di Le Cam `TV ≤ √χ²/2` (ipotesi dichiarata): `TV ≤ √(e^δ−1)/2`: nessun test distingue H0 da H1.
* `boundary_cond`, `log_one_add_ge`, `boundary_large_K`, `boundary_small_K` (V024e): impossibile se
  `μ² ≤ log(1 + δM/K)`; regimi: `K ≥ M` basta `μ² ≤ (δM/K)/(1+δ)`; `K ≤ δM` basta `μ² ≤ log(δM/K)`.
* `max_vs_lr` (V024f): il test "massimo poi somma" richiede `μ² ≥ A²M²/K` (V021c); con il confine del rapporto di
  verosimiglianza `μ² ≤ δM/K` il rapporto di potenza è `≥ A²M/δ` (cresce come `M` nel regime `K ≥ M`).
-/

open Real MeasureTheory ProbabilityTheory BigOperators Set

namespace PGD

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω}

/-- `e^{tX}` integrabile per `X ~ N(0,1)`. -/
lemma int_exp_gauss {X : Ω → ℝ} (hX : Measurable X) (hl : μ.map X = gaussianReal 0 1) (t : ℝ) :
    Integrable (fun ω => exp (t * X ω)) μ := by
  have hi : Integrable (fun x => exp (t * x)) (gaussianReal 0 1) := integrable_exp_mul_gaussianReal t
  rw [← hl] at hi
  exact (integrable_map_measure (by fun_prop) hX.aemeasurable).1 hi

/-- V024a: `E₀[e^{μX − μ²/2}] = 1`. -/
theorem cell_mean_one {X : Ω → ℝ} (hX : Measurable X) (hl : μ.map X = gaussianReal 0 1) (m : ℝ) :
    ∫ ω, exp (m * X ω - m ^ 2 / 2) ∂μ = 1 := by
  have e : ∀ ω, exp (m * X ω - m ^ 2 / 2) = exp (-(m ^ 2 / 2)) * exp (m * X ω) := by
    intro ω; rw [← Real.exp_add]; ring_nf
  simp_rw [e]
  rw [integral_const_mul]
  have hm : mgf X μ m = exp (0 * m + (1 : NNReal) * m ^ 2 / 2) := mgf_gaussianReal ⟨hX.aemeasurable, hl⟩ m
  have : ∫ ω, exp (m * X ω) ∂μ = exp (m ^ 2 / 2) := by
    rw [← mgf, hm]; congr 1; push_cast; ring
  rw [this, ← Real.exp_add]; simp

/-- V024a: `E₀[(e^{μX − μ²/2})²] = e^{μ²}`. -/
theorem cell_sq_mean {X : Ω → ℝ} (hX : Measurable X) (hl : μ.map X = gaussianReal 0 1) (m : ℝ) :
    ∫ ω, exp (m * X ω - m ^ 2 / 2) * exp (m * X ω - m ^ 2 / 2) ∂μ = exp (m ^ 2) := by
  have e : ∀ ω, exp (m * X ω - m ^ 2 / 2) * exp (m * X ω - m ^ 2 / 2) = exp (-(m ^ 2)) * exp ((2 * m) * X ω) := by
    intro ω; rw [← Real.exp_add, ← Real.exp_add]; ring_nf
  simp_rw [e]
  rw [integral_const_mul]
  have hm : mgf X μ (2 * m) = exp (0 * (2 * m) + (1 : NNReal) * (2 * m) ^ 2 / 2) :=
    mgf_gaussianReal ⟨hX.aemeasurable, hl⟩ (2 * m)
  have : ∫ ω, exp ((2 * m) * X ω) ∂μ = exp (2 * m ^ 2) := by
    rw [← mgf, hm]; congr 1; push_cast; ring
  rw [this, ← Real.exp_add]; congr 1; ring

/-- V024b: `E₀[L²] = 1 + (e^{μ²} − 1)/M`, celle indipendenti `N(0,1)`. -/
theorem second_moment_one [IsProbabilityMeasure μ] {M : ℕ} (hM : 0 < M) (X : Fin M → Ω → ℝ)
    (hm : ∀ c, Measurable (X c)) (hind : iIndepFun X μ) (hl : ∀ c, μ.map (X c) = gaussianReal 0 1) (m : ℝ) :
    ∫ ω, ((1 / M) * ∑ c, exp (m * X c ω - m ^ 2 / 2)) ^ 2 ∂μ = 1 + (exp (m ^ 2) - 1) / M := by
  set Z : Fin M → Ω → ℝ := fun c ω => exp (m * X c ω - m ^ 2 / 2)
  have hZm : ∀ c, Measurable (Z c) := fun c => ((hm c).const_mul m |>.sub_const _).exp
  have hZi : ∀ c, Integrable (Z c) μ := by
    intro c
    have := (int_exp_gauss (hm c) (hl c) m).const_mul (exp (-(m ^ 2 / 2)))
    refine this.congr (ae_of_all _ fun ω => ?_)
    simp only [Z]; rw [← Real.exp_add]; ring_nf
  have hpair : ∀ c d, Integrable (fun ω => Z c ω * Z d ω) μ ∧
      ∫ ω, Z c ω * Z d ω ∂μ = 1 + if c = d then exp (m ^ 2) - 1 else 0 := by
    intro c d
    by_cases hcd : c = d
    · subst hcd
      refine ⟨?_, ?_⟩
      · have := (int_exp_gauss (hm c) (hl c) (2 * m)).const_mul (exp (-(m ^ 2)))
        refine this.congr (ae_of_all _ fun ω => ?_)
        simp only [Z]; rw [← Real.exp_add, ← Real.exp_add]; ring_nf
      · rw [if_pos rfl, cell_sq_mean (hm c) (hl c) m]; ring
    · have hI : IndepFun (Z c) (Z d) μ :=
        (hind.indepFun hcd).comp ((measurable_id.const_mul m).sub_const _).exp
          ((measurable_id.const_mul m).sub_const _).exp
      refine ⟨hI.integrable_mul (hZi c) (hZi d), ?_⟩
      rw [if_neg hcd, hI.integral_fun_mul_eq_mul_integral (hZm c).aestronglyMeasurable (hZm d).aestronglyMeasurable]
      simp only [Z]
      rw [cell_mean_one (hm c) (hl c) m, cell_mean_one (hm d) (hl d) m]; ring
  have hMr : (0 : ℝ) < M := by exact_mod_cast hM
  have expand : ∀ ω, ((1 / M) * ∑ c, Z c ω) ^ 2 = (1 / M) ^ 2 * ∑ c, ∑ d, Z c ω * Z d ω := by
    intro ω; rw [mul_pow, sq (∑ c, Z c ω), Finset.sum_mul_sum]
  simp_rw [show (fun ω => ((1 / (M:ℝ)) * ∑ c, exp (m * X c ω - m ^ 2 / 2)) ^ 2)
      = fun ω => ((1 / M) * ∑ c, Z c ω) ^ 2 from rfl]
  simp_rw [expand]
  rw [integral_const_mul, integral_finsetSum _ (fun c _ => integrable_finsetSum _ (fun d _ => (hpair c d).1))]
  simp_rw [integral_finsetSum _ (fun d _ => (hpair _ d).1)]
  simp only [fun c d => (hpair c d).2]
  rw [Finset.sum_congr rfl (fun c _ => by rw [Finset.sum_add_distrib, Finset.sum_ite_eq])]
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, mul_one, Finset.mem_univ, if_true]
  field_simp

/-- V024c: `E₀[L_K²] = (E₀[L²])^K` per registrazioni indipendenti (prodotto di funzioni indipendenti). -/
theorem second_moment_K [IsProbabilityMeasure μ] {K : ℕ} (Y : Fin K → Ω → ℝ) (hm : ∀ k, Measurable (Y k))
    (hind : iIndepFun Y μ) {a : ℝ} (ha : ∀ k, ∫ ω, Y k ω ^ 2 ∂μ = a) :
    ∫ ω, (∏ k, Y k ω) ^ 2 ∂μ = a ^ K := by
  have hind2 : iIndepFun (fun k ω => Y k ω ^ 2) μ := hind.comp (fun _ x => x ^ 2) (fun _ => measurable_id.pow_const 2)
  have e : ∀ ω, (∏ k, Y k ω) ^ 2 = ∏ k, Y k ω ^ 2 := fun ω => by rw [Finset.prod_pow]
  simp_rw [e]
  rw [hind2.integral_fun_prod_eq_prod_integral (fun k => ((hm k).pow_const 2).aestronglyMeasurable)]
  simp [ha]

/-- V024d: se `K x ≤ δ` (`x = (e^{μ²}−1)/M ≥ 0`) allora `(1+x)^K − 1 ≤ e^δ − 1`. -/
theorem chi2_le_of_small {x δ : ℝ} {K : ℕ} (hx : 0 ≤ x) (h : K * x ≤ δ) : (1 + x) ^ K - 1 ≤ exp δ - 1 := by
  have h1 : (1 + x) ^ K ≤ exp x ^ K := pow_le_pow_left₀ (by linarith) (by linarith [Real.add_one_le_exp x]) K
  have h2 : exp x ^ K = exp (K * x) := by rw [← Real.exp_nat_mul]
  have h3 : exp (K * x) ≤ exp δ := Real.exp_le_exp.mpr h
  linarith

/-- V024d: con Le Cam (`TV ≤ √χ²/2`, ipotesi dichiarata) la distanza in variazione totale è `≤ √(e^δ−1)/2`. -/
theorem impossibility_tv {tv chi2 δ : ℝ} (hlc : tv ≤ Real.sqrt chi2 / 2) (hchi : chi2 ≤ exp δ - 1) :
    tv ≤ Real.sqrt (exp δ - 1) / 2 := by
  have : Real.sqrt chi2 ≤ Real.sqrt (exp δ - 1) := Real.sqrt_le_sqrt hchi
  linarith

/-- V024e: `μ² ≤ log(1 + δM/K)` implica `K(e^{μ²} − 1)/M ≤ δ`. -/
theorem boundary_cond {m2 δ M K : ℝ} (hM : 0 < M) (hK : 0 < K) (hδ : 0 ≤ δ)
    (h : m2 ≤ Real.log (1 + δ * M / K)) : K * ((exp m2 - 1) / M) ≤ δ := by
  have h1 : exp m2 ≤ 1 + δ * M / K := by
    have := Real.exp_le_exp.mpr h; rwa [Real.exp_log (by positivity)] at this
  rw [mul_div_assoc', div_le_iff₀ hM]
  have : K * (exp m2 - 1) ≤ K * (δ * M / K) := mul_le_mul_of_nonneg_left (by linarith) hK.le
  rw [show K * (δ * M / K) = δ * M by field_simp] at this
  linarith

/-- `log(1+x) ≥ x/(1+x)` per `x ≥ 0`. -/
theorem log_one_add_ge {x : ℝ} (hx : 0 ≤ x) : x / (1 + x) ≤ Real.log (1 + x) := by
  have := Real.one_sub_inv_le_log_of_pos (by linarith : (0:ℝ) < 1 + x)
  have e : 1 - (1 + x)⁻¹ = x / (1 + x) := by field_simp; ring
  linarith

/-- V024e, regime `K ≥ M` (`δM/K ≤ δ`): basta `μ² ≤ (δM/K)/(1+δ)`. -/
theorem boundary_large_K {m2 δ M K : ℝ} (hM : 0 < M) (hK : 0 < K) (hδ : 0 ≤ δ) (hKM : M ≤ K)
    (h : m2 ≤ (δ * M / K) / (1 + δ)) : m2 ≤ Real.log (1 + δ * M / K) := by
  have hx : 0 ≤ δ * M / K := by positivity
  have hxd : δ * M / K ≤ δ := by rw [div_le_iff₀ hK]; nlinarith
  have : (δ * M / K) / (1 + δ) ≤ (δ * M / K) / (1 + δ * M / K) :=
    div_le_div_of_nonneg_left hx (by positivity) (by linarith)
  linarith [log_one_add_ge hx]

/-- V024e, regime `K ≤ δM`: basta `μ² ≤ log(δM/K)`. -/
theorem boundary_small_K {m2 δ M K : ℝ} (hM : 0 < M) (hK : 0 < K) (hδ : 0 < δ)
    (h : m2 ≤ Real.log (δ * M / K)) : m2 ≤ Real.log (1 + δ * M / K) := by
  have hx : 0 < δ * M / K := by positivity
  have := Real.log_le_log hx (by linarith : δ * M / K ≤ 1 + δ * M / K)
  linarith

/-- V024f: confronto massimo / rapporto di verosimiglianza: `μ_max² ≥ A²M²/K` e `μ_LR² ≤ δM/K` ⇒ `μ_max²/μ_LR² ≥ A²M/δ`. -/
theorem max_vs_lr {mmax2 mlr2 A M K δ : ℝ} (hM : 0 < M) (hK : 0 < K) (hδ : 0 < δ) (hlr0 : 0 < mlr2)
    (hmax : A ^ 2 * M ^ 2 / K ≤ mmax2) (hlr : mlr2 ≤ δ * M / K) : A ^ 2 * M / δ ≤ mmax2 / mlr2 := by
  rw [div_le_div_iff₀ hδ hlr0]
  have h1 : mlr2 * (A ^ 2 * M) ≤ δ * M / K * (A ^ 2 * M) := mul_le_mul_of_nonneg_right hlr (by positivity)
  have h2 : δ * M / K * (A ^ 2 * M) = δ * (A ^ 2 * M ^ 2 / K) := by field_simp
  have h3 : δ * (A ^ 2 * M ^ 2 / K) ≤ δ * mmax2 := mul_le_mul_of_nonneg_left hmax hδ.le
  nlinarith

end PGD
