import Mathlib

/-!
# V007 — ricerca della velocità del Doppler (iterazione 9, fase 2, H16)

Garanzie del modello che guidano il ricevitore con ricerca a griglia della velocità del Doppler
(`research/EXPERIMENTS/009_doppler_rate/code/rate.py`).

* `coherence_ge`, `coherence_sq_ge` (V007a): per una media **campionata** di fasori unitari,
  `|media e^{jφ_k}| ≥ 1 - V/2` e `|media e^{jφ_k}|² ≥ 1 - V`, dove `V` è lo scarto quadratico medio delle fasi
  attorno a una costante qualsiasi `c` (con `c` = media: la varianza). Chiude il passo che in V006 era solo
  numerico (là per la media continua; qui per la somma sui campioni, che è ciò che il ricevitore calcola).
* `grid_cover`, `grid_index_bound` (V007b): una griglia di passo `Δ` centrata in `rc` ha sempre un punto a distanza
  `≤ Δ/2` da qualsiasi velocità vera; se la velocità sta nell'intervallo di ricerca `|r - rc| ≤ M Δ`, quel punto
  è fra i `2M+1` punti esplorati.
* `residual_var_le` (V007c): con scarto `|ε| ≤ Δ/2` la varianza della fase quadratica residua
  `π² ε² T⁴ / 180` (V006a) è al più `π² Δ² T⁴ / 720`.
* `lin_phase_var` (V007d): uno scarto di frequenza `δ` su una finestra centrata di durata `T` dà fase lineare con
  varianza `π² δ² T² / 3`; nel ricevitore lo scarto residuo `ε` sposta il blocco centrato in `t_k` di `δ = ε t_k`.
* `coarse_edge`, `fine_edge` (V007e): numeri del progetto (griglia grossa 0,01 Hz/s con blocchi da 3 s, fine
  0,002 Hz/s con blocchi da 10 s, trama da 60 s): potenza coerente garantita nel blocco peggiore (al bordo).

Lean certifica il modello (fase = polinomio noto nel tempo, ampiezza costante), non il canale fisico.
-/

open Real Complex BigOperators

namespace PGD

