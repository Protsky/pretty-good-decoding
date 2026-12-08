import Mathlib

/-!
# V009 — legge del pilota ottimo (congettura C2)

Modello (ipotesi dichiarate, da T1 e dalla combinazione dei dati su K registrazioni):
* aggancio congiunto: serve `S ≥ a / (p √K)` (legge √K, V008d);
* decodifica dei dati combinati su K registrazioni: serve `S ≥ b / ((1-p) K)`;
* `S_req(p, K) = max (a/(p√K)) (b/((1-p)K))`, con `a, b > 0`, `0 < p < 1`, `K > 0`.

Risultati:
* `pilot_opt_r` / `pilot_opt` (V009a): per ogni `p` `S_req ≥ (a√K + b)/K`, con uguaglianza a `p* = a√K/(a√K + b)`.
* `pilot_opt_mono` (V009b): `p*` cresce con `K`.
* `regime_bounds` (V009c): `1/2 ≤ S*(2K)/S*(K) ≤ 1/√2` per ogni `K > 0` (fra −3 dB e −1,5 dB per raddoppio).
* `separate_cap` (V009d): se l'aggancio separato ha una soglia `a0/p` che non scende con `K`, allora `S_req ≥ a0`
  per ogni `K` e `p`: le registrazioni in più non abbassano la soglia sotto `a0`.

Lean certifica il modello, non il canale fisico.
-/

open Real

namespace PGD

/-- `S*` in funzione di `r = √K`. -/
noncomputable def sstar (a b r : ℝ) : ℝ := (a * r + b) / r ^ 2

/-- V009a (forma con `r = √K`): `max (a/(p r)) (b/((1-p) r²)) ≥ (a r + b)/r²`. -/
theorem pilot_opt_r {a b r p : ℝ} (ha : 0 < a) (hb : 0 < b) (hr : 0 < r) (hp0 : 0 < p) (hp1 : p < 1) :
    (a * r + b) / r ^ 2 ≤ max (a / (p * r)) (b / ((1 - p) * r ^ 2)) := by
  have hq : 0 < 1 - p := by linarith
  have hD : 0 < a * r + b := by positivity
  by_cases h : p * (a * r + b) ≤ a * r
  · apply le_max_of_le_left
    rw [div_le_div_iff₀ (by positivity) (by positivity)]
    nlinarith [mul_le_mul_of_nonneg_right h hr.le]
  · apply le_max_of_le_right
    replace h := not_le.mp h
    rw [div_le_div_iff₀ (by positivity) (by positivity)]
    -- (1-p)(a r + b) < b  ⇒  (a r + b)(1-p) r² ≤ b r²
    have h2 : (1 - p) * (a * r + b) ≤ b := by nlinarith
    have hr2 : 0 ≤ r ^ 2 := by positivity
    nlinarith [mul_le_mul_of_nonneg_right h2 hr2]

/-- V009a (uguaglianza, forma con `r`): a `p* = a r/(a r + b)` entrambi i vincoli valgono `(a r + b)/r²`. -/
theorem pilot_opt_r_eq {a b r : ℝ} (ha : 0 < a) (hb : 0 < b) (hr : 0 < r) :
    a / (a * r / (a * r + b) * r) = (a * r + b) / r ^ 2 ∧
    b / ((1 - a * r / (a * r + b)) * r ^ 2) = (a * r + b) / r ^ 2 := by
  have hD : 0 < a * r + b := by positivity
  have hq : 1 - a * r / (a * r + b) = b / (a * r + b) := by
    field_simp; ring
  constructor
  · field_simp
  · rw [hq]; field_simp

/-- V009a: con `K > 0`, per ogni `p ∈ (0,1)`: `S_req(p,K) ≥ (a√K + b)/K`. -/
theorem pilot_opt {a b K p : ℝ} (ha : 0 < a) (hb : 0 < b) (hK : 0 < K) (hp0 : 0 < p) (hp1 : p < 1) :
    (a * Real.sqrt K + b) / K ≤ max (a / (p * Real.sqrt K)) (b / ((1 - p) * K)) := by
  have hr : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK
  have hK2 : Real.sqrt K ^ 2 = K := Real.sq_sqrt hK.le
  have := pilot_opt_r ha hb hr hp0 hp1
  rwa [hK2] at this

