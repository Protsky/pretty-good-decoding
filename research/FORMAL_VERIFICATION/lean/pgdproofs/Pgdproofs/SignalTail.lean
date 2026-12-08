import Mathlib
import Pgdproofs.ChernoffTail

/-!
# V012 — coda inferiore della cella del segnale e teorema T1 di raggiungibilità

**Modello dichiarato.**
* Cella di rumore: somma di `n` blocchi non coerenti indipendenti, ciascuno esponenziale di media 1 (V011).
* Cella del segnale: somma di `n` blocchi indipendenti con legge **gaussiana** di media `1+λ` e varianza `v`
  (approssimazione gaussiana del blocco `|√λ + Z|²`, la cui varianza vera è `1 + 2λ`; la chi-quadro non centrale non
  è in Mathlib). `λ = E_blk/N0` è l'energia del pilota per blocco.
* Decisione a soglia `τ = n(1+δ)`: errore se una qualsiasi delle `MJ` celle di rumore supera `τ` o la cella del
  segnale non la supera. Nessuna ipotesi d'indipendenza fra le celle (limite d'unione).

* `signal_lower_tail` (V012a): `P(S ≤ n(1+λ) - n s) ≤ exp(-n s²/(2v))` per `s ≥ 0`, `v > 0`.
* `acquisition_error_le` (V012b, T1 raggiungibilità): con `1+δ = 1+λ-s`,
  `P(errore) ≤ MJ·exp(-n(δ - log(1+δ))) + exp(-n s²/(2v))`.
* `acquisition_error_le_eps` (V012c): se `MJ·exp(-n f(δ)) ≤ ε/2` e `exp(-n s²/(2v)) ≤ ε/2` l'errore è `≤ ε`.
* `acquisition_sufficient` (V012d, corollario esplicito su `λ`): con `δ = s = λ/2`, basta
  `n λ²/(8(1+λ/2)) ≥ log(2MJ/ε)` e `n λ²/(8v) ≥ log(2/ε)`.
-/

open Real MeasureTheory ProbabilityTheory BigOperators Set

namespace PGD

