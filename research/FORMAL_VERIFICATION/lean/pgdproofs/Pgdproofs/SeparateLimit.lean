import Mathlib
import Pgdproofs.UncertaintyValue

/-!
# V014 — limite per il ricevitore separato (C1): la sua soglia scende solo come log K

Ricevitore separato: per ogni registrazione `k` e profilo `j` il massimo sulle `M` celle, `Y_kj`; decisione
`argmax_j Σ_k Y_kj`. Per il profilo giusto `Y_k = max(S_k, N_k)` (`S_k` cella del segnale, `N_k` massimo delle altre
celle di rumore); per uno sbagliato `Y'_k` è un massimo di sole celle di rumore.

* `max_le_add_excess`, `sum_max_le` (V014a, deterministico): `max(S,N) ≤ N + (S−N)⁺`, quindi
  `Σ_k Y_k ≤ Σ_k N_k + Σ_k (S_k − N_k)⁺`: il vantaggio del profilo giusto sul suo rumore è al più la somma degli
  eccessi del segnale sopra il massimo del rumore **della singola registrazione**.
* `pos_le_exp`, `excess_pointwise` (V014b, deterministico): `x⁺ ≤ e^{θx}/(e·θ)` e, per `N ≥ 0`, `t ≥ 0`,
  `(S−N)⁺ ≤ e^{θ(S−t)}/(e·θ) + t·1{N<t}`.
* `excess_expect_le` (V014c): `E[(S−N)⁺] ≤ e^{−θt}·E[e^{θS}]/(e·θ) + t·η` se `P(N < t) ≤ η` (con `t` la soglia
  dei valori estremi del rumore, `t ≈ log M`): l'eccesso atteso per registrazione è esponenzialmente piccolo nella
  distanza fra `t` e il segnale.
* `excess_gauss` (V014d): con il segnale gaussiano di V012 (somma di `n` blocchi `N(1+λ, v)`) l'eccesso atteso è
  `≤ C·e^{−θ(t − n(1+λ))} + t·η` con `C = e^{nvθ²/2}/(e·θ)`.
* `separate_threshold_logK` (V014e): se il separato ha bisogno di un vantaggio atteso per registrazione
  `Δ ≥ c/√K` (ipotesi: battere le fluttuazioni della somma di `K` massimi) e `t·η ≤ c/(2√K)`, allora
  `λ ≥ λ₁ − log K/(2θn)`: la soglia scende solo **linearmente in log K** (in confronto alla legge `1/√K` del
  congiunto, V008d).
-/

open Real MeasureTheory ProbabilityTheory BigOperators Set

namespace PGD

/-- V014a: `max(S,N) ≤ N + (S−N)⁺`. -/
theorem max_le_add_excess (S N : ℝ) : max S N ≤ N + max (S - N) 0 := by
  rcases le_total S N with h | h
  · rw [max_eq_right h]; linarith [le_max_right (S - N) 0]
  · rw [max_eq_left h]; linarith [le_max_left (S - N) 0]

/-- V014a: somma sulle registrazioni. -/
theorem sum_max_le {K : ℕ} (S N : Fin K → ℝ) :
    ∑ k, max (S k) (N k) ≤ ∑ k, N k + ∑ k, max (S k - N k) 0 := by
  rw [← Finset.sum_add_distrib]
  exact Finset.sum_le_sum fun k _ => max_le_add_excess (S k) (N k)

/-- V014b: `x⁺ ≤ e^{θx}/(e·θ)` per `θ > 0`. -/
theorem pos_le_exp (x θ : ℝ) (hθ : 0 < θ) : max x 0 ≤ exp (θ * x) / (exp 1 * θ) := by
  have hpos : 0 < exp (θ * x) / (exp 1 * θ) := by positivity
  rcases le_total x 0 with h | h
  · rw [max_eq_right h]; exact hpos.le
  · rw [max_eq_left h, le_div_iff₀ (by positivity)]
    have h1 := Real.add_one_le_exp (θ * x - 1)
    have h2 : exp (θ * x - 1) * exp 1 = exp (θ * x) := by rw [← Real.exp_add]; ring_nf
    nlinarith [Real.exp_pos 1]

