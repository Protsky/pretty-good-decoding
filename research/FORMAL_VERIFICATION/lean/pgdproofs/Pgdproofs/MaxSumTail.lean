import Mathlib

/-!
# V026 — (P1) di V025-PROB nel modello gaussiano: coda del vantaggio per registrazione

Modello: `Z₀ ~ N(0,1)` (cella del segnale prima dello spostamento `μ ≥ 0`), `N` = massimo delle altre `M−1` celle,
`N'` = massimo di `M` celle, `E[max(Z₀,N)] = E[N']` (scambiabilità; ipotesi dichiarata). `LM = ln M`, `L = √(2 LM)`,
`x = μ/L`, soglia `t = L(1−η)`.

* `tail_adv_le` (V026a): `Δ = E[max(μ+Z₀, N)] − E[N'] ≤ μ·P(N ≤ Z₀ + μ)` (deterministico + integrazione).
* `split_event` (V026b): `P(N ≤ Z₀+μ) ≤ P(t−μ ≤ Z₀) + P(N ≤ t)` per ogni `t`.
* `gauss_upper_tail` (V026c): `P(Z₀ ≥ s) ≤ e^{−s²/2}` per `s ≥ 0` (Chernoff con la mgf gaussiana di Mathlib).
* `one_sub_pow_le_exp'` (V026d): `(1−q)^m ≤ e^{−mq}` per `0 ≤ q ≤ 1`.
* `p1_gauss` (V026e): con le ipotesi dichiarate (H-ind) `P(N ≤ t) ≤ (1−q)^{M−1}` (indipendenza delle celle, cfr. V022e)
  e (H-Mill) `q ≥ φ(t)·t/(1+t²)`, `q ≤ 1` (disuguaglianza di Mill, non in Mathlib), per `0 ≤ x ≤ 1−η`:
  `Δ ≤ μ·e^{−(1−x−η)²·LM} + μ·e^{−(M−1)·φ(t)·t/(1+t²)}`, `φ(t) = e^{−(1−η)²·LM}/√(2π)`.
* `p1_gauss_clean` (V026f): se inoltre `(M−1)·φ(t)·t/(1+t²) ≥ (1−x−η)²·LM` allora
  `Δ ≤ 2L·e^{−(1−x−η)²·LM}`: (P1) con `C = 2√(2 ln M)` esplicito e lo scarto `η` esplicito.
-/

open Real MeasureTheory ProbabilityTheory Set

namespace PGD

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω}

