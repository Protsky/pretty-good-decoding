import Mathlib
import Pgdproofs.BreakEven

/-!
# V020 — C1g: le registrazioni pagano solo l'incertezza privata

Modello: incertezza **comune** `Mc` celle (cercata sulla somma delle `K` registrazioni) e **privata** `Mp` celle per
registrazione (massimo per registrazione prima di sommare). Generalizza C1: tutto privato (separato, V014/V015) e tutto
comune (congiunto, V008/V012).

Parte privata (limite inferiore, intercetta fissata da `log Mp`):
* `one_sub_pow_le_exp` (V020a): `(1 − x)^m ≤ e^{−m x}` per `0 ≤ x ≤ 1`.
* `private_threshold` (V020a): con `t_p = log(Mp/log(1/η))`, `(1 − e^{−t_p})^{Mp} ≤ η`: il massimo di `Mp` celle di rumore
  sta sopra `t_p` con probabilità `≥ 1 − η` (ipotesi dichiarata: `P(N < t) ≤ (1 − e^{−t})^{Mp}`, che segue
  dall'indipendenza delle celle e da `P(cella ≥ t) ≥ e^{−t}`).
* `private_floor` (V020b): catena V014e con `t = t_p`: `λ ≥ (t_p − n)/n + log(c/(2C))/(θn) − log K/(2θn)`. L'intercetta
  cresce con `log Mp`, non dipende da `Mc`; la discesa in `K` resta solo logaritmica. (Non è un pavimento indipendente
  da `K` in senso stretto: per `K → ∞` il limite inferiore scende come `−log K`.)

Parte comune (limite superiore, `Mc` entra solo come `log Mc / K`):
* `exp_sup_le_sum`, `mgf_max_le` (V020c): `E[e^{θ max_c X_c}] ≤ Σ_c E[e^{θ X_c}]` (per `θ ≥ 0`).
* `common_sufficient` (V020d): se `θτ ≥ log(2Mc/ε) + K·log G` allora `Mc·e^{−θτ}·G^K ≤ ε/2`; per registrazione:
  `θτ/K ≥ log Mc/K + log G + log(2/ε)/K` — la parte comune pesa `log Mc / K`, quella privata (`G = Mp·(1−θ)^{−n}`)
  pesa `log Mp` per registrazione.
* `c1g_upper` (V020e): errore ≤ ε se le celle comuni sbagliate hanno code di Chernoff `≤ e^{−θτ} G^K` e il segnale
  ha coda inferiore `≤ ε/2` (ipotesi dichiarate, ottenute da V020c + indipendenza fra registrazioni e da V012a).
-/

open Real MeasureTheory ProbabilityTheory BigOperators Set

namespace PGD

/-- V020a: `(1 − x)^m ≤ e^{−m x}` per `0 ≤ x ≤ 1`. -/
theorem one_sub_pow_le_exp {x : ℝ} (m : ℕ) (_hx0 : 0 ≤ x) (hx1 : x ≤ 1) : (1 - x) ^ m ≤ exp (-(m * x)) := by
  have h := Real.one_sub_le_exp_neg x
  calc (1 - x) ^ m ≤ exp (-x) ^ m := pow_le_pow_left₀ (by linarith) h m
    _ = exp (-(m * x)) := by rw [← Real.exp_nat_mul]; ring_nf

/-- V020a: soglia dei valori estremi della parte privata, `t_p = log(Mp/log(1/η))`. -/
theorem private_threshold {Mp : ℕ} {η : ℝ} (hη0 : 0 < η) (hη1 : η < 1) (hMp : Real.log (1 / η) ≤ Mp) :
    (1 - exp (-Real.log (Mp / Real.log (1 / η)))) ^ Mp ≤ η := by
  have hl : 0 < Real.log (1 / η) := Real.log_pos (by rw [lt_div_iff₀ hη0]; linarith)
  have hMp0 : (0 : ℝ) < Mp := lt_of_lt_of_le hl hMp
  have he : exp (-Real.log (Mp / Real.log (1 / η))) = Real.log (1 / η) / Mp := by
    rw [Real.exp_neg, Real.exp_log (div_pos hMp0 hl), inv_div]
  rw [he]
  have hx1 : Real.log (1 / η) / Mp ≤ 1 := (div_le_one hMp0).mpr hMp
  calc (1 - Real.log (1 / η) / Mp) ^ Mp ≤ exp (-(Mp * (Real.log (1 / η) / Mp))) :=
        one_sub_pow_le_exp Mp (by positivity) hx1
    _ = η := by
        rw [mul_div_cancel₀ _ hMp0.ne', Real.exp_neg, Real.exp_log (by positivity), one_div, inv_inv]

/-- V020b: limite inferiore per la parte privata (catena V014e con la soglia dei valori estremi `t_p`). -/
theorem private_floor {Δ c C θ n lam K η : ℝ} {Mp : ℕ} (hc : 0 < c) (hC : 0 < C) (hθ : 0 < θ) (hn : 0 < n)
    (hK : 0 < K)
    (hup : Δ ≤ Real.log (Mp / Real.log (1 / η)) * η
      + C * exp (-θ * (Real.log (Mp / Real.log (1 / η)) - n * (1 + lam))))
    (hneed : c / Real.sqrt K ≤ Δ) (hsmall : Real.log (Mp / Real.log (1 / η)) * η ≤ c / (2 * Real.sqrt K)) :
    (Real.log (Mp / Real.log (1 / η)) - n) / n + Real.log (c / (2 * C)) / (θ * n) - Real.log K / (2 * θ * n) ≤ lam :=
  separate_threshold_logK hc hC hθ hn hK hup hneed hsmall

/-- V020b: l'intercetta del limite inferiore cresce con `Mp` (a parità del resto). -/
theorem private_floor_mono {n η : ℝ} {Mp1 Mp2 : ℕ} (hn : 0 < n) (hη0 : 0 < η) (hη1 : η < 1)
    (h1 : Real.log (1 / η) ≤ Mp1) (h12 : Mp1 ≤ Mp2) :
    (Real.log (Mp1 / Real.log (1 / η)) - n) / n ≤ (Real.log (Mp2 / Real.log (1 / η)) - n) / n := by
  have hl : 0 < Real.log (1 / η) := Real.log_pos (by rw [lt_div_iff₀ hη0]; linarith)
  have hM1 : (0 : ℝ) < Mp1 := lt_of_lt_of_le hl h1
  apply div_le_div_of_nonneg_right _ hn.le
  have : Real.log (Mp1 / Real.log (1 / η)) ≤ Real.log (Mp2 / Real.log (1 / η)) :=
    Real.log_le_log (div_pos hM1 hl) (div_le_div_of_nonneg_right (by exact_mod_cast h12) hl.le)
  linarith

/-- V020c: `e^{θ·max_c x_c} ≤ Σ_c e^{θ x_c}` (θ ≥ 0). -/
theorem exp_sup_le_sum {Mp : ℕ} (hMp : 0 < Mp) (x : Fin Mp → ℝ) {θ : ℝ} (_hθ : 0 ≤ θ) :
    exp (θ * (Finset.univ.sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hMp⟩⟩) x)) ≤ ∑ c, exp (θ * x c) := by
  obtain ⟨c0, _, hc0⟩ := Finset.exists_mem_eq_sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hMp⟩⟩) x
  rw [hc0]
  exact Finset.single_le_sum (f := fun c => exp (θ * x c)) (fun c _ => (Real.exp_pos _).le) (Finset.mem_univ c0)

