import Mathlib

/-!
# V028 — S2: potenza ottima dei livelli di una scala a degrado graduale (SNR ignoto)

Versione discreta: `N` livelli con soglie `u_i > 0`, potenze `p_i ≥ 0`, `Σ p_i = 1`,
`R_k(p) = Σ_{i ≤ k} u_i p_i`, obiettivo `J(p) = Σ_k w_k R_k(p)^{−γ}` (`γ > 0`, `w_k ≥ 0`).

* `rpow_neg_tangent` (V028a): `y^{−γ} ≥ x^{−γ} − γ x^{−γ−1}(y − x)` per `x, y > 0` (da `e^z ≥ 1+z` e `log t ≤ t−1`).
* `objective_first_order`, `objective_convex` (V028b): `J(p) ≥ J(p*) + Σ_k w_k(−γ R_k*^{−γ−1})(R_k(p) − R_k(p*))`;
  quindi `J` è convessa su `{p : R_k(p) > 0 ∀k}` (`J(tp+(1−t)q) ≤ tJ(p) + (1−t)J(q)`).
* `kkt_optimal` (V028c): se `p*` soddisfa le condizioni KKT nella forma `g_i ≥ −λ` per ogni `i`, con uguaglianza dove
  `p_i* > 0` (`g_i = ∂J/∂p_i(p*) = −γ Σ_{k ≥ i} w_k u_i R_k*^{−γ−1}`), allora `J(p) ≥ J(p*)` per ogni `p` ammissibile.
* `power_law_stationary`, `power_density` (V028d, continuo, solo algebra): con `f(s) = 1/s`, `R(s) = C s^{1/(1+γ)}`
  soddisfa `γ f(s) R^{−γ−1} = λ/s²` con `λ = γ C^{−(1+γ)}`; `R'(u)/u = C/(1+γ)·u^{1/(1+γ)−2}`.
* `distortion_exponent` (V028e): `R(s)^{−γ} = C^{−γ} s^{−γ/(1+γ)}`.
-/

open Real BigOperators

namespace PGD

