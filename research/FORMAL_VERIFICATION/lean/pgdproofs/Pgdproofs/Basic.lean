import Mathlib

/-!
# PGD — risultati formalizzati

* V001: con rumore gaussiano indipendente (BPSK, guadagno `a` noto, varianze `s k ^ 2`)
  la LLR congiunta di `n` osservazioni è la somma delle LLR delle singole osservazioni,
  e vale `∑ 2 a y_k / s_k²`.
* V004c: per `x > 0`, `log (1 + x) > x / (1 + x)` (passo chiave di V004: la capacità a potenza
  fissa `B log(1 + P/(N0 B))` è crescente nella banda).

Una dimostrazione certifica il modello matematico, non la fisica del canale.
-/

open Real Finset

namespace PGD

/-- Log-verosimiglianza gaussiana (a meno di costanti che non dipendono dal simbolo `x`). -/
noncomputable def logp (a y s x : ℝ) : ℝ := -(y - a * x) ^ 2 / (2 * s ^ 2)

/-- V001a: LLR di una singola osservazione. -/
theorem llr_single (a y s : ℝ) (hs : s ≠ 0) :
    logp a y s 1 - logp a y s (-1) = 2 * a * y / s ^ 2 := by
  unfold logp
  field_simp
  ring

/-- V001: con osservazioni indipendenti la log-verosimiglianza congiunta è la somma delle
log-verosimiglianze; quindi la LLR congiunta è la somma delle LLR, pari a `∑ 2 a y_k / s_k²`. -/
theorem llr_joint_eq_sum {n : ℕ} (a : ℝ) (y s : Fin n → ℝ) (hs : ∀ k, s k ≠ 0) :
    (∑ k, logp a (y k) (s k) 1) - (∑ k, logp a (y k) (s k) (-1))
      = ∑ k, 2 * a * y k / s k ^ 2 := by
  rw [← Finset.sum_sub_distrib]
  exact Finset.sum_congr rfl (fun k _ => llr_single a (y k) (s k) (hs k))

