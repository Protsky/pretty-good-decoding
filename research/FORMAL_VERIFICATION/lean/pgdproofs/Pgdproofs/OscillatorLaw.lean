import Mathlib
import Pgdproofs.Independence

/-!
# V023 — O1: legge dell'oscillatore per l'accumulo di più passaggi

Fra due passaggi la frequenza dell'oscillatore di bordo deriva di `d`, con `|d| ≤ f_c·σ_y` (deviazione di Allan
sull'intervallo fra i passaggi, dopo il Doppler previsto; ipotesi dichiarata). `T` = durata di un blocco coerente.

* `oscillator_common` (V023a): se la fase residua di un blocco ha varianza `≤ π²d²T²/3` (V007d) e `|d| ≤ f_c σ_y`,
  sommando sulla cella comune ogni blocco conserva potenza coerente `≥ 1 − π²(f_c σ_y T)²/3` (V007a).
* `common_loss_le` (V023b): se `(f_c σ_y T)² ≤ 3(1−r)/π²` la potenza coerente è `≥ r` (per `r = 10^{−0,1}`: perdita
  `≤ 1 dB`, cioè `f_c σ_y T ≤ √(3(1−r))/π ≈ 0,25`): frequenza comune, vale la legge `√K` (V008d).
* `cover_cells_needed` (V023c): coprire le derive `[−W, W]` con `Mp` celle di larghezza `Δ` richiede `Mp·Δ ≥ 2W`;
  con `W = f_c σ_y`, `Δ = 1/T`: `Mp ≥ 2 f_c σ_y T` celle private per passaggio.
* `oscillator_private` (V023d): se la deriva va cercata per passaggio, con `Mp` celle private, vale il limite del regime
  privato (V020b, ipotesi dichiarate) con intercetta crescente in `Mp ≥ 2 f_c σ_y T`.
-/

open Real MeasureTheory Set

namespace PGD

/-- V023a: potenza coerente di un blocco sommato sulla cella comune, deriva `|d| ≤ f_c σ_y`. -/
theorem oscillator_common {n : ℕ} (hn : 0 < n) (φ : Fin n → ℝ) (c d fc sy T : ℝ) (hd : |d| ≤ fc * sy)
    (hV : (∑ k, (φ k - c) ^ 2) / n ≤ π ^ 2 * d ^ 2 * T ^ 2 / 3) :
    1 - π ^ 2 * (fc * sy * T) ^ 2 / 3 ≤ (‖∑ k, Complex.exp ((φ k : ℂ) * Complex.I)‖ / n) ^ 2 := by
  have h := coherence_sq_ge hn φ c
  have hd2 : d ^ 2 ≤ (fc * sy) ^ 2 := by
    have h0 : 0 ≤ |d| := abs_nonneg d
    have : |d| ^ 2 ≤ (fc * sy) ^ 2 := pow_le_pow_left₀ h0 hd 2
    rwa [sq_abs] at this
  have hp : 0 ≤ π ^ 2 * T ^ 2 := by positivity
  have : π ^ 2 * d ^ 2 * T ^ 2 / 3 ≤ π ^ 2 * (fc * sy * T) ^ 2 / 3 := by
    have := mul_le_mul_of_nonneg_left hd2 hp
    nlinarith
  linarith

/-- V023b: se `(f_c σ_y T)² ≤ 3(1−r)/π²` allora `1 − π²(f_c σ_y T)²/3 ≥ r`. -/
theorem common_loss_le {x r : ℝ} (hx : x ^ 2 ≤ 3 * (1 - r) / π ^ 2) : r ≤ 1 - π ^ 2 * x ^ 2 / 3 := by
  have hpi : 0 < π ^ 2 := by positivity
  rw [le_div_iff₀ hpi] at hx
  nlinarith

/-- V023c: coprire `[−W, W]` con `Mp` intervalli di larghezza `Δ` richiede `Mp·Δ ≥ 2W`. -/
theorem cover_cells_needed {Mp : ℕ} (g : Fin Mp → ℝ) {W Δ : ℝ} (_hW : 0 ≤ W) (hΔ : 0 ≤ Δ)
    (hcov : Icc (-W) W ⊆ ⋃ i, Icc (g i - Δ / 2) (g i + Δ / 2)) : 2 * W ≤ Mp * Δ := by
  have h1 : volume (Icc (-W) W) ≤ ∑ i, volume (Icc (g i - Δ / 2) (g i + Δ / 2)) :=
    (measure_mono hcov).trans (measure_iUnion_fintype_le _ _)
  simp only [Real.volume_Icc] at h1
  have e1 : W - -W = 2 * W := by ring
  have e2 : ∀ i, g i + Δ / 2 - (g i - Δ / 2) = Δ := fun i => by ring
  simp only [e1, e2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul] at h1
  rw [← ENNReal.ofReal_natCast, ← ENNReal.ofReal_mul (Nat.cast_nonneg _)] at h1
  exact (ENNReal.ofReal_le_ofReal_iff (by positivity)).mp h1

/-- V023c (forma dell'oscillatore): con `W = f_c σ_y` e celle di larghezza `1/T`: `Mp ≥ 2 f_c σ_y T`. -/
theorem oscillator_cells {Mp : ℕ} (g : Fin Mp → ℝ) {fc sy T : ℝ} (hW : 0 ≤ fc * sy) (hT : 0 < T)
    (hcov : Icc (-(fc * sy)) (fc * sy) ⊆ ⋃ i, Icc (g i - 1 / T / 2) (g i + 1 / T / 2)) :
    2 * fc * sy * T ≤ Mp := by
  have h := cover_cells_needed g hW (by positivity) hcov
  have : 2 * (fc * sy) * T ≤ Mp * (1 / T) * T := mul_le_mul_of_nonneg_right h hT.le
  rw [show (Mp : ℝ) * (1 / T) * T = Mp by field_simp] at this
  linarith

/-- V023d: regime privato: con `Mp ≥ 2 f_c σ_y T` celle per passaggio vale il limite di V020b (ipotesi dichiarate). -/
theorem oscillator_private {Δv c C θ n lam K η fc sy T : ℝ} {Mp : ℕ} (hc : 0 < c) (hC : 0 < C) (hθ : 0 < θ)
    (hn : 0 < n) (hK : 0 < K) (hcells : 2 * fc * sy * T ≤ Mp)
    (hup : Δv ≤ Real.log (Mp / Real.log (1 / η)) * η
      + C * exp (-θ * (Real.log (Mp / Real.log (1 / η)) - n * (1 + lam))))
    (hneed : c / Real.sqrt K ≤ Δv) (hsmall : Real.log (Mp / Real.log (1 / η)) * η ≤ c / (2 * Real.sqrt K)) :
    2 * fc * sy * T ≤ Mp ∧
      (Real.log (Mp / Real.log (1 / η)) - n) / n + Real.log (c / (2 * C)) / (θ * n) - Real.log K / (2 * θ * n) ≤ lam :=
  ⟨hcells, private_floor hc hC hθ hn hK hup hneed hsmall⟩

end PGD
