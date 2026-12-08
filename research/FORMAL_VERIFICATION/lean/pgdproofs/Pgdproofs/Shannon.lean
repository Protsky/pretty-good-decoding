import Mathlib

/-!
# PGD — controllo Shannon (disuguaglianze usate da `shannon_audit/audit.py`)

Modello: canale AWGN a banda `B` (Hz), potenza media ricevuta `P`, densità spettrale monolatera del rumore `N0`,
durata `T`, `K` registrazioni indipendenti della stessa trasmissione (energia totale `K·P·T`, stesso `N0`).
Capacità in nat/s: `cap B P N0 = B · log (1 + P / (N0 · B))`.

Dimostrato qui (senza `sorry`):
* `cap_lt_infinite_band`: `B · log (1 + P/(N0 B)) < P/N0` per ogni `B, P, N0 > 0`
  (il limite in banda infinita è un maggiorante stretto, mai raggiunto a banda finita);
  `capBits_lt`: la stessa cosa in bit/s, `B · log₂(1 + P/(N0 B)) < P / (N0 · ln 2)`.
* `ebn0_gt_log_two`: SE uno schema consegna `k > 0` bit in tempo `T` rispettando la capacità
  (ipotesi `hconv`, l'INVERSO del teorema di codifica di Shannon, NON dimostrato qui), ALLORA
  `Eb/N0 = P·T/(k·N0) > ln 2` (cioè > −1,59 dB).
* `cap_strictMono_passes`: la capacità con `K` registrazioni combinate (`K·P`) cresce strettamente con `K`;
  `ebn0_gt_log_two_passes`: anche con `K` registrazioni, l'energia per bit va contata come `K·P·T/k` e resta `> N0 ln 2`.
* `audit_worst_case`: verifica numerica certificata del caso peggiore trovato dall'audit (prova `mono-10_m05`, CP=8),
  data una limitazione inferiore razionale del valore lineare dell'SNR (ipotesi esplicita, calcolata in Python).

Il teorema di codifica (parte inversa) è un'IPOTESI dichiarata nell'enunciato (`hconv`): Lean certifica
solo l'implicazione "rispetta la capacità ⇒ Eb/N0 > ln 2" e l'algebra del controllo, non la fisica né il teorema di Shannon.
-/

open Real

namespace PGD.Shannon

/-- Capacità AWGN a banda `B` (nat/s). -/
noncomputable def cap (B P N0 : ℝ) : ℝ := B * Real.log (1 + P / (N0 * B))

/-- Il limite in banda infinita `P/N0` (nat/s) è un maggiorante STRETTO della capacità a ogni banda finita. -/
theorem cap_lt_infinite_band {B P N0 : ℝ} (hB : 0 < B) (hP : 0 < P) (hN : 0 < N0) :
    cap B P N0 < P / N0 := by
  unfold cap
  have hx : 0 < P / (N0 * B) := div_pos hP (mul_pos hN hB)
  have hlog : Real.log (1 + P / (N0 * B)) < P / (N0 * B) := by
    have h1 : (0 : ℝ) < 1 + P / (N0 * B) := by linarith
    have h2 : (1 + P / (N0 * B)) ≠ 1 := by linarith
    have := Real.log_lt_sub_one_of_pos h1 h2
    linarith
  have hmul : B * Real.log (1 + P / (N0 * B)) < B * (P / (N0 * B)) := mul_lt_mul_of_pos_left hlog hB
  have heq : B * (P / (N0 * B)) = P / N0 := by
    field_simp
  linarith

/-- Versione in bit/s: `B·log₂(1 + P/(N0 B)) < P/(N0 ln 2)`. -/
theorem capBits_lt {B P N0 : ℝ} (hB : 0 < B) (hP : 0 < P) (hN : 0 < N0) :
    B * Real.logb 2 (1 + P / (N0 * B)) < P / (N0 * Real.log 2) := by
  have hl2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have h := cap_lt_infinite_band hB hP hN
  unfold cap at h
  have e1 : B * Real.logb 2 (1 + P / (N0 * B)) = (B * Real.log (1 + P / (N0 * B))) / Real.log 2 := by
    unfold Real.logb; ring
  have e2 : P / (N0 * Real.log 2) = (P / N0) / Real.log 2 := by
    field_simp
  rw [e1, e2]
  exact div_lt_div_of_pos_right h hl2

/-- **Conseguenza (Eb/N0 > ln 2).** Ipotesi `hconv` = inverso del teorema di codifica di Shannon (NON dimostrato qui):
ogni schema affidabile che consegna `k` bit in tempo `T` con potenza `P` in banda `B` soddisfa
`k ≤ T · B · log₂(1 + P/(N0 B))`. Allora l'energia per bit `Eb = P·T/k` soddisfa `Eb/N0 > ln 2`. -/
theorem ebn0_gt_log_two {B P N0 T k : ℝ} (hB : 0 < B) (hP : 0 < P) (hN : 0 < N0) (hT : 0 < T) (hk : 0 < k)
    (hconv : k ≤ T * (B * Real.logb 2 (1 + P / (N0 * B)))) :
    Real.log 2 < (P * T / k) / N0 := by
  have hl2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hc := capBits_lt hB hP hN
  have hk' : k < T * (P / (N0 * Real.log 2)) := lt_of_le_of_lt hconv (mul_lt_mul_of_pos_left hc hT)
  -- k < T P / (N0 ln 2)  ⇔  ln 2 < P T / (k N0)
  have hkN : 0 < k * N0 := mul_pos hk hN
  rw [div_div, lt_div_iff₀ hkN]
  have : T * (P / (N0 * Real.log 2)) = (P * T) / (N0 * Real.log 2) := by ring
  rw [this, lt_div_iff₀ (mul_pos hN hl2)] at hk'
  nlinarith [hk']

/-- Capacità con `K` registrazioni combinate (energia `K·P`, stesso `N0`): strettamente crescente in `K`. -/
theorem cap_strictMono_passes {B P N0 : ℝ} (hB : 0 < B) (hP : 0 < P) (hN : 0 < N0) :
    StrictMono (fun K : ℕ => cap B (K * P) N0) := by
  intro K1 K2 h
  have hK : (K1 : ℝ) < K2 := by exact_mod_cast h
  have hNB : 0 < N0 * B := mul_pos hN hB
  have hK1 : (0 : ℝ) ≤ K1 := Nat.cast_nonneg K1
  show B * Real.log (1 + K1 * P / (N0 * B)) < B * Real.log (1 + K2 * P / (N0 * B))
  apply mul_lt_mul_of_pos_left _ hB
  apply Real.log_lt_log
  · have : 0 ≤ K1 * P / (N0 * B) := div_nonneg (mul_nonneg hK1 hP.le) hNB.le
    linarith
  · have : K1 * P / (N0 * B) < K2 * P / (N0 * B) :=
      div_lt_div_of_pos_right (mul_lt_mul_of_pos_right hK hP) hNB
    linarith

/-- Con `K ≥ 1` registrazioni l'inverso di Shannon (ipotesi `hconv`, con energia `K·P`) dà
`Eb/N0 > ln 2` con l'energia per bit contata su TUTTE le registrazioni: `Eb = K·P·T/k`. -/
theorem ebn0_gt_log_two_passes {B P N0 T k : ℝ} {K : ℕ} (hK : 0 < K) (hB : 0 < B) (hP : 0 < P) (hN : 0 < N0)
    (hT : 0 < T) (hk : 0 < k)
    (hconv : k ≤ T * (B * Real.logb 2 (1 + K * P / (N0 * B)))) :
    Real.log 2 < (K * P * T / k) / N0 := by
  have hKP : 0 < (K : ℝ) * P := mul_pos (by exact_mod_cast hK) hP
  exact ebn0_gt_log_two hB hKP hN hT hk hconv

/-- **Caso peggiore dell'audit** (prova `mono-10_m05` del ramo CP=8, `res_cp8.jsonl`): 1524 byte utili = 12192 bit,
SNR −10,5 dB riferito a 2500 Hz, durata reale del segnale `T = 126849/2250 s`, una registrazione.
Ipotesi esplicita (dal calcolo in Python, arrotondata per difetto): `snr ≥ 0.0891` (10^(−1,05) = 0,089125…).
Allora `Eb/N0 = snr · 2500 · T / k > ln 2`, cioè la misura rispetta il limite (b). -/
theorem audit_worst_case {snr : ℝ} (hs : (0.0891 : ℝ) ≤ snr) :
    Real.log 2 < snr * 2500 * (126849 / 2250) / 12192 := by
  have h := Real.log_two_lt_d9
  have : (0.0891 : ℝ) * 2500 * (126849 / 2250) / 12192 ≤ snr * 2500 * (126849 / 2250) / 12192 := by
    gcongr
  have hnum : (0.6931471808 : ℝ) < 0.0891 * 2500 * (126849 / 2250) / 12192 := by norm_num
  linarith

end PGD.Shannon

#print axioms PGD.Shannon.cap_lt_infinite_band
#print axioms PGD.Shannon.capBits_lt
#print axioms PGD.Shannon.ebn0_gt_log_two
#print axioms PGD.Shannon.cap_strictMono_passes
#print axioms PGD.Shannon.ebn0_gt_log_two_passes
#print axioms PGD.Shannon.audit_worst_case
