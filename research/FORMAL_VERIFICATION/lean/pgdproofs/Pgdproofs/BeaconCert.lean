import Mathlib
import Pgdproofs.PassCap

/-!
# V018 — beacon certificato: soglia garantita per J = 2^B messaggi nella firma

Catena: rumore (V011), segnale gaussiano dichiarato (V012, blocchi `N(1+λ, v)` con `v ≤ 1 + 2λ`, la varianza vera del
blocco `|√λ + Z|²`), raggiungibilità (V012d), forma chiusa della soglia (V013), costo dei bit (V010d).
`MJ` = numero di celle di rumore (M celle di ricerca per J messaggi); con incognite comuni le `K` registrazioni si
sommano prima del massimo: `n = nb·K` blocchi.

* `lamG`, `lamG_sufficient` (V018a): soglia generale `λ_G(n, L, c) = (4cL + √(16c²L² + 8nL))/n`, radice di
  `nλ² = 8(1 + cλ)L`; ogni `λ ≥ λ_G` soddisfa `L ≤ nλ²/(8(1+cλ))` (per `c = 1/2` è `λ*` di V013).
* `beacon_cert` (V018b): se `λ ≥ λ*(n, log(2MJ/ε))` e `λ ≥ λ_G(n, log(2/ε), 2)` allora
  `P(messaggio sbagliato o mancato) ≤ ε` (evento: qualche cella di rumore supera la soglia o il segnale non la supera).
* `cn0_cert` (V018c): con `λ = (C/N0)·T/nb`, basta `C/N0 ≥ λ_cert·nb/T`.
* `beacon_bits_marginal` (V018d): `λ*(n, L₀ + B·log 2) ≤ λ*(n, L₀)·(1 + B·log 2/L₀)`: ogni bit moltiplica la soglia
  al più per `1 + log 2/L₀` (al più `10·log10(1 + log 2/L₀)` dB per bit, `L₀ = log(2M/ε)`).
-/

open Real MeasureTheory ProbabilityTheory BigOperators Set

namespace PGD

/-- Soglia generale: radice positiva di `n λ² − 8cLλ − 8L = 0`. -/
noncomputable def lamG (n L c : ℝ) : ℝ := (4 * c * L + Real.sqrt (16 * c ^ 2 * L ^ 2 + 8 * n * L)) / n

/-- V018a: `λ ≥ λ_G(n, L, c)` implica `L ≤ nλ²/(8(1+cλ))`. -/
theorem lamG_sufficient {n L c lam : ℝ} (hn : 0 < n) (hL : 0 ≤ L) (hc : 0 ≤ c) (h : lamG n L c ≤ lam) :
    L ≤ n * lam ^ 2 / (8 * (1 + c * lam)) := by
  set r := Real.sqrt (16 * c ^ 2 * L ^ 2 + 8 * n * L) with hr_def
  have hr : r ^ 2 = 16 * c ^ 2 * L ^ 2 + 8 * n * L := Real.sq_sqrt (by positivity)
  have hr0 : 0 ≤ r := Real.sqrt_nonneg _
  set s := lamG n L c with hs
  have hs_def : n * s = 4 * c * L + r := by rw [hs]; unfold lamG; rw [← hr_def]; field_simp
  have hs0 : 0 ≤ s := by rw [hs]; unfold lamG; positivity
  have hl0 : 0 ≤ lam := hs0.trans h
  -- n s² − 8cL s − 8L = 0
  have hroot : n * s ^ 2 - 8 * c * L * s - 8 * L = 0 := by
    have : n * (n * s ^ 2 - 8 * c * L * s - 8 * L) = (n * s) ^ 2 - 8 * c * L * (n * s) - 8 * n * L := by ring
    have h2 : (n * s) ^ 2 - 8 * c * L * (n * s) - 8 * n * L = 0 := by rw [hs_def]; nlinarith [hr]
    rw [h2] at this
    rcases mul_eq_zero.mp this with h0 | h0
    · exact absurd h0 hn.ne'
    · exact h0
  have key : 0 ≤ n * lam ^ 2 - 8 * c * L * lam - 8 * L := by
    have e : n * lam ^ 2 - 8 * c * L * lam - 8 * L = (lam - s) * (n * (lam + s) - 8 * c * L) := by nlinarith [hroot]
    rw [e]
    apply mul_nonneg (by linarith)
    have : 4 * c * L ≤ n * s := by rw [hs_def]; linarith
    nlinarith [mul_le_mul_of_nonneg_left h hn.le]
  rw [le_div_iff₀ (by positivity)]
  linarith

