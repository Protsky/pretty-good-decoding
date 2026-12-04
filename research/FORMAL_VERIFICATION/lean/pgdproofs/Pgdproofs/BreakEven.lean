import Mathlib
import Pgdproofs.BeaconCert

/-!
# V019 — T4: il pareggio energetico dei messaggi brevi ("farsi trovare costa B_be bit")

**Priorità:** la forma asintotica è nota (Chandar, Tchamkerten, Tse, *Asynchronous Capacity per Unit Cost*,
IEEE Trans. IT 2013, https://ar5iv.arxiv.org/html/1007.4872: costo per bit × (1+β), β = log A/B). Qui la versione a
blocco finito certificata, con probabilità d'errore ε e M celle non coerenti.

Energia totale certificata del messaggio: `E = n·λ*(n, L) = 2L + √(4L² + 8nL) = 4L·(1 + √(1 + 2n/L))/2`
(V013/V018), con `L(B) = L₀ + B·log 2`, `L₀ = log(2M/ε)`. Scrivendo `B_be = L₀/log 2 = log₂(2M/ε)`:
`L(B) = (B + B_be)·log 2`.

* `energy_eq`, `energy_bounds` (V019a): `4L ≤ E ≤ 4L + 2n = 4L·(1 + ρ)` con `ρ = n/(2L)`.
* `breakeven_lower`, `breakeven_upper`, `breakeven_short` (V019b): energia per bit `E/B`:
  `≥ 4 log 2·(B + B_be)/B` sempre; `≤ 8 log 2·(1 + ρ)` se `B ≥ B_be`; `≥ 4 log 2·(k+1)` se `k·B ≤ B_be`.
  Sotto `B_be` bit l'energia per bit è dominata dal costo di farsi trovare.
* `beacon_upgrade` (V019c): `E(B₂)/E(B₁) ≤ (B₂ + B_be)/(B₁ + B_be)·(1 + n/(2L(B₂)))`.
-/

open Real

namespace PGD

/-- Energia certificata del messaggio: `n·λ*(n, L)`. -/
noncomputable def certEnergy (n L : ℝ) : ℝ := n * lamStar n L

/-- V019a: `E = 2L + √(4L² + 8nL)`. -/
theorem energy_eq {n L : ℝ} (hn : 0 < n) : certEnergy n L = 2 * L + Real.sqrt (4 * L ^ 2 + 8 * n * L) := by
  unfold certEnergy lamStar; field_simp

/-- V019a: `4L ≤ E ≤ 4L + 2n` per `n > 0`, `L ≥ 0`. -/
theorem energy_bounds {n L : ℝ} (hn : 0 < n) (hL : 0 ≤ L) :
    4 * L ≤ certEnergy n L ∧ certEnergy n L ≤ 4 * L + 2 * n := by
  rw [energy_eq hn]
  constructor
  · have : 2 * L ≤ Real.sqrt (4 * L ^ 2 + 8 * n * L) := by
      rw [show 2 * L = Real.sqrt ((2 * L) ^ 2) by rw [Real.sqrt_sq (by linarith)]]
      exact Real.sqrt_le_sqrt (by nlinarith)
    linarith
  · have : Real.sqrt (4 * L ^ 2 + 8 * n * L) ≤ 2 * L + 2 * n := by
      rw [show 2 * L + 2 * n = Real.sqrt ((2 * L + 2 * n) ^ 2) by rw [Real.sqrt_sq (by linarith)]]
      exact Real.sqrt_le_sqrt (by nlinarith)
    linarith

/-- V019a, forma relativa: `E ≤ 4L·(1 + n/(2L))` per `L > 0`. -/
theorem energy_upper_rel {n L : ℝ} (hn : 0 < n) (hL : 0 < L) : certEnergy n L ≤ 4 * L * (1 + n / (2 * L)) := by
  have := (energy_bounds hn hL.le).2
  have e : 4 * L * (1 + n / (2 * L)) = 4 * L + 2 * n := by field_simp; ring
  rw [e]; exact this

/-- V019b: energia per bit, limite inferiore: `E/B ≥ 4 log 2·(B + B_be)/B`. -/
theorem breakeven_lower {n B Bbe : ℝ} (hn : 0 < n) (hB : 0 < B) (hBbe : 0 ≤ Bbe) :
    4 * Real.log 2 * (B + Bbe) / B ≤ certEnergy n ((B + Bbe) * Real.log 2) / B := by
  have hl2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have := (energy_bounds hn (by positivity : 0 ≤ (B + Bbe) * Real.log 2)).1
  rw [div_le_div_iff_of_pos_right hB]; linarith

/-- V019b: per `B ≥ B_be` l'energia per bit è `≤ 8 log 2·(1 + ρ)`, `ρ = n/(2L)`. -/
theorem breakeven_upper {n B Bbe : ℝ} (hn : 0 < n) (hB : 0 < B) (hBbe : 0 ≤ Bbe) (hge : Bbe ≤ B) :
    certEnergy n ((B + Bbe) * Real.log 2) / B
      ≤ 8 * Real.log 2 * (1 + n / (2 * ((B + Bbe) * Real.log 2))) := by
  have hl2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hL : 0 < (B + Bbe) * Real.log 2 := by positivity
  have h := energy_upper_rel hn hL
  have hρ : 0 ≤ 1 + n / (2 * ((B + Bbe) * Real.log 2)) := by positivity
  rw [div_le_iff₀ hB]
  calc certEnergy n ((B + Bbe) * Real.log 2)
      ≤ 4 * ((B + Bbe) * Real.log 2) * (1 + n / (2 * ((B + Bbe) * Real.log 2))) := h
    _ ≤ 4 * ((2 * B) * Real.log 2) * (1 + n / (2 * ((B + Bbe) * Real.log 2))) := by
        apply mul_le_mul_of_nonneg_right _ hρ
        have : (B + Bbe) * Real.log 2 ≤ (2 * B) * Real.log 2 := mul_le_mul_of_nonneg_right (by linarith) hl2.le
        linarith
    _ = 8 * Real.log 2 * (1 + n / (2 * ((B + Bbe) * Real.log 2))) * B := by ring

/-- V019b: per `k·B ≤ B_be` (messaggio corto) l'energia per bit è `≥ 4 log 2·(k+1)`. -/
theorem breakeven_short {n B Bbe k : ℝ} (hn : 0 < n) (hB : 0 < B) (hBbe : 0 ≤ Bbe) (hk : k * B ≤ Bbe) :
    4 * Real.log 2 * (k + 1) ≤ certEnergy n ((B + Bbe) * Real.log 2) / B := by
  have hl2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  refine le_trans ?_ (breakeven_lower hn hB hBbe)
  rw [le_div_iff₀ hB]
  nlinarith

/-- V019c: aumentare il messaggio da `B₁` a `B₂` bit costa al più `(B₂ + B_be)/(B₁ + B_be)·(1 + n/(2L(B₂)))`. -/
theorem beacon_upgrade {n B1 B2 Bbe : ℝ} (hn : 0 < n) (hB1 : 0 < B1) (hB2 : 0 < B2) (hBbe : 0 ≤ Bbe) :
    certEnergy n ((B2 + Bbe) * Real.log 2) / certEnergy n ((B1 + Bbe) * Real.log 2)
      ≤ (B2 + Bbe) / (B1 + Bbe) * (1 + n / (2 * ((B2 + Bbe) * Real.log 2))) := by
  have hl2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hL1 : 0 < (B1 + Bbe) * Real.log 2 := by positivity
  have hL2 : 0 < (B2 + Bbe) * Real.log 2 := by positivity
  have h1 := (energy_bounds hn hL1.le).1
  have h2 := energy_upper_rel hn hL2
  have hE1 : 0 < certEnergy n ((B1 + Bbe) * Real.log 2) := by linarith
  rw [div_le_iff₀ hE1]
  have hρ : 0 ≤ 1 + n / (2 * ((B2 + Bbe) * Real.log 2)) := by positivity
  calc certEnergy n ((B2 + Bbe) * Real.log 2)
      ≤ 4 * ((B2 + Bbe) * Real.log 2) * (1 + n / (2 * ((B2 + Bbe) * Real.log 2))) := h2
    _ = (B2 + Bbe) / (B1 + Bbe) * (1 + n / (2 * ((B2 + Bbe) * Real.log 2))) * (4 * ((B1 + Bbe) * Real.log 2)) := by
        field_simp
    _ ≤ (B2 + Bbe) / (B1 + Bbe) * (1 + n / (2 * ((B2 + Bbe) * Real.log 2)))
          * certEnergy n ((B1 + Bbe) * Real.log 2) :=
        mul_le_mul_of_nonneg_left h1 (by positivity)

end PGD
