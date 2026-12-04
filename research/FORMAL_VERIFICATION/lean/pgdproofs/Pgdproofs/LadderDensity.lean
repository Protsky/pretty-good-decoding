import Mathlib
import Pgdproofs.AntiConc

/-!
# V016 — T3: densità ottima della scala di profili

Modello (iter. 8, `008_dense_ladder/calcolo.txt`): i byte del profilo progettato per SNR `t` (dB) crescono come
`B(t) = B₀ e^{βt}` (β ≈ 0,213/dB). Con una scala a gradini di passo `D` e SNR vero uniforme sul gradino si perde
`u ∈ [0, D)` dB; l'efficienza media è `η(D) = (1/D)∫₀ᴰ e^{−βu} du = (1 − e^{−βD})/(βD)`.

* `ladder_integral`, `ladder_eff` (V016a): l'integrale e la forma chiusa di `η`.
* `exp_neg_le_quad`, `exp_neg_ge_cubic`, `eff_bounds` (V016b): con `x = βD ≥ 0`:
  `1 − x/2 ≤ η ≤ 1 − x/2 + x²/6`.
* `eff_antitone`, `halving_bounds` (V016c): `η` decresce col passo; dimezzare il passo divide la perdita `ℓ = 1 − η`
  per 2 a meno di fattori espliciti: `(1 − x/6)·ℓ(x)/2 ≤ ℓ(x/2)` e `ℓ(x/2)·(1 − x/3) ≤ ℓ(x)/2` (per `x ≤ 3`).
* `ladder_opt` (V016d): perdita totale in dB equivalenti `L(D) = A·D + c·log(R/D)` (`A`: costo del gradino,
  `c`: costo per nat delle firme, da V010d) ha minimo globale su `D > 0` in `D* = c/A`.
-/

open Real Set intervalIntegral

namespace PGD

/-- V016a: `∫₀ᴰ e^{−βu} du = (1 − e^{−βD})/β`. -/
theorem ladder_integral {β D : ℝ} (hβ : 0 < β) :
    ∫ u in (0:ℝ)..D, exp (-β * u) = (1 - exp (-β * D)) / β := by
  have h := intervalIntegral.integral_comp_mul_left (fun x => exp x) (c := -β) (a := 0) (b := D)
    (by linarith : (-β) ≠ 0)
  rw [h, integral_exp, mul_zero, Real.exp_zero, smul_eq_mul]
  field_simp
  ring

/-- Efficienza media della scala a gradini di passo `D`. -/
noncomputable def ladderEff (β D : ℝ) : ℝ := (1 / D) * ∫ u in (0:ℝ)..D, exp (-β * u)

/-- V016a: forma chiusa `η(D) = (1 − e^{−βD})/(βD)`. -/
theorem ladder_eff {β D : ℝ} (hβ : 0 < β) (hD : 0 < D) :
    ladderEff β D = (1 - exp (-(β * D))) / (β * D) := by
  unfold ladderEff; rw [ladder_integral hβ]; field_simp

/-- `e^{−x} ≤ 1 − x + x²/2` per `x ≥ 0`. -/
theorem exp_neg_le_quad {x : ℝ} (hx : 0 ≤ x) : exp (-x) ≤ 1 - x + x ^ 2 / 2 := by
  let g : ℝ → ℝ := fun y => 1 - y + y ^ 2 / 2 - exp (-y)
  have hd : ∀ y, HasDerivAt g (-1 + y + exp (-y)) y := by
    intro y
    have h1 := ((hasDerivAt_id y).pow 2).div_const 2
    have h2 := (hasDerivAt_neg y).exp
    have := (((hasDerivAt_const y (1:ℝ)).sub (hasDerivAt_id y)).add h1).sub h2
    convert this using 1
    · funext z; simp only [g, Pi.sub_apply, Pi.add_apply, Pi.pow_apply, id]
    · simp
  have hmono : MonotoneOn g (Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici 0)
    · exact (fun y => (hd y).continuousAt) |> fun h => continuousOn_of_forall_continuousAt (fun y _ => h y)
    · exact fun y _ => (hd y).differentiableAt.differentiableWithinAt
    · intro y _
      rw [(hd y).deriv]
      have := Real.add_one_le_exp (-y); linarith
  have := hmono (Set.mem_Ici.mpr (le_refl (0:ℝ))) (show x ∈ Ici (0:ℝ) from hx) hx
  simp only [g] at this
  norm_num at this
  linarith

/-- `e^{−x} ≥ 1 − x + x²/2 − x³/6` per `x ≥ 0`. -/
theorem exp_neg_ge_cubic {x : ℝ} (hx : 0 ≤ x) : 1 - x + x ^ 2 / 2 - x ^ 3 / 6 ≤ exp (-x) := by
  let h : ℝ → ℝ := fun y => exp (-y) - (1 - y + y ^ 2 / 2 - y ^ 3 / 6)
  have hd : ∀ y, HasDerivAt h (-exp (-y) + 1 - y + y ^ 2 / 2) y := by
    intro y
    have h2 := (hasDerivAt_neg y).exp
    have h3 := ((hasDerivAt_id y).pow 2).div_const 2
    have h4 := ((hasDerivAt_id y).pow 3).div_const 6
    have := h2.sub ((((hasDerivAt_const y (1:ℝ)).sub (hasDerivAt_id y)).add h3).sub h4)
    convert this using 1
    · funext z; simp only [h, Pi.sub_apply, Pi.add_apply, Pi.pow_apply, id]
    · simp; ring
  have hmono : MonotoneOn h (Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici 0)
    · exact continuousOn_of_forall_continuousAt (fun y _ => (hd y).continuousAt)
    · exact fun y _ => (hd y).differentiableAt.differentiableWithinAt
    · intro y hy
      rw [(hd y).deriv]
      have := exp_neg_le_quad (interior_subset hy : y ∈ Ici (0:ℝ))
      linarith
  have := hmono (Set.mem_Ici.mpr (le_refl (0:ℝ))) (show x ∈ Ici (0:ℝ) from hx) hx
  simp only [h] at this
  norm_num at this
  linarith

