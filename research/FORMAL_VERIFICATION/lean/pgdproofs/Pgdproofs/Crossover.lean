import Mathlib
import Pgdproofs.PrivateCommon

/-!
# V021 — crossover del ricevitore separato: regime logaritmico (segnale grande) e regime √K (segnale piccolo)

Correzione a C1/C1g: con `Mp` fisso e `K → ∞` il separato torna alla legge `√K` con una perdita costante
(*small-signal suppression*). Modello dichiarato per il regime a piccolo segnale: la cella del segnale è una cella di
rumore `S₀` spostata di `δ = nλ` (media della somma di `n` blocchi); `N` = massimo delle altre `Mp − 1` celle;
per scambiabilità `q = P(S₀ ≥ N) = 1/Mp` (ipotesi dichiarata, verificata numericamente).

* `max_shift_ge`, `max_shift_le` (V021a, deterministico):
  `max(a,b) + δ·1{b ≤ a} ≤ max(a+δ, b) ≤ max(a,b) + δ·1{b ≤ a+δ}` per `δ ≥ 0`.
* `small_signal_ge`, `small_signal_le` (V021b): vantaggio per registrazione
  `Δ = E[max(S₀+δ, N)] − E[N']` con `E[max(S₀,N)] = E[N']` (stessa legge del massimo di `Mp` celle):
  `δ·P(N ≤ S₀) ≤ Δ ≤ δ·P(N ≤ S₀+δ)`; con `P(N ≤ S₀) = 1/Mp` il vantaggio è `≥ δ/Mp`.
* `small_signal_need` (V021c): con V015e (`Δ > cσ/√K` necessario) e `P(N ≤ S₀+δ) ≤ q(1+γ)`:
  `δ > cσ/(√K·q·(1+γ))`, cioè `δ ≳ cσ·Mp/√K`: legge `√K` con perdita `∝ Mp` (10·log10 Mp dB) rispetto al congiunto.
* `crossover_low`, `crossover_high`, `crossover_window` (V021d): con `λ_ls(K) = λ₁ − κ log K` (V014e) e
  `λ_ss(K) = A/√K`: per `1 ≤ K ≤ (A/λ₁)²` vale `λ_ls ≤ λ_ss` (regime logaritmico, la soglia è il minimo dei due
  meccanismi); per `(2A/λ₁)² ≤ K ≤ e^{λ₁/(2κ)}` vale `λ_ss ≤ λ_ls` (regime √K). Quindi `K_c ∈ [(A/λ₁)², (2A/λ₁)²]` e,
  con `A ∝ Mp`, `K_c ∝ Mp²`.
-/

open Real MeasureTheory ProbabilityTheory Set

namespace PGD

/-- V021a: `max(a,b) + δ·1{b ≤ a} ≤ max(a+δ, b)`. -/
theorem max_shift_ge (a b δ : ℝ) (hδ : 0 ≤ δ) :
    max a b + δ * {x : ℝ × ℝ | x.2 ≤ x.1}.indicator (fun _ => 1) (a, b) ≤ max (a + δ) b := by
  by_cases h : b ≤ a
  · rw [indicator_of_mem (show (a, b) ∈ {x : ℝ × ℝ | x.2 ≤ x.1} from h), max_eq_left h,
      max_eq_left (by linarith)]; ring_nf; rfl
  · rw [indicator_of_notMem (show (a, b) ∉ {x : ℝ × ℝ | x.2 ≤ x.1} from h), mul_zero, add_zero]
    exact max_le_max (by linarith) le_rfl