/-- V028a: tangente di `x ↦ x^{−γ}`: `y^{−γ} ≥ x^{−γ} − γ x^{−γ−1}(y − x)`. -/
theorem rpow_neg_tangent {x y γ : ℝ} (hx : 0 < x) (hy : 0 < y) (hγ : 0 < γ) :
    x ^ (-γ) - γ * x ^ (-γ - 1) * (y - x) ≤ y ^ (-γ) := by
  set t := y / x with ht
  have ht0 : 0 < t := div_pos hy hx
  -- t^{−γ} = e^{−γ log t} ≥ 1 − γ log t ≥ 1 − γ(t − 1)
  have h1 : 1 - γ * (t - 1) ≤ t ^ (-γ) := by
    rw [Real.rpow_def_of_pos ht0]
    have e1 := Real.add_one_le_exp (Real.log t * -γ)
    have e2 := Real.log_le_sub_one_of_pos ht0
    nlinarith
  have hy' : y = x * t := by rw [ht]; field_simp
  have hyx : y ^ (-γ) = x ^ (-γ) * t ^ (-γ) := by rw [hy', Real.mul_rpow hx.le ht0.le]
  have hx1 : x ^ (-γ - 1) = x ^ (-γ) / x := by
    rw [Real.rpow_sub hx, Real.rpow_one]
  rw [hyx, hx1]
  have hxg : 0 < x ^ (-γ) := Real.rpow_pos_of_pos hx _
  have e3 : x ^ (-γ) - γ * (x ^ (-γ) / x) * (y - x) = x ^ (-γ) * (1 - γ * (t - 1)) := by
    rw [ht]; field_simp
  rw [e3]
  exact mul_le_mul_of_nonneg_left h1 hxg.le

/-- `R_k(p) = Σ_{i ≤ k} u_i p_i`. -/
noncomputable def ladderR {N : ℕ} (u p : Fin N → ℝ) (k : Fin N) : ℝ := ∑ i, if i ≤ k then u i * p i else 0

/-- `J(p) = Σ_k w_k R_k(p)^{−γ}`. -/
noncomputable def ladderJ {N : ℕ} (u w : Fin N → ℝ) (γ : ℝ) (p : Fin N → ℝ) : ℝ :=
  ∑ k, w k * ladderR u p k ^ (-γ)

/-- V028b: disuguaglianza del primo ordine per `J` (nelle variabili `R_k`). -/
theorem objective_first_order {N : ℕ} (u w p q : Fin N → ℝ) {γ : ℝ} (hγ : 0 < γ) (hw : ∀ k, 0 ≤ w k)
    (hRp : ∀ k, 0 < ladderR u p k) (hRq : ∀ k, 0 < ladderR u q k) :
    ladderJ u w γ q + ∑ k, w k * (-γ * ladderR u q k ^ (-γ - 1)) * (ladderR u p k - ladderR u q k)
      ≤ ladderJ u w γ p := by
  unfold ladderJ
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro k _
  have := rpow_neg_tangent (hRq k) (hRp k) hγ
  have := mul_le_mul_of_nonneg_left this (hw k)
  nlinarith

/-- `R` è lineare: `R_k(t p + (1−t) q) = t R_k(p) + (1−t) R_k(q)`. -/
lemma ladderR_comb {N : ℕ} (u p q : Fin N → ℝ) (t : ℝ) (k : Fin N) :
    ladderR u (fun i => t * p i + (1 - t) * q i) k = t * ladderR u p k + (1 - t) * ladderR u q k := by
  unfold ladderR
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  split_ifs <;> ring

/-- V028b: `J` è convessa (dove tutti gli `R_k` sono positivi). -/
theorem objective_convex {N : ℕ} (u w p q : Fin N → ℝ) {γ t : ℝ} (hγ : 0 < γ) (hw : ∀ k, 0 ≤ w k)
    (ht0 : 0 ≤ t) (ht1 : t ≤ 1) (hRp : ∀ k, 0 < ladderR u p k) (hRq : ∀ k, 0 < ladderR u q k) :
    ladderJ u w γ (fun i => t * p i + (1 - t) * q i) ≤ t * ladderJ u w γ p + (1 - t) * ladderJ u w γ q := by
  set z : Fin N → ℝ := fun i => t * p i + (1 - t) * q i
  have hRz : ∀ k, 0 < ladderR u z k := by
    intro k
    rw [ladderR_comb]
    rcases ht0.eq_or_lt with h | h
    · rw [← h]; simp [hRq k]
    · have := hRp k; have := hRq k; nlinarith
  have hp := objective_first_order u w p z hγ hw hRp hRz
  have hq := objective_first_order u w q z hγ hw hRq hRz
  -- t·(R(p) − R(z)) + (1−t)·(R(q) − R(z)) = 0
  have hlin : ∀ k, t * (ladderR u p k - ladderR u z k) + (1 - t) * (ladderR u q k - ladderR u z k) = 0 := by
    intro k; rw [ladderR_comb]; ring
  have hsum : t * (∑ k, w k * (-γ * ladderR u z k ^ (-γ - 1)) * (ladderR u p k - ladderR u z k))
      + (1 - t) * (∑ k, w k * (-γ * ladderR u z k ^ (-γ - 1)) * (ladderR u q k - ladderR u z k)) = 0 := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_eq_zero
    intro k _
    have := hlin k
    have e : t * (w k * (-γ * ladderR u z k ^ (-γ - 1)) * (ladderR u p k - ladderR u z k))
        + (1 - t) * (w k * (-γ * ladderR u z k ^ (-γ - 1)) * (ladderR u q k - ladderR u z k))
        = w k * (-γ * ladderR u z k ^ (-γ - 1)) * (t * (ladderR u p k - ladderR u z k)
          + (1 - t) * (ladderR u q k - ladderR u z k)) := by ring
    rw [e, this, mul_zero]
  have h1 := mul_le_mul_of_nonneg_left hp ht0
  have h2 := mul_le_mul_of_nonneg_left hq (by linarith : (0:ℝ) ≤ 1 - t)
  nlinarith

/-- Gradiente: `g_i(p*) = −γ Σ_{k ≥ i} w_k u_i R_k(p*)^{−γ−1}`. -/
noncomputable def ladderGrad {N : ℕ} (u w : Fin N → ℝ) (γ : ℝ) (q : Fin N → ℝ) (i : Fin N) : ℝ :=
  ∑ k, if i ≤ k then w k * (-γ * ladderR u q k ^ (-γ - 1)) * u i else 0

/-- Il termine del primo ordine scritto con il gradiente (scambio delle somme). -/
lemma first_order_grad {N : ℕ} (u w p q : Fin N → ℝ) (γ : ℝ) :
    ∑ k, w k * (-γ * ladderR u q k ^ (-γ - 1)) * (ladderR u p k - ladderR u q k)
      = ∑ i, ladderGrad u w γ q i * (p i - q i) := by
  unfold ladderGrad ladderR
  simp_rw [← Finset.sum_sub_distrib, Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun k _ => ?_
  split_ifs <;> ring

/-- V028c: sufficienza delle condizioni KKT (forma concreta): `g_i ≥ −λ` per ogni `i`, `g_i = −λ` dove `p*_i > 0`,
`Σ p = Σ p* = 1`, `p ≥ 0`, `p* ≥ 0` ⇒ `J(p) ≥ J(p*)`. -/
theorem kkt_optimal {N : ℕ} (u w p q : Fin N → ℝ) {γ lam : ℝ} (hγ : 0 < γ) (hw : ∀ k, 0 ≤ w k)
    (hRp : ∀ k, 0 < ladderR u p k) (hRq : ∀ k, 0 < ladderR u q k)
    (hp0 : ∀ i, 0 ≤ p i) (hq0 : ∀ i, 0 ≤ q i) (hp1 : ∑ i, p i = 1) (hq1 : ∑ i, q i = 1)
    (hge : ∀ i, -lam ≤ ladderGrad u w γ q i) (hcomp : ∀ i, 0 < q i → ladderGrad u w γ q i = -lam) :
    ladderJ u w γ q ≤ ladderJ u w γ p := by
  have h := objective_first_order u w p q hγ hw hRp hRq
  rw [first_order_grad] at h
  -- Σ g_i (p_i − q_i) ≥ 0
  have hgq : ∀ i, ladderGrad u w γ q i * q i = -lam * q i := by
    intro i
    rcases (hq0 i).eq_or_lt with h0 | h0
    · rw [← h0]; ring
    · rw [hcomp i h0]
  have hgp : ∀ i, -lam * p i ≤ ladderGrad u w γ q i * p i := fun i => mul_le_mul_of_nonneg_right (hge i) (hp0 i)
  have hnn : 0 ≤ ∑ i, ladderGrad u w γ q i * (p i - q i) := by
    have e : ∑ i, ladderGrad u w γ q i * (p i - q i)
        = ∑ i, ladderGrad u w γ q i * p i - ∑ i, ladderGrad u w γ q i * q i := by
      rw [← Finset.sum_sub_distrib]; exact Finset.sum_congr rfl fun i _ => by ring
    rw [e]
    have s1 : ∑ i, -lam * p i ≤ ∑ i, ladderGrad u w γ q i * p i := Finset.sum_le_sum fun i _ => hgp i
    have s2 : ∑ i, ladderGrad u w γ q i * q i = ∑ i, -lam * q i := Finset.sum_congr rfl fun i _ => hgq i
    rw [← Finset.mul_sum] at s1
    rw [s2, ← Finset.mul_sum, hq1]
    rw [hp1] at s1
    linarith
  linarith

/-- V028d: con `f(s) = 1/s` e `R(s) = C s^{1/(1+γ)}`: `γ f(s) R^{−γ−1} = λ/s²`, `λ = γ C^{−(1+γ)}`. -/
theorem power_law_stationary {C γ s : ℝ} (hC : 0 < C) (hγ : 0 < γ) (hs : 0 < s) :
    γ * (1 / s) * (C * s ^ (1 / (1 + γ))) ^ (-γ - 1) = γ * C ^ (-(1 + γ)) / s ^ 2 := by
  have h1 : (C * s ^ (1 / (1 + γ))) ^ (-γ - 1) = C ^ (-γ - 1) * (s ^ (1 / (1 + γ))) ^ (-γ - 1) :=
    Real.mul_rpow hC.le (Real.rpow_nonneg hs.le _)
  have h2 : (s ^ (1 / (1 + γ))) ^ (-γ - 1) = s ^ (-1 : ℝ) := by
    rw [← Real.rpow_mul hs.le]; congr 1; field_simp; ring
  rw [h1, h2, Real.rpow_neg_one, show (-γ - 1) = -(1 + γ) by ring]
  field_simp

/-- V028d: densità di potenza `ρ(u) = R'(u)/u = C/(1+γ)·u^{1/(1+γ)−2}`. -/
theorem power_density {C γ v : ℝ} (hγ : 0 < γ) (hv : 0 < v) :
    HasDerivAt (fun x => C * x ^ (1 / (1 + γ))) (C * (1 / (1 + γ) * v ^ (1 / (1 + γ) - 1))) v ∧
      C * (1 / (1 + γ) * v ^ (1 / (1 + γ) - 1)) / v = C / (1 + γ) * v ^ (1 / (1 + γ) - 2) := by
  constructor
  · exact (Real.hasDerivAt_rpow_const (Or.inl hv.ne')).const_mul C
  · have : v ^ (1 / (1 + γ) - 1) / v = v ^ (1 / (1 + γ) - 2) := by
      rw [show (1 / (1 + γ) - 2) = (1 / (1 + γ) - 1) - 1 by ring, Real.rpow_sub hv (1 / (1 + γ) - 1) 1, Real.rpow_one]
    rw [show C * (1 / (1 + γ) * v ^ (1 / (1 + γ) - 1)) / v = C / (1 + γ) * (v ^ (1 / (1 + γ) - 1) / v) by ring,
      this]

/-- V028e: `R(s)^{−γ} = C^{−γ} s^{−γ/(1+γ)}` (esponente della distorsione attesa `γ/(1+γ)`). -/
theorem distortion_exponent {C γ s : ℝ} (hC : 0 < C) (hγ : 0 < γ) (hs : 0 < s) :
    (C * s ^ (1 / (1 + γ))) ^ (-γ) = C ^ (-γ) * s ^ (-(γ / (1 + γ))) := by
  rw [Real.mul_rpow hC.le (Real.rpow_nonneg hs.le _), ← Real.rpow_mul hs.le]
  congr 2; ring

end PGD
