import Mathlib
import Pgdproofs.SignalTail

/-!
# V013 — il valore della conoscenza: quanto vale ridurre l'incertezza (tempi noti dalle effemeridi)

Dal corollario V012d (condizione sufficiente `n λ²/(8(1+λ/2)) ≥ L`, `L = log(2MJ/ε)`):
`n λ² − 4Lλ − 8L = 0` ha radice positiva
`λ*(n, L) = (2L + √(4L² + 8nL)) / n = (2L/n)·(1 + √(1 + 2n/L))`.

* `lamStar_root`, `lamStar_sufficient` (V013a): `λ*` risolve l'equazione e ogni `λ ≥ λ*` soddisfa la condizione.
* `lamStar_strictMono`, `uncertainty_monotone` (V013b): `λ*` cresce strettamente con `L`, quindi con il numero `M` di celle.
* `known_timing_gain` (V013c): se l'incertezza scende (`0 < L' < L`, per esempio `L' = L − log(Md/md)` quando le
  celle di ritardo passano da `Md` a `md`), allora `L'/L ≤ λ*(L')/λ*(L) ≤ √(L'/L) < 1`: il guadagno è almeno
  `5·log10(L/L')` dB (regime di molti blocchi) e al più `10·log10(L/L')` dB.
* `log_shrink` (V013d): `log(2(M·md/Md)J/ε) = log(2MJ/ε) − log(Md/md)`.
-/

open Real

namespace PGD

/-- La `λ` minima sufficiente di V012d, in forma chiusa. -/
noncomputable def lamStar (n L : ℝ) : ℝ := (2 * L + Real.sqrt (4 * L ^ 2 + 8 * n * L)) / n

lemma lamStar_nonneg {n L : ℝ} (hn : 0 < n) (hL : 0 ≤ L) : 0 ≤ lamStar n L := by
  unfold lamStar; positivity

/-- V013a: `n λ*² = 8(1 + λ*/2) L`. -/
theorem lamStar_root {n L : ℝ} (hn : 0 < n) (hL : 0 ≤ L) :
    n * lamStar n L ^ 2 = 8 * (1 + lamStar n L / 2) * L := by
  unfold lamStar
  set r := Real.sqrt (4 * L ^ 2 + 8 * n * L) with hr_def
  have hr : r ^ 2 = 4 * L ^ 2 + 8 * n * L := Real.sq_sqrt (by positivity)
  field_simp
  nlinarith [hr]