/-- V021a: `max(a+δ, b) ≤ max(a,b) + δ·1{b ≤ a+δ}`. -/
theorem max_shift_le (a b δ : ℝ) (_hδ : 0 ≤ δ) :
    max (a + δ) b ≤ max a b + δ * {x : ℝ × ℝ | x.2 ≤ x.1 + δ}.indicator (fun _ => 1) (a, b) := by
  by_cases h : b ≤ a + δ
  · rw [indicator_of_mem (show (a, b) ∈ {x : ℝ × ℝ | x.2 ≤ x.1 + δ} from h), max_eq_left h, mul_one]
    linarith [le_max_left a b]
  · rw [indicator_of_notMem (show (a, b) ∉ {x : ℝ × ℝ | x.2 ≤ x.1 + δ} from h), mul_zero, add_zero]
    have h' := (not_le.mp h).le
    rw [max_eq_right h']; exact le_max_right a b

/-- V021b: vantaggio a piccolo segnale, limite inferiore `Δ ≥ δ·P(N ≤ S₀)`. -/
theorem small_signal_ge {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (S0 N : Ω → ℝ) (hS : Measurable S0) (hN : Measurable N) (hSi : Integrable S0 μ) (hNi : Integrable N μ)
    {δ EN' : ℝ} (hδ : 0 ≤ δ) (hsame : ∫ ω, max (S0 ω) (N ω) ∂μ = EN') :
    δ * μ.real {ω | N ω ≤ S0 ω} ≤ (∫ ω, max (S0 ω + δ) (N ω) ∂μ) - EN' := by
  have hset : MeasurableSet {ω | N ω ≤ S0 ω} := measurableSet_le hN hS
  have i1 : Integrable (fun ω => max (S0 ω) (N ω)) μ := hSi.sup hNi
  have i2 : Integrable (fun ω => max (S0 ω + δ) (N ω)) μ := (hSi.add (integrable_const δ)).sup hNi
  have i3 : Integrable (fun ω => {ω | N ω ≤ S0 ω}.indicator (fun _ => δ) ω) μ := (integrable_const δ).indicator hset
  have hpt : ∀ ω, max (S0 ω) (N ω) + {ω | N ω ≤ S0 ω}.indicator (fun _ => δ) ω ≤ max (S0 ω + δ) (N ω) := by
    intro ω
    have := max_shift_ge (S0 ω) (N ω) δ hδ
    by_cases h : N ω ≤ S0 ω
    · rw [indicator_of_mem (show ω ∈ {ω | N ω ≤ S0 ω} from h)]
      rw [indicator_of_mem (show (S0 ω, N ω) ∈ {x : ℝ × ℝ | x.2 ≤ x.1} from h), mul_one] at this; exact this
    · rw [indicator_of_notMem (show ω ∉ {ω | N ω ≤ S0 ω} from h), add_zero]
      exact max_le_max (by linarith) le_rfl
  have := integral_mono (f := fun ω => max (S0 ω) (N ω) + {ω | N ω ≤ S0 ω}.indicator (fun _ => δ) ω) (i1.add i3) i2 hpt
  rw [integral_add i1 i3, integral_indicator_const _ hset, smul_eq_mul, hsame] at this
  linarith [mul_comm δ (μ.real {ω | N ω ≤ S0 ω})]

/-- V021b: vantaggio a piccolo segnale, limite superiore `Δ ≤ δ·P(N ≤ S₀ + δ)`. -/
theorem small_signal_le {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (S0 N : Ω → ℝ) (hS : Measurable S0) (hN : Measurable N) (hSi : Integrable S0 μ) (hNi : Integrable N μ)
    {δ EN' : ℝ} (hδ : 0 ≤ δ) (hsame : ∫ ω, max (S0 ω) (N ω) ∂μ = EN') :
    (∫ ω, max (S0 ω + δ) (N ω) ∂μ) - EN' ≤ δ * μ.real {ω | N ω ≤ S0 ω + δ} := by
  have hset : MeasurableSet {ω | N ω ≤ S0 ω + δ} := measurableSet_le hN (hS.add_const δ)
  have i1 : Integrable (fun ω => max (S0 ω) (N ω)) μ := hSi.sup hNi
  have i2 : Integrable (fun ω => max (S0 ω + δ) (N ω)) μ := (hSi.add (integrable_const δ)).sup hNi
  have i3 : Integrable (fun ω => {ω | N ω ≤ S0 ω + δ}.indicator (fun _ => δ) ω) μ :=
    (integrable_const δ).indicator hset
  have hpt : ∀ ω, max (S0 ω + δ) (N ω) ≤ max (S0 ω) (N ω) + {ω | N ω ≤ S0 ω + δ}.indicator (fun _ => δ) ω := by
    intro ω
    have := max_shift_le (S0 ω) (N ω) δ hδ
    by_cases h : N ω ≤ S0 ω + δ
    · rw [indicator_of_mem (show ω ∈ {ω | N ω ≤ S0 ω + δ} from h)]
      rw [indicator_of_mem (show (S0 ω, N ω) ∈ {x : ℝ × ℝ | x.2 ≤ x.1 + δ} from h), mul_one] at this; exact this
    · rw [indicator_of_notMem (show ω ∉ {ω | N ω ≤ S0 ω + δ} from h), add_zero]
      rw [indicator_of_notMem (show (S0 ω, N ω) ∉ {x : ℝ × ℝ | x.2 ≤ x.1 + δ} from h), mul_zero, add_zero] at this
      exact this
  have := integral_mono (g := fun ω => max (S0 ω) (N ω) + {ω | N ω ≤ S0 ω + δ}.indicator (fun _ => δ) ω) i2 (i1.add i3) hpt
  rw [integral_add i1 i3, integral_indicator_const _ hset, smul_eq_mul, hsame] at this
  linarith [mul_comm δ (μ.real {ω | N ω ≤ S0 ω + δ})]

/-- V021c: regime a piccolo segnale: `Δ ≤ δ p`, `Δ > cσ/√K` (V015e), `p ≤ q(1+γ)` ⇒ `δ > cσ/(√K q (1+γ))`. -/
theorem small_signal_need {Δ δ p q γ c σ K : ℝ} (hδ : 0 ≤ δ) (hq : 0 < q) (hγ : 0 ≤ γ) (hK : 0 < K)
    (hc : 0 < c) (hσ : 0 < σ) (hup : Δ ≤ δ * p) (hneed : c * σ / Real.sqrt K < Δ) (hp : p ≤ q * (1 + γ)) :
    c * σ / (Real.sqrt K * (q * (1 + γ))) < δ := by
  have hsK := Real.sqrt_pos.mpr hK
  have hq1 : 0 < q * (1 + γ) := by positivity
  have h1 : c * σ / Real.sqrt K < δ * (q * (1 + γ)) :=
    hneed.trans_le (hup.trans (mul_le_mul_of_nonneg_left hp hδ))
  rw [div_lt_iff₀ (by positivity)]
  rw [div_lt_iff₀ hsK] at h1
  nlinarith

/-- V021d: per `1 ≤ K ≤ (A/λ₁)²` il meccanismo a segnale grande richiede meno: `λ₁ − κ log K ≤ A/√K`. -/
theorem crossover_low {A lam1 κ K : ℝ} (hA : 0 < A) (hl : 0 < lam1) (hκ : 0 ≤ κ) (hK1 : 1 ≤ K)
    (hK : K ≤ (A / lam1) ^ 2) : lam1 - κ * Real.log K ≤ A / Real.sqrt K := by
  have hK0 : 0 < K := by linarith
  have hs : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK0
  have hsle : Real.sqrt K ≤ A / lam1 := by
    rw [show A / lam1 = Real.sqrt ((A / lam1) ^ 2) by rw [Real.sqrt_sq (by positivity)]]
    exact Real.sqrt_le_sqrt hK
  have h1 : lam1 ≤ A / Real.sqrt K := by
    rw [le_div_iff₀ hs]; rw [le_div_iff₀ hl] at hsle; linarith
  have h2 : 0 ≤ κ * Real.log K := mul_nonneg hκ (Real.log_nonneg hK1)
  linarith

/-- V021d: per `(2A/λ₁)² ≤ K ≤ e^{λ₁/(2κ)}` il meccanismo a segnale piccolo richiede meno: `A/√K ≤ λ₁ − κ log K`. -/
theorem crossover_high {A lam1 κ K : ℝ} (hA : 0 < A) (hl : 0 < lam1) (hκ : 0 < κ)
    (hK : (2 * A / lam1) ^ 2 ≤ K) (hKe : K ≤ Real.exp (lam1 / (2 * κ))) :
    A / Real.sqrt K ≤ lam1 - κ * Real.log K := by
  have hK0 : 0 < K := lt_of_lt_of_le (by positivity) hK
  have hs : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK0
  have hsge : 2 * A / lam1 ≤ Real.sqrt K := by
    rw [show 2 * A / lam1 = Real.sqrt ((2 * A / lam1) ^ 2) by rw [Real.sqrt_sq (by positivity)]]
    exact Real.sqrt_le_sqrt hK
  have h1 : A / Real.sqrt K ≤ lam1 / 2 := by
    rw [div_le_iff₀ hs]; rw [div_le_iff₀ hl] at hsge; linarith
  have hlog : Real.log K ≤ lam1 / (2 * κ) := by
    have := Real.log_le_log hK0 hKe; rwa [Real.log_exp] at this
  have h2 : κ * Real.log K ≤ lam1 / 2 := by
    have := mul_le_mul_of_nonneg_left hlog hκ.le
    have e : κ * (lam1 / (2 * κ)) = lam1 / 2 := by field_simp
    linarith
  linarith

/-- V021d: finestra del crossover: il punto `K_c` in cui le due leggi si incontrano sta in `[(A/λ₁)², (2A/λ₁)²]`
(se la finestra è sotto `e^{λ₁/(2κ)}`): a sinistra domina il regime logaritmico, a destra il regime `√K`. -/
theorem crossover_window {A lam1 κ Kc : ℝ} (hA : 0 < A) (hl : 0 < lam1) (hκ : 0 < κ)
    (hwin : (2 * A / lam1) ^ 2 ≤ Real.exp (lam1 / (2 * κ))) (hKc1 : 1 ≤ Kc)
    (hcross : A / Real.sqrt Kc = lam1 - κ * Real.log Kc) (hKce : Kc ≤ Real.exp (lam1 / (2 * κ))) :
    (A / lam1) ^ 2 ≤ Kc ∧ Kc ≤ (2 * A / lam1) ^ 2 := by
  have hK0 : 0 < Kc := by linarith
  have hs : 0 < Real.sqrt Kc := Real.sqrt_pos.mpr hK0
  have hlog0 : 0 ≤ κ * Real.log Kc := mul_nonneg hκ.le (Real.log_nonneg hKc1)
  have hlog : Real.log Kc ≤ lam1 / (2 * κ) := by
    have := Real.log_le_log hK0 hKce; rwa [Real.log_exp] at this
  have hhalf : κ * Real.log Kc ≤ lam1 / 2 := by
    have := mul_le_mul_of_nonneg_left hlog hκ.le
    have e : κ * (lam1 / (2 * κ)) = lam1 / 2 := by field_simp
    linarith
  -- λ₁/2 ≤ A/√Kc ≤ λ₁
  have hup : A / Real.sqrt Kc ≤ lam1 := by linarith
  have hlo : lam1 / 2 ≤ A / Real.sqrt Kc := by linarith
  constructor
  · -- √Kc ≥ A/λ₁
    have : A / lam1 ≤ Real.sqrt Kc := by
      rw [div_le_iff₀ hs] at hup; rw [div_le_iff₀ hl]; linarith
    calc (A / lam1) ^ 2 ≤ Real.sqrt Kc ^ 2 := pow_le_pow_left₀ (by positivity) this 2
      _ = Kc := Real.sq_sqrt hK0.le
  · have : Real.sqrt Kc ≤ 2 * A / lam1 := by
      rw [le_div_iff₀ hs] at hlo; rw [le_div_iff₀ hl]; linarith
    calc Kc = Real.sqrt Kc ^ 2 := (Real.sq_sqrt hK0.le).symm
      _ ≤ (2 * A / lam1) ^ 2 := pow_le_pow_left₀ hs.le this 2

end PGD