/-- V016b: `1 − x/2 ≤ (1 − e^{−x})/x ≤ 1 − x/2 + x²/6` per `x > 0`. -/
theorem eff_bounds {x : ℝ} (hx : 0 < x) :
    1 - x / 2 ≤ (1 - exp (-x)) / x ∧ (1 - exp (-x)) / x ≤ 1 - x / 2 + x ^ 2 / 6 := by
  have h1 := exp_neg_le_quad hx.le
  have h2 := exp_neg_ge_cubic hx.le
  constructor
  · rw [le_div_iff₀ hx]; nlinarith
  · rw [div_le_iff₀ hx]; nlinarith

/-- V016c: `x ↦ (1 − e^{−x})/x` è decrescente su `x > 0` (η decresce con il passo). -/
theorem eff_antitone : AntitoneOn (fun x : ℝ => (1 - exp (-x)) / x) (Ioi 0) := by
  have hd : ∀ x, 0 < x → HasDerivAt (fun x : ℝ => (1 - exp (-x)) / x)
      ((exp (-x) * x - (1 - exp (-x))) / x ^ 2) x := by
    intro x hx
    have := ((hasDerivAt_const x (1:ℝ)).sub (hasDerivAt_neg x).exp).div (hasDerivAt_id x) hx.ne'
    convert this using 1
    · rfl
    · simp
  apply antitoneOn_of_deriv_nonpos (convex_Ioi 0)
  · exact continuousOn_of_forall_continuousAt (fun x hx => (hd x hx).continuousAt)
  · intro x hx; rw [interior_Ioi] at hx; exact (hd x hx).differentiableAt.differentiableWithinAt
  · intro x hx
    rw [interior_Ioi] at hx
    rw [(hd x hx).deriv]
    apply div_nonpos_of_nonpos_of_nonneg _ (by positivity)
    -- e^{−x}(1+x) ≤ 1  ⇔  1 + x ≤ e^x
    have h1 := Real.add_one_le_exp x
    have h2 : exp (-x) * exp x = 1 := by rw [← Real.exp_add]; simp
    nlinarith [Real.exp_pos (-x)]

/-- V016c: dimezzare il passo divide la perdita per 2, con fattori espliciti (`ℓ(x) = 1 − (1−e^{−x})/x`). -/
theorem halving_bounds {x : ℝ} (hx : 0 < x) (hx3 : x ≤ 3) :
    (1 - x / 6) * (1 - (1 - exp (-x)) / x) / 2 ≤ 1 - (1 - exp (-(x / 2))) / (x / 2) ∧
      (1 - (1 - exp (-(x / 2))) / (x / 2)) * (1 - x / 3) ≤ (1 - (1 - exp (-x)) / x) / 2 := by
  obtain ⟨a1, a2⟩ := eff_bounds hx
  obtain ⟨b1, b2⟩ := eff_bounds (by linarith : 0 < x / 2)
  have hl : 0 ≤ 1 - (1 - exp (-x)) / x := by linarith [(eff_bounds hx).2, show 0 ≤ x / 2 - x ^ 2 / 6 by nlinarith]
  constructor
  · have hc : 0 ≤ 1 - x / 6 := by linarith
    have : (1 - x / 6) * (1 - (1 - exp (-x)) / x) ≤ (1 - x / 6) * (x / 2) :=
      mul_le_mul_of_nonneg_left (by linarith) hc
    nlinarith
  · have hc : 0 ≤ 1 - x / 3 := by linarith
    have : (1 - (1 - exp (-(x / 2))) / (x / 2)) * (1 - x / 3) ≤ (x / 4) * (1 - x / 3) :=
      mul_le_mul_of_nonneg_right (by linarith) hc
    nlinarith

/-- V016d: `L(D) = A·D + c·log(R/D)` ha minimo globale su `D > 0` in `D* = c/A`. -/
theorem ladder_opt {A c R D : ℝ} (hA : 0 < A) (hc : 0 < c) (hR : 0 < R) (hD : 0 < D) :
    A * (c / A) + c * Real.log (R / (c / A)) ≤ A * D + c * Real.log (R / D) := by
  have hs : 0 < c / A := div_pos hc hA
  -- log(D/D*) ≤ D/D* − 1
  have hlog := Real.log_le_sub_one_of_pos (div_pos hD hs)
  have e : Real.log (R / D) = Real.log (R / (c / A)) - Real.log (D / (c / A)) := by
    rw [← Real.log_div (by positivity) (by positivity)]; congr 1; field_simp
  rw [e]
  have h1 : c * Real.log (D / (c / A)) ≤ c * (D / (c / A) - 1) := mul_le_mul_of_nonneg_left hlog hc.le
  have h2 : c * (D / (c / A) - 1) = A * D - c := by field_simp
  have h3 : A * (c / A) = c := by field_simp
  nlinarith

end PGD