/-- V013a: ogni `λ ≥ λ*` soddisfa la condizione sufficiente di V012d. -/
theorem lamStar_sufficient {n L lam : ℝ} (hn : 0 < n) (hL : 0 ≤ L) (h : lamStar n L ≤ lam) :
    L ≤ n * lam ^ 2 / (8 * (1 + lam / 2)) := by
  have hs0 := lamStar_nonneg hn hL
  have hl0 : 0 ≤ lam := hs0.trans h
  have hroot := lamStar_root hn hL
  set s := lamStar n L with hs
  have hns : 2 * L ≤ n * s := by
    rw [hs]; unfold lamStar
    rw [mul_div_cancel₀ _ hn.ne']
    have := Real.sqrt_nonneg (4 * L ^ 2 + 8 * n * L); linarith
  -- f(λ) - f(s) = (λ - s)(n(λ + s) - 4L) ≥ 0, f(s) = 0
  have key : 0 ≤ n * lam ^ 2 - 4 * L * lam - 8 * L := by
    have e : n * lam ^ 2 - 4 * L * lam - 8 * L = (lam - s) * (n * (lam + s) - 4 * L) := by
      nlinarith [hroot]
    rw [e]
    apply mul_nonneg (by linarith)
    nlinarith [mul_le_mul_of_nonneg_left h hn.le]
  rw [le_div_iff₀ (by positivity)]
  linarith

/-- V013b: `λ*` cresce strettamente con `L ≥ 0`. -/
theorem lamStar_strictMono {n : ℝ} (hn : 0 < n) {a b : ℝ} (ha : 0 ≤ a) (hab : a < b) :
    lamStar n a < lamStar n b := by
  unfold lamStar
  apply div_lt_div_of_pos_right _ hn
  have : Real.sqrt (4 * a ^ 2 + 8 * n * a) ≤ Real.sqrt (4 * b ^ 2 + 8 * n * b) := by
    apply Real.sqrt_le_sqrt
    have : a ^ 2 ≤ b ^ 2 := by nlinarith
    nlinarith
  linarith

/-- V013b: più celle di ricerca richiedono strettamente più energia sufficiente. -/
theorem uncertainty_monotone {n J ε M1 M2 : ℝ} (hn : 0 < n) (hJ : 0 < J) (hε : 0 < ε)
    (hM1 : 0 < M1) (h12 : M1 < M2) (h1 : 1 ≤ 2 * M1 * J / ε) :
    lamStar n (Real.log (2 * M1 * J / ε)) < lamStar n (Real.log (2 * M2 * J / ε)) := by
  apply lamStar_strictMono hn (Real.log_nonneg h1)
  apply Real.log_lt_log (by positivity)
  apply div_lt_div_of_pos_right _ hε
  have : 2 * J * M1 < 2 * J * M2 := mul_lt_mul_of_pos_left h12 (by positivity)
  linarith

/-- Forma utile: `2L + √(4L²+8nL) = √L·(2√L + √(4L+8n))`. -/
lemma num_sqrt_form {n L : ℝ} (_hn : 0 < n) (hL : 0 ≤ L) :
    2 * L + Real.sqrt (4 * L ^ 2 + 8 * n * L) = Real.sqrt L * (2 * Real.sqrt L + Real.sqrt (4 * L + 8 * n)) := by
  have h1 : Real.sqrt (4 * L ^ 2 + 8 * n * L) = Real.sqrt L * Real.sqrt (4 * L + 8 * n) := by
    rw [← Real.sqrt_mul hL]; congr 1; ring
  have h2 : Real.sqrt L * Real.sqrt L = L := Real.mul_self_sqrt hL
  rw [h1]; nlinarith [h2]

/-- Forma utile: `2L + √(4L²+8nL) = L·(2 + √(4 + 8n/L))` per `L > 0`. -/
lemma num_lin_form {n L : ℝ} (hn : 0 < n) (hL : 0 < L) :
    2 * L + Real.sqrt (4 * L ^ 2 + 8 * n * L) = L * (2 + Real.sqrt (4 + 8 * n / L)) := by
  have h1 : Real.sqrt (4 * L ^ 2 + 8 * n * L) = L * Real.sqrt (4 + 8 * n / L) := by
    have : 4 * L ^ 2 + 8 * n * L = L ^ 2 * (4 + 8 * n / L) := by field_simp
    rw [this, Real.sqrt_mul (by positivity), Real.sqrt_sq hL.le]
  rw [h1]; ring

/-- V013c: valore dei tempi noti. Con `0 < L' < L`: `L'/L ≤ λ*(L')/λ*(L) ≤ √(L'/L) < 1`. -/
theorem known_timing_gain {n L L' : ℝ} (hn : 0 < n) (hL' : 0 < L') (hLL : L' < L) :
    L' / L ≤ lamStar n L' / lamStar n L ∧ lamStar n L' / lamStar n L ≤ Real.sqrt (L' / L) ∧
      lamStar n L' / lamStar n L < 1 := by
  have hL : 0 < L := hL'.trans hLL
  have hpos : 0 < lamStar n L := by unfold lamStar; positivity
  have hratio : lamStar n L' / lamStar n L =
      (2 * L' + Real.sqrt (4 * L' ^ 2 + 8 * n * L')) / (2 * L + Real.sqrt (4 * L ^ 2 + 8 * n * L)) := by
    unfold lamStar; field_simp
  have hden : 0 < 2 * L + Real.sqrt (4 * L ^ 2 + 8 * n * L) := by positivity
  refine ⟨?_, ?_, ?_⟩
  · -- limite inferiore: h(L)/L è decrescente
    rw [hratio, num_lin_form hn hL', num_lin_form hn hL, div_le_div_iff₀ hL (by positivity)]
    have : Real.sqrt (4 + 8 * n / L) ≤ Real.sqrt (4 + 8 * n / L') := by
      apply Real.sqrt_le_sqrt
      have : 8 * n / L ≤ 8 * n / L' := div_le_div_of_nonneg_left (by positivity) hL' hLL.le
      linarith
    have hLL' : 0 ≤ L * L' := by positivity
    nlinarith [mul_le_mul_of_nonneg_left this hLL']
  · -- limite superiore: h(L)/√L è crescente
    rw [hratio, num_sqrt_form hn hL'.le, num_sqrt_form hn hL.le, Real.sqrt_div hL'.le,
      div_le_div_iff₀ (by positivity) (Real.sqrt_pos.mpr hL)]
    have s1 : Real.sqrt L' ≤ Real.sqrt L := Real.sqrt_le_sqrt hLL.le
    have s2 : Real.sqrt (4 * L' + 8 * n) ≤ Real.sqrt (4 * L + 8 * n) := Real.sqrt_le_sqrt (by linarith)
    have hp : 0 ≤ Real.sqrt L' * Real.sqrt L := by positivity
    nlinarith [mul_le_mul_of_nonneg_left (add_le_add (mul_le_mul_of_nonneg_left s1 (by norm_num : (0:ℝ) ≤ 2)) s2) hp]
  · rw [div_lt_one hpos]; exact lamStar_strictMono hn hL'.le hLL

/-- V013d: ridurre le celle di ritardo da `Md` a `md` toglie `log(Md/md)` a `L`. -/
theorem log_shrink {M J ε Md md : ℝ} (hM : 0 < M) (hJ : 0 < J) (hε : 0 < ε) (hMd : 0 < Md) (hmd : 0 < md) :
    Real.log (2 * (M * md / Md) * J / ε) = Real.log (2 * M * J / ε) - Real.log (Md / md) := by
  rw [← Real.log_div (by positivity) (by positivity)]
  congr 1; field_simp

end PGD