/-- V012a: coda inferiore della somma di `n` blocchi gaussiani indipendenti di media `m` e varianza `v`. -/
theorem signal_lower_tail {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {n : ℕ}
    (Y : Fin n → Ω → ℝ) (hmeas : ∀ i, Measurable (Y i)) (hind : iIndepFun Y μ) {m : ℝ} {v : NNReal}
    (hv : 0 < (v : ℝ)) (hlaw : ∀ i, μ.map (Y i) = gaussianReal m v) {s : ℝ} (hs : 0 ≤ s) :
    μ.real {ω | (∑ i, Y i) ω ≤ n * m - n * s} ≤ exp (-(n * (s ^ 2 / (2 * v)))) := by
  set t : ℝ := -(s / v) with ht_def
  have ht : t ≤ 0 := by rw [ht_def]; exact neg_nonpos.mpr (div_nonneg hs hv.le)
  have hint : Integrable (fun ω => exp (t * (∑ i, Y i) ω)) μ := by
    have := hind.integrable_exp_mul_sum (t := t) hmeas (s := Finset.univ) (fun i _ => by
      have hi : Integrable (fun x => exp (t * x)) (gaussianReal m v) := integrable_exp_mul_gaussianReal t
      rw [← hlaw i] at hi
      exact (integrable_map_measure (by fun_prop) (hmeas i).aemeasurable).1 hi)
    simpa using this
  have hc := measure_le_le_exp_mul_mgf (n * m - n * s) ht hint
  have hmgf : mgf (∑ i, Y i) μ t = exp (n * (m * t + v * t ^ 2 / 2)) := by
    rw [hind.mgf_sum hmeas Finset.univ]
    have : ∀ i, mgf (Y i) μ t = exp (m * t + v * t ^ 2 / 2) := fun i =>
      mgf_gaussianReal ⟨(hmeas i).aemeasurable, hlaw i⟩ t
    simp only [this, Finset.prod_const, Finset.card_univ, Fintype.card_fin, ← Real.exp_natCast_mul]
  rw [hmgf, ← Real.exp_add] at hc
  refine hc.trans (le_of_eq ?_)
  congr 1
  rw [ht_def]; field_simp; ring

/-- V012b (T1, raggiungibilità): errore d'aggancio a soglia `τ = n(1+δ)` con `MJ` celle di rumore e una del segnale. -/
theorem acquisition_error_le {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
    {n MJ : ℕ} (N : Fin MJ → Fin n → Ω → ℝ) (hNm : ∀ c i, Measurable (N c i))
    (hNi : ∀ c, iIndepFun (N c) μ) (hNl : ∀ c i, μ.map (N c i) = expMeasure 1)
    (Y : Fin n → Ω → ℝ) (hYm : ∀ i, Measurable (Y i)) (hYi : iIndepFun Y μ) {lam : ℝ} {v : NNReal}
    (hv : 0 < (v : ℝ)) (hYl : ∀ i, μ.map (Y i) = gaussianReal (1 + lam) v)
    {δ s : ℝ} (hδ : 0 < δ) (hs : 0 ≤ s) (hτ : 1 + δ = 1 + lam - s) :
    μ.real ((⋃ c, {ω | n * (1 + δ) ≤ (∑ i, N c i) ω}) ∪ {ω | (∑ i, Y i) ω ≤ n * (1 + δ)})
      ≤ MJ * exp (-(n * (δ - Real.log (1 + δ)))) + exp (-(n * (s ^ 2 / (2 * v)))) := by
  refine (measureReal_union_le _ _).trans (add_le_add ?_ ?_)
  · refine (measureReal_iUnion_fintype_le _).trans ?_
    calc ∑ c, μ.real {ω | n * (1 + δ) ≤ (∑ i, N c i) ω}
        ≤ ∑ _c : Fin MJ, exp (-(n * (δ - Real.log (1 + δ)))) :=
          Finset.sum_le_sum fun c _ => tail_sum_exp (N c) (hNm c) (hNi c) (hNl c) hδ
      _ = MJ * exp (-(n * (δ - Real.log (1 + δ)))) := by simp
  · have hset : {ω | (∑ i, Y i) ω ≤ n * (1 + δ)} = {ω | (∑ i, Y i) ω ≤ n * (1 + lam) - n * s} := by
      ext ω; simp only [Set.mem_ofPred_eq]; rw [hτ]; ring_nf
    rw [hset]
    exact signal_lower_tail Y hYm hYi hv hYl hs

/-- V012c: se ciascun termine è `≤ ε/2`, l'errore d'aggancio è `≤ ε`. -/
theorem acquisition_error_le_eps {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
    {n MJ : ℕ} (N : Fin MJ → Fin n → Ω → ℝ) (hNm : ∀ c i, Measurable (N c i))
    (hNi : ∀ c, iIndepFun (N c) μ) (hNl : ∀ c i, μ.map (N c i) = expMeasure 1)
    (Y : Fin n → Ω → ℝ) (hYm : ∀ i, Measurable (Y i)) (hYi : iIndepFun Y μ) {lam : ℝ} {v : NNReal}
    (hv : 0 < (v : ℝ)) (hYl : ∀ i, μ.map (Y i) = gaussianReal (1 + lam) v)
    {δ s ε : ℝ} (hδ : 0 < δ) (hs : 0 ≤ s) (hτ : 1 + δ = 1 + lam - s)
    (h1 : MJ * exp (-(n * (δ - Real.log (1 + δ)))) ≤ ε / 2) (h2 : exp (-(n * (s ^ 2 / (2 * v)))) ≤ ε / 2) :
    μ.real ((⋃ c, {ω | n * (1 + δ) ≤ (∑ i, N c i) ω}) ∪ {ω | (∑ i, Y i) ω ≤ n * (1 + δ)}) ≤ ε := by
  have := acquisition_error_le N hNm hNi hNl Y hYm hYi hv hYl hδ hs hτ
  linarith

/-- Passo algebrico: `n·a ≥ log(K/ε')` con `K, ε' > 0` implica `K·exp(-n·a) ≤ ε'`. -/
lemma exp_le_of_log_le {K e x : ℝ} (hK : 0 < K) (he : 0 < e) (h : Real.log (K / e) ≤ x) :
    K * exp (-x) ≤ e := by
  have h' : K / e ≤ exp x := by
    calc K / e = exp (Real.log (K / e)) := (Real.exp_log (div_pos hK he)).symm
      _ ≤ exp x := Real.exp_le_exp.mpr h
  rw [Real.exp_neg, ← div_eq_mul_inv, div_le_iff₀ (Real.exp_pos x)]
  rw [div_le_iff₀ he] at h'
  linarith [mul_comm e (exp x)]

/-- V012d (corollario esplicito su `λ`): con `δ = s = λ/2`, se `n λ²/(8(1+λ/2)) ≥ log(2MJ/ε)` e
`n λ²/(8v) ≥ log(2/ε)` allora l'errore d'aggancio è `≤ ε`. -/
theorem acquisition_sufficient {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
    {n MJ : ℕ} (hMJ : 0 < MJ) (N : Fin MJ → Fin n → Ω → ℝ) (hNm : ∀ c i, Measurable (N c i))
    (hNi : ∀ c, iIndepFun (N c) μ) (hNl : ∀ c i, μ.map (N c i) = expMeasure 1)
    (Y : Fin n → Ω → ℝ) (hYm : ∀ i, Measurable (Y i)) (hYi : iIndepFun Y μ) {lam : ℝ} {v : NNReal}
    (hv : 0 < (v : ℝ)) (hYl : ∀ i, μ.map (Y i) = gaussianReal (1 + lam) v) (hlam : 0 < lam)
    {ε : ℝ} (hε : 0 < ε)
    (hA : Real.log (2 * MJ / ε) ≤ n * lam ^ 2 / (8 * (1 + lam / 2)))
    (hB : Real.log (2 / ε) ≤ n * lam ^ 2 / (8 * v)) :
    μ.real ((⋃ c, {ω | n * (1 + lam / 2) ≤ (∑ i, N c i) ω}) ∪ {ω | (∑ i, Y i) ω ≤ n * (1 + lam / 2)}) ≤ ε := by
  have hd : 0 < lam / 2 := by linarith
  have hMJr : (0 : ℝ) < MJ := by exact_mod_cast hMJ
  have hn : (0 : ℝ) ≤ n := Nat.cast_nonneg n
  apply acquisition_error_le_eps N hNm hNi hNl Y hYm hYi hv hYl hd hd.le (by ring)
  · -- n f(λ/2) ≥ n (λ/2)²/(2(1+λ/2)) = n λ²/(8(1+λ/2)) ≥ log(2MJ/ε)
    have hf := chernoff_exponent_ge hd.le
    have hx : Real.log (MJ / (ε / 2)) ≤ n * (lam / 2 - Real.log (1 + lam / 2)) := by
      have e1 : (MJ : ℝ) / (ε / 2) = 2 * MJ / ε := by field_simp
      have e2 : n * lam ^ 2 / (8 * (1 + lam / 2)) = n * ((lam / 2) ^ 2 / (2 * (1 + lam / 2))) := by
        field_simp; ring
      rw [e1]; rw [e2] at hA
      exact hA.trans (mul_le_mul_of_nonneg_left hf hn)
    exact exp_le_of_log_le hMJr (by linarith) hx
  · have hx : Real.log (1 / (ε / 2)) ≤ n * ((lam / 2) ^ 2 / (2 * v)) := by
      have e1 : (1 : ℝ) / (ε / 2) = 2 / ε := by field_simp
      have e2 : n * lam ^ 2 / (8 * v) = n * ((lam / 2) ^ 2 / (2 * v)) := by field_simp; ring
      rw [e1, ← e2]; exact hB
    have := exp_le_of_log_le (K := 1) one_pos (by linarith) hx
    linarith

end PGD