/-- V009a: a `p* = a√K/(a√K + b)` si ha l'uguaglianza `S_req = (a√K + b)/K`. -/
theorem pilot_opt_eq {a b K : ℝ} (ha : 0 < a) (hb : 0 < b) (hK : 0 < K) :
    max (a / (a * Real.sqrt K / (a * Real.sqrt K + b) * Real.sqrt K))
        (b / ((1 - a * Real.sqrt K / (a * Real.sqrt K + b)) * K)) = (a * Real.sqrt K + b) / K := by
  have hr : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK
  have hK2 : Real.sqrt K ^ 2 = K := Real.sq_sqrt hK.le
  obtain ⟨h1, h2⟩ := pilot_opt_r_eq ha hb hr
  rw [hK2] at h1 h2
  rw [h1, h2, max_self]

/-- V009b: `p*(K) = a√K/(a√K + b)` è crescente in `K`. -/
theorem pilot_opt_mono {a b K1 K2 : ℝ} (ha : 0 < a) (hb : 0 < b) (_hK1 : 0 ≤ K1) (h12 : K1 ≤ K2) :
    a * Real.sqrt K1 / (a * Real.sqrt K1 + b) ≤ a * Real.sqrt K2 / (a * Real.sqrt K2 + b) := by
  have hs1 : 0 ≤ Real.sqrt K1 := Real.sqrt_nonneg _
  have hs : Real.sqrt K1 ≤ Real.sqrt K2 := Real.sqrt_le_sqrt h12
  have hs2 : 0 ≤ Real.sqrt K2 := le_trans hs1 hs
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  nlinarith [mul_le_mul_of_nonneg_left hs (le_of_lt (mul_pos ha hb))]

/-- V009c: `1/2 ≤ S*(2K)/S*(K) ≤ 1/√2` per ogni `K > 0`, con `S*(K) = (a√K + b)/K`. -/
theorem regime_bounds {a b K : ℝ} (ha : 0 < a) (hb : 0 < b) (hK : 0 < K) :
    1 / 2 ≤ ((a * Real.sqrt (2 * K) + b) / (2 * K)) / ((a * Real.sqrt K + b) / K) ∧
    ((a * Real.sqrt (2 * K) + b) / (2 * K)) / ((a * Real.sqrt K + b) / K) ≤ 1 / Real.sqrt 2 := by
  have hr : 0 < Real.sqrt K := Real.sqrt_pos.mpr hK
  have h2 : Real.sqrt (2 * K) = Real.sqrt 2 * Real.sqrt K := Real.sqrt_mul (by norm_num) K
  have hs2 : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have hs1 : 1 ≤ Real.sqrt 2 := by
    rw [show (1 : ℝ) = Real.sqrt 1 from Real.sqrt_one.symm]
    exact Real.sqrt_le_sqrt (by norm_num)
  have hs0 : 0 < Real.sqrt 2 := by positivity
  set s := Real.sqrt 2
  set r := Real.sqrt K
  have hD : 0 < a * r + b := by positivity
  have e : ((a * (s * r) + b) / (2 * K)) / ((a * r + b) / K) = (s * a * r + b) / (2 * (a * r + b)) := by
    field_simp
  rw [h2, e]
  constructor
  · rw [div_le_div_iff₀ (by norm_num) (by positivity)]
    nlinarith [mul_le_mul_of_nonneg_right hs1 (le_of_lt (mul_pos ha hr))]
  · rw [div_le_div_iff₀ (by positivity) hs0]
    -- (s a r + b) s ≤ 2 (a r + b)  ⇔  2 a r + s b ≤ 2 a r + 2 b
    have hsb : s * b ≤ 2 * b := by
      have : s ≤ 2 := by nlinarith
      nlinarith
    nlinarith

/-- V009d: aggancio separato con soglia `S ≥ a0/p` che non dipende da `K`: per ogni `p ∈ (0,1)` e ogni vincolo
dei dati `D`, `max (a0/p) D ≥ a0`. Le registrazioni in più non portano la soglia sotto `a0`. -/
theorem separate_cap {a0 p D : ℝ} (ha0 : 0 < a0) (hp0 : 0 < p) (hp1 : p ≤ 1) :
    a0 ≤ max (a0 / p) D := by
  apply le_max_of_le_left
  rw [le_div_iff₀ hp0]
  nlinarith

end PGD