/-- V007a (ampiezza): `‖Σ e^{jφ_k}‖ / n ≥ 1 - Σ (φ_k - c)² / (2n)` per ogni costante `c`. -/
theorem coherence_ge {n : ℕ} (hn : 0 < n) (φ : Fin n → ℝ) (c : ℝ) :
    1 - (∑ k, (φ k - c) ^ 2) / (2 * n) ≤ ‖∑ k, Complex.exp ((φ k : ℂ) * I)‖ / n := by
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have h1 : ∑ k, Complex.exp ((φ k : ℂ) * I)
      = (∑ k, Complex.exp (((φ k - c : ℝ) : ℂ) * I)) * Complex.exp ((c : ℂ) * I) := by
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [← Complex.exp_add]
    congr 1
    push_cast
    ring
  have h2 : ‖∑ k, Complex.exp ((φ k : ℂ) * I)‖ = ‖∑ k, Complex.exp (((φ k - c : ℝ) : ℂ) * I)‖ := by
    rw [h1, norm_mul, Complex.norm_exp_ofReal_mul_I, mul_one]
  have h3 : ∑ k, Real.cos (φ k - c) ≤ ‖∑ k, Complex.exp (((φ k - c : ℝ) : ℂ) * I)‖ := by
    have := Complex.re_le_norm (∑ k, Complex.exp (((φ k - c : ℝ) : ℂ) * I))
    rw [Complex.re_sum] at this
    simpa only [Complex.exp_ofReal_mul_I_re] using this
  have h4 : ∑ k, (1 - (φ k - c) ^ 2 / 2) ≤ ∑ k, Real.cos (φ k - c) :=
    Finset.sum_le_sum fun k _ => Real.one_sub_sq_div_two_le_cos
  rw [Finset.sum_sub_distrib, ← Finset.sum_div] at h4
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, mul_one] at h4
  rw [h2, le_div_iff₀ hn']
  have : (1 - (∑ k, (φ k - c) ^ 2) / (2 * n)) * n = n - (∑ k, (φ k - c) ^ 2) / 2 := by
    field_simp
  rw [this]
  linarith

/-- V007a (potenza): `(‖Σ e^{jφ_k}‖ / n)² ≥ 1 - Σ (φ_k - c)² / n`, cioè `|E e^{jφ}|² ≥ 1 - Var(φ)` con `c` = media. -/
theorem coherence_sq_ge {n : ℕ} (hn : 0 < n) (φ : Fin n → ℝ) (c : ℝ) :
    1 - (∑ k, (φ k - c) ^ 2) / n ≤ (‖∑ k, Complex.exp ((φ k : ℂ) * I)‖ / n) ^ 2 := by
  have h := coherence_ge hn φ c
  set x := ‖∑ k, Complex.exp ((φ k : ℂ) * I)‖ / n
  set V := (∑ k, (φ k - c) ^ 2) / n
  have hV : (∑ k, (φ k - c) ^ 2) / (2 * n) = V / 2 := by
    simp only [V]; field_simp
  rw [hV] at h
  nlinarith [sq_nonneg (x - 1)]

/-- V007b: ogni velocità `r` ha un punto della griglia `rc + m Δ` entro `Δ/2`. -/
theorem grid_cover (r rc Δ : ℝ) (hΔ : 0 < Δ) :
    |r - (rc + (round ((r - rc) / Δ) : ℝ) * Δ)| ≤ Δ / 2 := by
  have h := abs_sub_round ((r - rc) / Δ)
  have e : r - (rc + (round ((r - rc) / Δ) : ℝ) * Δ) = Δ * ((r - rc) / Δ - round ((r - rc) / Δ)) := by
    field_simp; ring
  rw [e, abs_mul, abs_of_pos hΔ]
  nlinarith

/-- V007b: se `|r - rc| ≤ M Δ`, l'indice del punto più vicino sta in `[-M, M]` (uno dei `2M+1` punti esplorati). -/
theorem grid_index_bound (r rc Δ : ℝ) (M : ℕ) (hΔ : 0 < Δ) (hr : |r - rc| ≤ M * Δ) :
    |round ((r - rc) / Δ)| ≤ (M : ℤ) := by
  have h := abs_sub_round ((r - rc) / Δ)
  have hx : |(r - rc) / Δ| ≤ M := by
    rw [abs_div, abs_of_pos hΔ, div_le_iff₀ hΔ]; exact hr
  have hm : |((round ((r - rc) / Δ) : ℤ) : ℝ)| < (M : ℝ) + 1 := by
    have := abs_sub_abs_le_abs_sub ((round ((r - rc) / Δ) : ℤ) : ℝ) ((r - rc) / Δ)
    rw [abs_sub_comm] at this
    linarith
  have : ((|round ((r - rc) / Δ)| : ℤ) : ℝ) < ((M : ℤ) : ℝ) + 1 := by
    rw [Int.cast_abs]; push_cast; exact hm
  exact Int.lt_add_one_iff.mp (by exact_mod_cast this)

/-- V007c: con scarto residuo `|ε| ≤ Δ/2` la varianza della fase quadratica residua (V006a) è `≤ π² Δ² T⁴ / 720`. -/
theorem residual_var_le (ε Δ T : ℝ) (h : |ε| ≤ Δ / 2) :
    π ^ 2 * ε ^ 2 * T ^ 4 / 180 ≤ π ^ 2 * Δ ^ 2 * T ^ 4 / 720 := by
  have hε : ε ^ 2 ≤ Δ ^ 2 / 4 := by
    have h0 : 0 ≤ |ε| := abs_nonneg ε
    have : |ε| ^ 2 ≤ (Δ / 2) ^ 2 := pow_le_pow_left₀ h0 h 2
    rw [sq_abs] at this; linarith
  have hp : 0 ≤ π ^ 2 * T ^ 4 := by positivity
  nlinarith

/-- V007d: fase lineare `2π δ t` su una finestra centrata di durata `T`: media del quadrato `π² δ² T² / 3`
(la media della fase è nulla, quindi è la varianza). -/
theorem lin_phase_var (δ T : ℝ) (hT : T ≠ 0) :
    (1 / T) * ∫ t in (-T / 2)..(T / 2), (2 * π * δ * t) ^ 2 = π ^ 2 * δ ^ 2 * T ^ 2 / 3 := by
  have : (fun t : ℝ => (2 * π * δ * t) ^ 2) = fun t => (4 * π ^ 2 * δ ^ 2) * t ^ 2 := by
    funext t; ring
  rw [this, intervalIntegral.integral_const_mul, integral_pow]
  field_simp
  ring

/-- V007e (griglia grossa): scarto `≤ 0,005 Hz/s`, blocco al bordo di una trama da 60 s (`t_k ≤ 30 s`, `δ ≤ 0,15 Hz`),
blocco da 3 s: `1 - Var ≥ 1/3` (perdita di potenza coerente ≤ 4,8 dB nel blocco peggiore). -/
theorem coarse_edge : 1 / 3 ≤ 1 - π ^ 2 * (0.005 * 30) ^ 2 * 3 ^ 2 / 3 := by
  have := Real.pi_lt_d4
  have : 0 < π := Real.pi_pos
  nlinarith

/-- V007e (griglia fine): scarto `≤ 0,001 Hz/s`, blocco al bordo (`δ ≤ 0,03 Hz`), blocco da 10 s: `1 - Var ≥ 0,7`. -/
theorem fine_edge : 0.7 ≤ 1 - π ^ 2 * (0.001 * 30) ^ 2 * 10 ^ 2 / 3 := by
  have := Real.pi_lt_d4
  have : 0 < π := Real.pi_pos
  nlinarith

end PGD