/-- V004c: `log (1 + x) > x / (1 + x)` per `x > 0`. -/
theorem log_one_add_gt (x : ℝ) (hx : 0 < x) : x / (1 + x) < log (1 + x) := by
  have h1 : 0 < 1 + x := by linarith
  have hpos : 0 < 1 / (1 + x) := by positivity
  have hne : 1 / (1 + x) ≠ 1 := by
    rw [ne_eq, div_eq_one_iff_eq h1.ne']
    linarith
  have key := Real.log_lt_sub_one_of_pos hpos hne
  rw [one_div, Real.log_inv] at key
  have : (1 + x)⁻¹ - 1 = -(x / (1 + x)) := by
    field_simp
    ring
  linarith

/-- V004 (forma completa): `g(x) = log(1+x) - x/(1+x)` è positiva per `x > 0`,
cioè `dC/dB · ln 2 > 0` con `x = P/(N0 B)`. -/
theorem capacity_slope_pos (P N0 B : ℝ) (hP : 0 < P) (hN : 0 < N0) (hB : 0 < B) :
    0 < log (1 + P / (N0 * B)) - (P / (N0 * B)) / (1 + P / (N0 * B)) := by
  have hx : 0 < P / (N0 * B) := by positivity
  linarith [log_one_add_gt _ hx]

/-- Derivata di `B ↦ B log(1 + c/B)` per `B > 0`. -/
theorem hasDerivAt_cap (c B : ℝ) (hc : 0 < c) (hB : 0 < B) :
    HasDerivAt (fun B => B * log (1 + c / B))
      (log (1 + c / B) - (c / B) / (1 + c / B)) B := by
  have h1 : 0 < 1 + c / B := by positivity
  have hd : HasDerivAt (fun B => 1 + c / B) (-c / B ^ 2) B := by
    have := (hasDerivAt_inv hB.ne').const_mul c
    simpa [div_eq_mul_inv, neg_div, mul_neg] using this.const_add 1
  have hl := hd.log h1.ne'
  have hm := (hasDerivAt_id' B).mul hl
  convert hm using 1
  field_simp
  ring

/-- V004 (forma completa): a potenza fissa `C(B) = B log(1 + P/(N0 B))` (in nat) è strettamente
crescente nella banda `B > 0`. -/
theorem capacity_strictMonoOn (c : ℝ) (hc : 0 < c) :
    StrictMonoOn (fun B => B * log (1 + c / B)) (Set.Ioi 0) := by
  apply strictMonoOn_of_deriv_pos (convex_Ioi 0)
  · intro B hB
    exact (hasDerivAt_cap c B hc hB).continuousAt.continuousWithinAt
  · intro B hB
    rw [interior_Ioi] at hB
    rw [(hasDerivAt_cap c B hc hB).deriv]
    have hx : 0 < c / B := div_pos hc hB
    linarith [log_one_add_gt _ hx]

/-- V004a: a potenza fissa, per banda infinita `B log(1 + c/B) → c` (in nat; in bit `P/(N0 ln 2)`). -/
theorem capacity_tendsto (c : ℝ) :
    Filter.Tendsto (fun B => B * log (1 + c / B)) Filter.atTop (nhds c) :=
  Real.tendsto_mul_log_one_add_div_atTop c

/-! ### V002 — due rami con rumore gaussiano correlato (varianza `s²`, correlazione `ρ`, `|ρ| < 1`) -/

/-- Covarianza dei due rami. -/
def Sig (s ρ : ℝ) : Matrix (Fin 2) (Fin 2) ℝ := !![s ^ 2, ρ * s ^ 2; ρ * s ^ 2, s ^ 2]

/-- Inversa esplicita della covarianza. -/
noncomputable def SigInv (s ρ : ℝ) : Matrix (Fin 2) (Fin 2) ℝ :=
  (1 / (s ^ 2 * (1 - ρ ^ 2))) • !![1, -ρ; -ρ, 1]

theorem sigInv_mul_sig (s ρ : ℝ) (hs : s ≠ 0) (hρ : ρ ^ 2 ≠ 1) :
    SigInv s ρ * Sig s ρ = 1 := by
  have h1 : 1 - ρ ^ 2 ≠ 0 := sub_ne_zero.mpr (Ne.symm hρ)
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [SigInv, Sig, Matrix.mul_apply, Fin.sum_univ_two] <;> field_simp <;> ring

/-- Forma quadratica `vᵀ Σ⁻¹ v`. -/
noncomputable def quad (s ρ : ℝ) (v : Fin 2 → ℝ) : ℝ := dotProduct v (Matrix.mulVec (SigInv s ρ) v)

/-- V002a/b: LLR ottima con rumore correlato = `2a·1ᵀΣ⁻¹y = 2a(y₁+y₂)/(s²(1+ρ))`. -/
theorem llr_correlated (a s ρ y₁ y₂ : ℝ) (hs : s ≠ 0) (hρ1 : 1 + ρ ≠ 0) (hρ2 : 1 - ρ ≠ 0) :
    (-(quad s ρ ![y₁ - a, y₂ - a]) / 2) - (-(quad s ρ ![y₁ + a, y₂ + a]) / 2)
      = 2 * a * (y₁ + y₂) / (s ^ 2 * (1 + ρ)) := by
  have h : 1 - ρ ^ 2 ≠ 0 := by
    have : 1 - ρ ^ 2 = (1 - ρ) * (1 + ρ) := by ring
    rw [this]; exact mul_ne_zero hρ2 hρ1
  simp [quad, SigInv, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
  field_simp
  ring

/-- V002b: SNR combinato `a²·1ᵀΣ⁻¹1 = 2a²/(s²(1+ρ))`. -/
theorem snr_correlated (a s ρ : ℝ) (hs : s ≠ 0) (hρ1 : 1 + ρ ≠ 0) (hρ2 : 1 - ρ ≠ 0) :
    a ^ 2 * quad s ρ ![1, 1] = 2 * a ^ 2 / (s ^ 2 * (1 + ρ)) := by
  have h : 1 - ρ ^ 2 ≠ 0 := by
    have : 1 - ρ ^ 2 = (1 - ρ) * (1 + ρ) := by ring
    rw [this]; exact mul_ne_zero hρ2 hρ1
  simp [quad, SigInv, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
  field_simp
  ring

/-! ### V003 — Cramér-Rao della frequenza di un tono complesso con fase incognita
Informazione di Fisher (ampiezza `A` nota, AWGN con densità `N0`, finestra centrata `[-T/2, T/2]`):
`I_ff = (2A²/N0)∫(2πt)²`, `I_fφ = (2A²/N0)∫2πt`, `I_φφ = (2A²/N0)T`; CRB(f) = `[J⁻¹]₀₀ = I_φφ/(I_ff I_φφ − I_fφ²)`. -/

theorem fisher_cross_zero (A T N0 : ℝ) :
    2 * A ^ 2 / N0 * ∫ t in (-T / 2)..(T / 2), 2 * π * t = 0 := by
  rw [intervalIntegral.integral_const_mul, integral_id]
  ring

theorem fisher_ff (A T N0 : ℝ) :
    2 * A ^ 2 / N0 * ∫ t in (-T / 2)..(T / 2), (2 * π * t) ^ 2
      = 2 * A ^ 2 / N0 * (4 * π ^ 2 * T ^ 3 / 12) := by
  have : (fun t : ℝ => (2 * π * t) ^ 2) = fun t => (4 * π ^ 2) * t ^ 2 := by
    funext t; ring
  rw [this, intervalIntegral.integral_const_mul, integral_pow]
  ring

/-- V003b: CRB(f) = 6 / ((2π)² (E/N0) T²) con `E = A² T`. -/
theorem crb_freq (A T N0 : ℝ) (hA : A ≠ 0) (hT : T ≠ 0) (hN : N0 ≠ 0) :
    (2 * A ^ 2 / N0 * T) /
      ((2 * A ^ 2 / N0 * ∫ t in (-T / 2)..(T / 2), (2 * π * t) ^ 2) * (2 * A ^ 2 / N0 * T)
        - (2 * A ^ 2 / N0 * ∫ t in (-T / 2)..(T / 2), 2 * π * t) ^ 2)
      = 6 / ((2 * π) ^ 2 * (A ^ 2 * T / N0) * T ^ 2) := by
  rw [fisher_cross_zero, fisher_ff]
  have hp : π ≠ 0 := Real.pi_ne_zero
  field_simp
  ring

/-! ### V005 (iter. 8) — perdita da granularità di una scala di profili, regime lineare
Con SNR = gradino + `u`, `u` uniforme in `[0, D]`, la frazione di byte ottenuta è `exp(-a u)` (`a = ln 10 / 10`);
la media è `(1 - exp(-aD))/(aD)`. -/

theorem ladder_mean (a D : ℝ) (ha : 0 < a) (hD : 0 < D) :
    (1 / D) * ∫ u in (0 : ℝ)..D, exp (-a * u) = (1 - exp (-a * D)) / (a * D) := by
  have hderiv : ∀ x ∈ Set.uIcc (0 : ℝ) D,
      HasDerivAt (fun u => -exp (-a * u) / a) (exp (-a * x)) x := by
    intro x _
    have h0 : HasDerivAt (fun u : ℝ => -a * u) (-a) x := by
      simpa using (hasDerivAt_id' x).const_mul (-a)
    have h : HasDerivAt (fun u => exp (-a * u)) (exp (-a * x) * (-a)) x := h0.exp
    have h2 : HasDerivAt (fun u => -exp (-a * u) / a) (-(exp (-a * x) * (-a)) / a) x :=
      h.neg.div_const a
    convert h2 using 1
    field_simp
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hderiv
    (by apply Continuous.intervalIntegrable; fun_prop)]
  simp
  field_simp
  ring

/-- Limiti: `exp(-x) < (1 - exp(-x))/x < 1` per `x > 0` (caso peggiore < media < scala continua). -/
theorem ladder_bounds (x : ℝ) (hx : 0 < x) :
    exp (-x) < (1 - exp (-x)) / x ∧ (1 - exp (-x)) / x < 1 := by
  have he : 0 < exp (-x) := exp_pos _
  have h1 : x + 1 < exp x := by linarith [add_one_lt_exp hx.ne']
  have h2 : -x + 1 < exp (-x) := add_one_lt_exp (by linarith)
  have hmul : exp (-x) * exp x = 1 := by rw [← exp_add]; simp
  constructor
  · rw [lt_div_iff₀ hx]
    nlinarith
  · rw [div_lt_one hx]
    linarith

/-- Monotonia: la frazione media `(1 - exp(-x))/x` è strettamente decrescente su `x > 0`
(passo più fitto ⇒ più byte in media). -/
theorem ladder_antitone : StrictAntiOn (fun x : ℝ => (1 - exp (-x)) / x) (Set.Ioi 0) := by
  have hd : ∀ x : ℝ, 0 < x → HasDerivAt (fun x : ℝ => (1 - exp (-x)) / x)
      ((exp (-x) * x - (1 - exp (-x))) / x ^ 2) x := by
    intro x hx
    have h := ((hasDerivAt_neg x).exp.const_sub 1).div (hasDerivAt_id x) hx.ne'
    convert h using 1
    · funext y; simp only [Pi.div_apply, id]
    · simp only [id]; ring
  apply strictAntiOn_of_deriv_neg (convex_Ioi 0)
  · intro x hx
    exact (hd x hx).continuousAt.continuousWithinAt
  · intro x hx
    rw [interior_Ioi] at hx
    rw [(hd x hx).deriv]
    apply div_neg_of_neg_of_pos _ (pow_pos hx 2)
    have h1 : x + 1 < exp x := by linarith [add_one_lt_exp (ne_of_gt hx)]
    have hmul : exp (-x) * exp x = 1 := by rw [← exp_add]; simp
    have he : 0 < exp (-x) := exp_pos _
    nlinarith

/-! ### V006 (iter. 9) — perdita di coerenza per Doppler variabile
Fase residua `φ(t) = π r t²` su `[-T/2, T/2]`. Si dimostra `Var(t²) = T⁴/180` e la disuguaglianza puntuale
`cos x ≥ 1 - x²/2` che dà `|E e^{jφ}| ≥ E cos(φ - c) ≥ 1 - E(φ-c)²/2`. -/

theorem mean_t2 (T : ℝ) (hT : T ≠ 0) :
    (1 / T) * ∫ t in (-T / 2)..(T / 2), t ^ 2 = T ^ 2 / 12 := by
  rw [integral_pow]; field_simp; ring

theorem mean_t4 (T : ℝ) (hT : T ≠ 0) :
    (1 / T) * ∫ t in (-T / 2)..(T / 2), t ^ 4 = T ^ 4 / 80 := by
  rw [integral_pow]; field_simp; ring

/-- V006a: varianza di `t²` per `t` uniforme su una finestra centrata di durata `T`. -/
theorem var_t2 (T : ℝ) (hT : T ≠ 0) :
    (1 / T) * (∫ t in (-T / 2)..(T / 2), t ^ 4) - ((1 / T) * ∫ t in (-T / 2)..(T / 2), t ^ 2) ^ 2
      = T ^ 4 / 180 := by
  rw [mean_t4 T hT, mean_t2 T hT]; ring

/-- V006b (passo puntuale): `cos x ≥ 1 - x²/2`, da cui la perdita di coerenza è al più `Var(φ)/2` in ampiezza. -/
theorem cos_ge_one_sub (x : ℝ) : 1 - x ^ 2 / 2 ≤ cos x := Real.one_sub_sq_div_two_le_cos

/-- V006c: soglia del limite inferiore. Con `Var(φ) = π² r² T⁴/180`, il limite `1 - Var(φ)` vale `1/2` esattamente per
`r = √90 / (π T²)`. -/
theorem rate_half (T : ℝ) (hT : T ≠ 0) :
    1 - π ^ 2 * (Real.sqrt 90 / (π * T ^ 2)) ^ 2 * T ^ 4 / 180 = 1 / 2 := by
  have hp : π ≠ 0 := Real.pi_ne_zero
  have hs : Real.sqrt 90 ^ 2 = 90 := Real.sq_sqrt (by norm_num)
  field_simp
  rw [hs]
  ring

end PGD