/-- V014b: `(S−N)⁺ ≤ e^{θ(S−t)}/(e·θ) + t·1{N<t}` per `N ≥ 0`, `t ≥ 0`, `θ > 0`. -/
theorem excess_pointwise (S N t θ : ℝ) (hN : 0 ≤ N) (ht : 0 ≤ t) (hθ : 0 < θ) :
    max (S - N) 0 ≤ exp (θ * (S - t)) / (exp 1 * θ) + {x : ℝ | x < t}.indicator (fun _ => t) N := by
  have h1 : max (S - N) 0 ≤ max (S - t) 0 + max (t - N) 0 := by
    apply max_le
    · linarith [le_max_left (S - t) 0, le_max_left (t - N) 0]
    · positivity
  have h2 : max (t - N) 0 ≤ {x : ℝ | x < t}.indicator (fun _ => t) N := by
    by_cases hNt : N < t
    · rw [indicator_of_mem (show N ∈ {x : ℝ | x < t} from hNt)]
      exact max_le (by linarith) ht
    · rw [indicator_of_notMem (show N ∉ {x : ℝ | x < t} from hNt), max_eq_right (by linarith)]
  linarith [pos_le_exp (S - t) θ hθ]

/-- V014c: eccesso atteso del segnale sopra il massimo del rumore di una registrazione. -/
theorem excess_expect_le {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
    (S N : Ω → ℝ) (_hS : Measurable S) (hN : Measurable N) (hN0 : ∀ ω, 0 ≤ N ω) {t θ η : ℝ}
    (ht : 0 ≤ t) (hθ : 0 < θ) (hint : Integrable (fun ω => exp (θ * S ω)) μ)
    (hη : μ.real {ω | N ω < t} ≤ η) :
    ∫ ω, max (S ω - N ω) 0 ∂μ ≤ exp (-θ * t) * mgf S μ θ / (exp 1 * θ) + t * η := by
  have hset : MeasurableSet {ω | N ω < t} := measurableSet_lt hN measurable_const
  set g : Ω → ℝ := fun ω => exp (-θ * t) * exp (θ * S ω) / (exp 1 * θ) + {ω | N ω < t}.indicator (fun _ => t) ω
  have hg_int : Integrable g μ := by
    apply Integrable.add
    · exact (hint.const_mul (exp (-θ * t))).div_const _
    · exact (integrable_const t).indicator hset
  have hle : ∀ ω, max (S ω - N ω) 0 ≤ g ω := by
    intro ω
    have := excess_pointwise (S ω) (N ω) t θ (hN0 ω) ht hθ
    have e : exp (θ * (S ω - t)) = exp (-θ * t) * exp (θ * S ω) := by rw [← Real.exp_add]; ring_nf
    have ei : {x : ℝ | x < t}.indicator (fun _ => t) (N ω) = {ω | N ω < t}.indicator (fun _ => t) ω := by
      by_cases h : N ω < t
      · rw [indicator_of_mem (show N ω ∈ {x : ℝ | x < t} from h),
          indicator_of_mem (show ω ∈ {ω | N ω < t} from h)]
      · rw [indicator_of_notMem (show N ω ∉ {x : ℝ | x < t} from h),
          indicator_of_notMem (show ω ∉ {ω | N ω < t} from h)]
    simp only [g]; rw [e, ei] at this; exact this
  calc ∫ ω, max (S ω - N ω) 0 ∂μ ≤ ∫ ω, g ω ∂μ :=
        integral_mono_of_nonneg (ae_of_all _ fun ω => le_max_right _ _) hg_int (ae_of_all _ hle)
    _ = exp (-θ * t) * mgf S μ θ / (exp 1 * θ) + t * μ.real {ω | N ω < t} := by
        simp only [g]
        rw [integral_add ((hint.const_mul _).div_const _) ((integrable_const t).indicator hset),
          integral_div, integral_const_mul, integral_indicator_const _ hset, smul_eq_mul, mul_comm (μ.real _) t]
        rfl
    _ ≤ exp (-θ * t) * mgf S μ θ / (exp 1 * θ) + t * η := by
        gcongr

/-- V014d: con il segnale gaussiano di V012 (`n` blocchi `N(1+λ, v)` indipendenti). -/
theorem excess_gauss {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {n : ℕ}
    (Y : Fin n → Ω → ℝ) (hYm : ∀ i, Measurable (Y i)) (hYi : iIndepFun Y μ) {lam : ℝ} {v : NNReal}
    (hYl : ∀ i, μ.map (Y i) = gaussianReal (1 + lam) v)
    (N : Ω → ℝ) (hN : Measurable N) (hN0 : ∀ ω, 0 ≤ N ω) {t θ η : ℝ} (ht : 0 ≤ t) (hθ : 0 < θ)
    (hη : μ.real {ω | N ω < t} ≤ η) :
    ∫ ω, max ((∑ i, Y i) ω - N ω) 0 ∂μ
      ≤ exp (n * v * θ ^ 2 / 2) / (exp 1 * θ) * exp (-θ * (t - n * (1 + lam))) + t * η := by
  have hS : Measurable (∑ i, Y i) := by fun_prop
  have hint : Integrable (fun ω => exp (θ * (∑ i, Y i) ω)) μ := by
    have := hYi.integrable_exp_mul_sum (t := θ) hYm (s := Finset.univ) (fun i _ => by
      have hi : Integrable (fun x => exp (θ * x)) (gaussianReal (1 + lam) v) := integrable_exp_mul_gaussianReal θ
      rw [← hYl i] at hi
      exact (integrable_map_measure (by fun_prop) (hYm i).aemeasurable).1 hi)
    simpa using this
  have hmgf : mgf (∑ i, Y i) μ θ = exp (n * ((1 + lam) * θ + v * θ ^ 2 / 2)) := by
    rw [hYi.mgf_sum hYm Finset.univ]
    have : ∀ i, mgf (Y i) μ θ = exp ((1 + lam) * θ + v * θ ^ 2 / 2) := fun i =>
      mgf_gaussianReal ⟨(hYm i).aemeasurable, hYl i⟩ θ
    simp only [this, Finset.prod_const, Finset.card_univ, Fintype.card_fin, ← Real.exp_natCast_mul]
  have h := excess_expect_le μ (∑ i, Y i) N hS hN hN0 ht hθ hint hη
  rw [hmgf] at h
  refine h.trans (le_of_eq ?_)
  congr 1
  rw [div_mul_eq_mul_div, ← Real.exp_add, ← Real.exp_add]
  congr 2
  ring

/-- V014e: catena verso la legge log K. Ipotesi dichiarate: vantaggio atteso per registrazione
`Δ ≤ t·η + C·e^{−θ(t − n(1+λ))}` (V014d), necessità `Δ ≥ c/√K` (battere le fluttuazioni della somma di `K` massimi),
termine di coda del rumore `t·η ≤ c/(2√K)`. Allora `λ ≥ (t−n)/n + log(c/(2C))/(θn) − log K/(2θn)`. -/
theorem separate_threshold_logK {Δ c C θ n t lam K η : ℝ} (hc : 0 < c) (hC : 0 < C) (hθ : 0 < θ)
    (hn : 0 < n) (hK : 0 < K)
    (hup : Δ ≤ t * η + C * exp (-θ * (t - n * (1 + lam)))) (hneed : c / Real.sqrt K ≤ Δ)
    (hsmall : t * η ≤ c / (2 * Real.sqrt K)) :
    (t - n) / n + Real.log (c / (2 * C)) / (θ * n) - Real.log K / (2 * θ * n) ≤ lam := by
  have hsK : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK
  have h1 : c / (2 * Real.sqrt K) ≤ C * exp (-θ * (t - n * (1 + lam))) := by
    have : c / Real.sqrt K = c / (2 * Real.sqrt K) + c / (2 * Real.sqrt K) := by field_simp; ring
    linarith
  have h2 : Real.log (c / (2 * Real.sqrt K)) ≤ Real.log C + (-θ * (t - n * (1 + lam))) := by
    have := Real.log_le_log (by positivity) h1
    rwa [Real.log_mul hC.ne' (Real.exp_pos _).ne', Real.log_exp] at this
  have h3 : Real.log (c / (2 * Real.sqrt K)) = Real.log (c / (2 * C)) + Real.log C - Real.log K / 2 := by
    rw [Real.log_div hc.ne' (by positivity), Real.log_mul (by norm_num) hsK.ne', Real.log_sqrt hK.le,
      Real.log_div hc.ne' (by positivity), Real.log_mul (by norm_num) hC.ne']
    ring
  rw [h3] at h2
  have h4 : Real.log (c / (2 * C)) - Real.log K / 2 + θ * (t - n) ≤ θ * n * lam := by nlinarith
  have hθn : 0 < θ * n := mul_pos hθ hn
  have e : (t - n) / n + Real.log (c / (2 * C)) / (θ * n) - Real.log K / (2 * θ * n)
      = (Real.log (c / (2 * C)) - Real.log K / 2 + θ * (t - n)) / (θ * n) := by
    field_simp; ring
  rw [e, div_le_iff₀ hθn]; linarith

end PGD