/-- V026a: `E[max(Z₀+m, N)] − E[N'] ≤ m·P(N ≤ Z₀ + m)`. -/
theorem tail_adv_le [IsProbabilityMeasure μ] (Z0 N : Ω → ℝ) (hZ : Measurable Z0) (hN : Measurable N)
    (hZi : Integrable Z0 μ) (hNi : Integrable N μ) {m EN' : ℝ} (hm : 0 ≤ m)
    (hsame : ∫ ω, max (Z0 ω) (N ω) ∂μ = EN') :
    (∫ ω, max (Z0 ω + m) (N ω) ∂μ) - EN' ≤ m * μ.real {ω | N ω ≤ Z0 ω + m} := by
  have hset : MeasurableSet {ω | N ω ≤ Z0 ω + m} := measurableSet_le hN (hZ.add_const m)
  have i1 : Integrable (fun ω => max (Z0 ω) (N ω)) μ := hZi.sup hNi
  have i2 : Integrable (fun ω => max (Z0 ω + m) (N ω)) μ := (hZi.add (integrable_const m)).sup hNi
  have i3 : Integrable (fun ω => {ω | N ω ≤ Z0 ω + m}.indicator (fun _ => m) ω) μ :=
    (integrable_const m).indicator hset
  have hpt : ∀ ω, max (Z0 ω + m) (N ω) ≤ max (Z0 ω) (N ω) + {ω | N ω ≤ Z0 ω + m}.indicator (fun _ => m) ω := by
    intro ω
    by_cases h : N ω ≤ Z0 ω + m
    · rw [indicator_of_mem (show ω ∈ {ω | N ω ≤ Z0 ω + m} from h), max_eq_left h]
      linarith [le_max_left (Z0 ω) (N ω)]
    · rw [indicator_of_notMem (show ω ∉ {ω | N ω ≤ Z0 ω + m} from h), add_zero,
        max_eq_right (not_le.mp h).le]
      exact le_max_right _ _
  have := integral_mono (g := fun ω => max (Z0 ω) (N ω) + {ω | N ω ≤ Z0 ω + m}.indicator (fun _ => m) ω)
    i2 (i1.add i3) hpt
  rw [integral_add i1 i3, integral_indicator_const _ hset, smul_eq_mul, hsame] at this
  linarith [mul_comm m (μ.real {ω | N ω ≤ Z0 ω + m})]

/-- V026b: `P(N ≤ Z₀+m) ≤ P(t−m ≤ Z₀) + P(N ≤ t)`. -/
theorem split_event [IsFiniteMeasure μ] (Z0 N : Ω → ℝ) (m t : ℝ) :
    μ.real {ω | N ω ≤ Z0 ω + m} ≤ μ.real {ω | t - m ≤ Z0 ω} + μ.real {ω | N ω ≤ t} := by
  refine (measureReal_mono (fun ω hω => ?_) (measure_ne_top _ _)).trans (measureReal_union_le _ _)
  simp only [Set.mem_ofPred_eq, Set.mem_union] at hω ⊢
  by_cases h : t - m ≤ Z0 ω
  · exact Or.inl h
  · right; have h' := not_le.mp h; linarith

/-- V026c: coda gaussiana superiore `P(Z₀ ≥ s) ≤ e^{−s²/2}` per `s ≥ 0`. -/
theorem gauss_upper_tail [IsProbabilityMeasure μ] (Z0 : Ω → ℝ) (hZ : Measurable Z0)
    (hl : μ.map Z0 = gaussianReal 0 1) {s : ℝ} (hs : 0 ≤ s) :
    μ.real {ω | s ≤ Z0 ω} ≤ exp (-(s ^ 2 / 2)) := by
  have hint : Integrable (fun ω => exp (s * Z0 ω)) μ := by
    have hi : Integrable (fun x => exp (s * x)) (gaussianReal 0 1) := integrable_exp_mul_gaussianReal s
    rw [← hl] at hi
    exact (integrable_map_measure (by fun_prop) hZ.aemeasurable).1 hi
  have h := measure_ge_le_exp_mul_mgf (X := Z0) s hs hint
  have hm : mgf Z0 μ s = exp (0 * s + (1 : NNReal) * s ^ 2 / 2) := mgf_gaussianReal ⟨hZ.aemeasurable, hl⟩ s
  rw [hm, ← Real.exp_add] at h
  refine h.trans (le_of_eq ?_)
  congr 1; push_cast; ring

/-- V026d: `(1−q)^m ≤ e^{−mq}` per `0 ≤ q ≤ 1`. -/
theorem one_sub_pow_le_exp' {q : ℝ} (m : ℕ) (hq1 : q ≤ 1) : (1 - q) ^ m ≤ exp (-(m * q)) := by
  have h := Real.one_sub_le_exp_neg q
  calc (1 - q) ^ m ≤ exp (-q) ^ m := pow_le_pow_left₀ (by linarith) h m
    _ = exp (-(m * q)) := by rw [← Real.exp_nat_mul]; ring_nf

/-- V026e: (P1) nel modello gaussiano, forma con i due termini. -/
theorem p1_gauss [IsProbabilityMeasure μ] (Z0 N : Ω → ℝ) (hZ : Measurable Z0) (hN : Measurable N)
    (hZi : Integrable Z0 μ) (hNi : Integrable N μ) (hl : μ.map Z0 = gaussianReal 0 1)
    {M : ℕ} {EN' LM L x η q : ℝ} (hLM : 0 < LM) (hL : L ^ 2 = 2 * LM) (hL0 : 0 < L)
    (hx0 : 0 ≤ x) (hxη : x ≤ 1 - η)
    (hsame : ∫ ω, max (Z0 ω) (N ω) ∂μ = EN')
    (hind : μ.real {ω | N ω ≤ L * (1 - η)} ≤ (1 - q) ^ (M - 1))
    (hmill : exp (-((1 - η) ^ 2 * LM)) / Real.sqrt (2 * π) * (L * (1 - η)) / (1 + (L * (1 - η)) ^ 2) ≤ q)
    (hq1 : q ≤ 1) :
    (∫ ω, max (Z0 ω + x * L) (N ω) ∂μ) - EN'
      ≤ x * L * exp (-((1 - x - η) ^ 2 * LM))
        + x * L * exp (-(((M - 1 : ℕ) : ℝ) * (exp (-((1 - η) ^ 2 * LM)) / Real.sqrt (2 * π) * (L * (1 - η))
            / (1 + (L * (1 - η)) ^ 2)))) := by
  have hm : 0 ≤ x * L := by positivity
  have h1 := tail_adv_le Z0 N hZ hN hZi hNi hm hsame
  have h2 := split_event (μ := μ) Z0 N (x * L) (L * (1 - η))
  -- coda del segnale: s = t − μ = L(1−η−x) ≥ 0
  have hs : 0 ≤ L * (1 - η) - x * L := by nlinarith
  have h3 := gauss_upper_tail Z0 hZ hl hs
  have e3 : (L * (1 - η) - x * L) ^ 2 / 2 = (1 - x - η) ^ 2 * LM := by
    have : (L * (1 - η) - x * L) ^ 2 = L ^ 2 * (1 - x - η) ^ 2 := by ring
    rw [this, hL]; ring
  rw [e3] at h3
  -- coda del rumore
  have h4 : μ.real {ω | N ω ≤ L * (1 - η)} ≤ exp (-(((M - 1 : ℕ) : ℝ) * q)) :=
    hind.trans (one_sub_pow_le_exp' (M - 1) hq1)
  have h5 : exp (-(((M - 1 : ℕ) : ℝ) * q)) ≤ exp (-(((M - 1 : ℕ) : ℝ) * (exp (-((1 - η) ^ 2 * LM))
      / Real.sqrt (2 * π) * (L * (1 - η)) / (1 + (L * (1 - η)) ^ 2)))) := by
    apply Real.exp_le_exp.mpr
    have := mul_le_mul_of_nonneg_left hmill (Nat.cast_nonneg (M - 1) : (0:ℝ) ≤ ((M - 1 : ℕ) : ℝ))
    linarith
  have h6 : μ.real {ω | N ω ≤ Z0 ω + x * L} ≤ exp (-((1 - x - η) ^ 2 * LM))
      + exp (-(((M - 1 : ℕ) : ℝ) * (exp (-((1 - η) ^ 2 * LM)) / Real.sqrt (2 * π) * (L * (1 - η))
        / (1 + (L * (1 - η)) ^ 2)))) := by linarith
  calc (∫ ω, max (Z0 ω + x * L) (N ω) ∂μ) - EN' ≤ x * L * μ.real {ω | N ω ≤ Z0 ω + x * L} := h1
    _ ≤ x * L * (exp (-((1 - x - η) ^ 2 * LM)) + exp (-(((M - 1 : ℕ) : ℝ) * (exp (-((1 - η) ^ 2 * LM))
          / Real.sqrt (2 * π) * (L * (1 - η)) / (1 + (L * (1 - η)) ^ 2))))) :=
        mul_le_mul_of_nonneg_left h6 hm
    _ = _ := by ring

/-- V026f: (P1) con costante esplicita `C = 2L = 2√(2 ln M)` quando il termine del rumore è dominato. -/
theorem p1_gauss_clean {Δ LM L x η A : ℝ} (hL0 : 0 < L) (hx0 : 0 ≤ x) (hx1 : x ≤ 1)
    (hΔ : Δ ≤ x * L * exp (-((1 - x - η) ^ 2 * LM)) + x * L * exp (-A))
    (hdom : (1 - x - η) ^ 2 * LM ≤ A) :
    Δ ≤ 2 * L * exp (-((1 - x - η) ^ 2 * LM)) := by
  have hA : exp (-A) ≤ exp (-((1 - x - η) ^ 2 * LM)) := Real.exp_le_exp.mpr (by linarith)
  have hxL : x * L ≤ L := by nlinarith
  have hE : 0 ≤ exp (-((1 - x - η) ^ 2 * LM)) := (Real.exp_pos _).le
  have : x * L * exp (-A) ≤ x * L * exp (-((1 - x - η) ^ 2 * LM)) := mul_le_mul_of_nonneg_left hA (by positivity)
  nlinarith [mul_le_mul_of_nonneg_right hxL hE]

end PGD
