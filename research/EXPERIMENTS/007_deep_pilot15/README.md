# 007 — Pilota al 15% nel profilo profondo (H7)

**Ipotesi:** dimezzare il pilota del profilo profondo (30% → 15% della potenza) porta la stessa energia al codice principale
(+22% di byte: 126 B invece di 103 B) senza perdere successi a −27/−28 dB con 8 registrazioni della stessa trasmissione.
**Codice:** `code_p15/` (unica differenza `modem2.setp`: `A_PIL` 0,30 → 0,15 per il profilo 6). Baseline `pgd/`.
**Prove:** 12 semi per punto a −26/−27/−28 dB, 8 registrazioni, AWGN con cfo e deriva di clock; 6 prove di solo rumore. Stessi semi.
Aggancio su GPU validato identico alla CPU (`BENCHMARKS/bench/confronta_gpu.py`).

| SNR | 30% (103 B) | 15% (126 B) | PSNR appaiato |
|---|---|---|---|
| −26 dB | 12/12 | 12/12 | +0,75 dB (p<0,001) |
| −27 dB | 12/12 | 11/12 | +0,79 dB (p=0,001) |
| −28 dB | 12/12 | **2/12** (McNemar p=0,002) | — |
| rumore | 0/6 | 0/6 | — |

## Decisione: **PARZIALE**
- Fino a −27 dB: +22% di byte e +0,75 dB di PSNR con la stessa affidabilità (11–12/12).
- A −28 dB il 15% non basta: la portata minima peggiora di circa 1 dB. Coerente con la previsione (3 dB di energia nota in meno
  per l'aggancio; il codice principale lavora allo stesso Eb/N0 nei due bracci).
- Uso nel prodotto: **due profili profondi** — 30% per la portata massima (−28 dB), 15% per +22% di byte quando il bilancio
  garantisce ≥ −27 dB. È lo stesso principio della scala fitta (iter. 8). La firma del profilo 7 è libera.
- La frazione ottima in funzione di SNR e registrazioni resta da derivare (H10).