/-- V020c: `mgf(max) ≤ Σ mgf` per celle con `e^{θX_c}` integrabile. -/
theorem mgf_max_le {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} {Mp : ℕ} (hMp : 0 < Mp)
    (X : Fin Mp → Ω → ℝ) {θ : ℝ} (hθ : 0 ≤ θ) (hint : ∀ c, Integrable (fun ω => exp (θ * X c ω)) μ) :
    ∫ ω, exp (θ * (Finset.univ.sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hMp⟩⟩) (fun c => X c ω))) ∂μ
      ≤ ∑ c, mgf (X c) μ θ := by
  rw [show (∑ c, mgf (X c) μ θ) = ∫ ω, ∑ c, exp (θ * X c ω) ∂μ by
    rw [integral_finsetSum _ (fun c _ => hint c)]; rfl]
  exact integral_mono_of_nonneg (ae_of_all _ fun ω => (Real.exp_pos _).le)
    (integrable_finsetSum _ (fun c _ => hint c)) (ae_of_all _ fun ω => exp_sup_le_sum hMp _ hθ)

/-- V020d: condizione sufficiente per le celle comuni sbagliate: `θτ ≥ log(2Mc/ε) + K log G` ⇒ `Mc e^{−θτ} G^K ≤ ε/2`. -/
theorem common_sufficient {Mc G ε θτ : ℝ} {K : ℕ} (hMc : 0 < Mc) (hG : 0 < G) (hε : 0 < ε)
    (h : Real.log (2 * Mc / ε) + K * Real.log G ≤ θτ) : Mc * exp (-θτ) * G ^ K ≤ ε / 2 := by
  have hGK : G ^ K = exp (K * Real.log G) := by rw [← Real.exp_log (pow_pos hG K), Real.log_pow]
  rw [hGK, mul_assoc, ← Real.exp_add]
  have : Real.log (Mc / (ε / 2)) ≤ θτ - K * Real.log G := by
    have e : Mc / (ε / 2) = 2 * Mc / ε := by field_simp
    rw [e]; linarith
  have := exp_le_of_log_le hMc (by linarith) this
  have e2 : -θτ + K * Real.log G = -(θτ - K * Real.log G) := by ring
  rw [e2]; exact this