/-- V018b: beacon certificato. -/
theorem beacon_cert {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
    {n MJ : ℕ} (hn : 0 < n) (hMJ : 0 < MJ) (N : Fin MJ → Fin n → Ω → ℝ) (hNm : ∀ c i, Measurable (N c i))
    (hNi : ∀ c, iIndepFun (N c) μ) (hNl : ∀ c i, μ.map (N c i) = expMeasure 1)
    (Y : Fin n → Ω → ℝ) (hYm : ∀ i, Measurable (Y i)) (hYi : iIndepFun Y μ) {lam : ℝ} {v : NNReal}
    (hv : 0 < (v : ℝ)) (hvle : (v : ℝ) ≤ 1 + 2 * lam) (hYl : ∀ i, μ.map (Y i) = gaussianReal (1 + lam) v)
    (hlam : 0 < lam) {ε : ℝ} (hε : 0 < ε) (hε1 : ε ≤ 1)
    (h1 : lamStar n (Real.log (2 * MJ / ε)) ≤ lam) (h2 : lamG n (Real.log (2 / ε)) 2 ≤ lam) :
    μ.real ((⋃ c, {ω | n * (1 + lam / 2) ≤ (∑ i, N c i) ω}) ∪ {ω | (∑ i, Y i) ω ≤ n * (1 + lam / 2)}) ≤ ε := by
  have hn' : (0:ℝ) < n := by exact_mod_cast hn
  have hMJr : (1:ℝ) ≤ MJ := by exact_mod_cast hMJ
  have hl2 : 0 ≤ Real.log (2 / ε) := Real.log_nonneg (by rw [le_div_iff₀ hε]; linarith)
  have hL : 0 ≤ Real.log (2 * MJ / ε) := Real.log_nonneg (by rw [le_div_iff₀ hε]; nlinarith)
  apply acquisition_sufficient hMJ N hNm hNi hNl Y hYm hYi hv hYl hlam hε
  · exact lamStar_sufficient hn' hL h1
  · have := lamG_sufficient hn' hl2 (by norm_num) h2
    refine this.trans ?_
    apply div_le_div_of_nonneg_left (by positivity) (by positivity)
    linarith

/-- V018c: soglia in C/N0: `λ = (C/N0)·T/nb ≥ λ_cert` se `C/N0 ≥ λ_cert·nb/T`. -/
theorem cn0_cert {cn0 T nb lc : ℝ} (hT : 0 < T) (hnb : 0 < nb) (h : lc * nb / T ≤ cn0) : lc ≤ cn0 * T / nb := by
  rw [div_le_iff₀ hT] at h
  rw [le_div_iff₀ hnb]; linarith

/-- V018d: costo marginale dei bit: `λ*(n, L₀ + B log 2) ≤ λ*(n, L₀)·(1 + B log 2/L₀)`. -/
theorem beacon_bits_marginal {n L0 B : ℝ} (hn : 0 < n) (hL0 : 0 < L0) (hB : 0 ≤ B) :
    lamStar n (L0 + B * Real.log 2) ≤ lamStar n L0 * (1 + B * Real.log 2 / L0) := by
  have hl2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  rcases hB.eq_or_lt with h0 | hBpos
  · rw [← h0]; simp
  set L := L0 + B * Real.log 2
  have hLL : L0 < L := by simp only [L]; nlinarith
  obtain ⟨hlow, _, _⟩ := known_timing_gain hn hL0 hLL
  have hpos : 0 < lamStar n L := by unfold lamStar; positivity
  rw [le_div_iff₀ hpos] at hlow
  have e : 1 + B * Real.log 2 / L0 = L / L0 := by simp only [L]; field_simp
  rw [e]
  have hLpos : 0 < L := hL0.trans hLL
  have hm := mul_le_mul_of_nonneg_right hlow (div_nonneg hLpos.le hL0.le)
  have e2 : L0 / L * lamStar n L * (L / L0) = lamStar n L := by field_simp
  rw [e2] at hm; exact hm

end PGD
