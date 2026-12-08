# 002 — Prefisso ciclico corto (CP 8 invece di 24)

**Ipotesi:** con lo stesso numero di simboli, CP 8 accorcia la trasmissione del 5,7% (stessa potenza → 5,7% di energia in meno,
0,25 dB) senza perdere successi, grazie all'equalizzatore lungo (`eqlong.py`).
**Codice:** `code_cp8/` (unica differenza: `modem.py`, `CP=8`). Baseline: `pgd/` (CP=24).
**Prove:** mono −20/−10/0 dB a soglia e −0,5 dB, strati0 con fading ITU-R F.1487 "mp" e "md", rumore puro. Stessi semi.
**Risultato** (`confronto_finale.txt`):
- AWGN (6 gruppi, 12–24 semi) e fading "mp": nessuna perdita (stessi successi, PSNR identico; mono −20 −0,5 dB: 8 → 10).
- Rumore puro: 0 falsi positivi su 6 in entrambi.
- Fading "md" (eco 4 ms, 36 semi): CP8 **perde** il 19,5% dei byte (test del segno p = 0,022), immagine completa 26/36 contro 33/36.

## Decisione: **PARZIALE**
- Dove non c'è eco lungo (collegamento in vista diretta, spazio profondo: canale ≈ AWGN) CP 8 è un guadagno netto del 5,7%
  di energia (0,25 dB) senza perdite misurate.
- Come impostazione unica **no**: su canali con eco di alcuni ms (radio HF, stanze) perde circa un quinto dei byte.
- Possibile seguito: CP scelto dal profilo (corto nei profili profondi/AWGN, lungo nei profili per HF/acustica), segnalato dalla firma.