/-- V020d (forma per registrazione): la condizione si legge `θτ/K ≥ log Mc/K + log G + log(2/ε)/K`. -/
theorem common_per_recording {Mc G ε θτ : ℝ} {K : ℕ} (hK : 0 < K) (hMc : 0 < Mc) (hε : 0 < ε) :
    Real.log (2 * Mc / ε) + K * Real.log G ≤ θτ ↔
      Real.log Mc / K + Real.log G + Real.log (2 / ε) / K ≤ θτ / K := by
  have hKr : (0 : ℝ) < K := by exact_mod_cast hK
  have e : Real.log (2 * Mc / ε) = Real.log Mc + Real.log (2 / ε) := by
    rw [← Real.log_mul hMc.ne' (by positivity)]; congr 1; field_simp
  rw [e]
  constructor
  · intro h; rw [le_div_iff₀ hKr]
    have : (Real.log Mc / K + Real.log G + Real.log (2 / ε) / K) * K = Real.log Mc + K * Real.log G + Real.log (2 / ε) := by
      field_simp
    linarith
  · intro h; rw [le_div_iff₀ hKr] at h
    have : (Real.log Mc / K + Real.log G + Real.log (2 / ε) / K) * K = Real.log Mc + K * Real.log G + Real.log (2 / ε) := by
      field_simp
    linarith

/-- V020e: limite superiore C1g a livello di eventi (code dichiarate, da V020c + indipendenza e da V012a). -/
theorem c1g_upper {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {Mc K : ℕ}
    (W : Fin Mc → Ω → ℝ) (S : Ω → ℝ) {τ θ G ε : ℝ} (hMc : 0 < Mc) (hG : 0 < G) (hε : 0 < ε)
    (hW : ∀ c, μ.real {ω | τ ≤ W c ω} ≤ exp (-(θ * τ)) * G ^ K)
    (hS : μ.real {ω | S ω ≤ τ} ≤ ε / 2)
    (hcond : Real.log (2 * Mc / ε) + K * Real.log G ≤ θ * τ) :
    μ.real ((⋃ c, {ω | τ ≤ W c ω}) ∪ {ω | S ω ≤ τ}) ≤ ε := by
  have hMcr : (0 : ℝ) < Mc := by exact_mod_cast hMc
  refine (measureReal_union_le _ _).trans ?_
  have hU : μ.real (⋃ c, {ω | τ ≤ W c ω}) ≤ Mc * exp (-(θ * τ)) * G ^ K := by
    refine (measureReal_iUnion_fintype_le _).trans ?_
    calc ∑ c, μ.real {ω | τ ≤ W c ω} ≤ ∑ _c : Fin Mc, exp (-(θ * τ)) * G ^ K := Finset.sum_le_sum fun c _ => hW c
      _ = Mc * exp (-(θ * τ)) * G ^ K := by simp; ring
  have := common_sufficient (K := K) hMcr hG hε hcond
  linarith

end PGD
