# 010 — PGD contro la catena standard CCSDS (H18)

**Domanda:** a parità di energia, banda (2250 Hz) e durata (59,8 s), che immagine consegna PGD rispetto alla catena standard
"compressione d'immagine + turbo CCSDS"?
**Catena standard simulata** (`run_std.py`, `j2k.py`), con ipotesi tutte **a favore dello standard**:
- sincronizzazione perfetta, nessuna energia di pilota, nessun prefisso ciclico, nessun roll-off (M = 2·2250·T gradi di libertà);
- JPEG 2000 (OpenJPEG, 9/7, trasformazione di colore attiva) al posto di CCSDS 122, che secondo la sua specifica
  (CCSDS 122.0-B-2, §2.1) scambia prestazioni di compressione con minore complessità rispetto a JPEG 2000;
- un prefisso di n byte vale come una codifica da zero a n byte (OpenJPEG non decodifica i flussi troncati);
- per ogni target, lunghezza del blocco CCSDS (1784/3568/7136/8920 bit) e numero di blocchi scelti **a posteriori** come i migliori.
Codice di canale: il turbo di PGD (polinomi CCSDS, interleaver S-random), ripetizione ciclica fino a riempire M, CRC per blocco.
**PGD:** profili mono −20/−15/−10/−5, stessi 12 immagini; −20/−10 da `BENCHMARKS/baseline/e1_v4.jsonl`, −15/−5 da `res_pgd.jsonl`.

## Risultato (`confronto.txt`)
| Target | Standard: byte, PSNR | PGD: byte, PSNR | ΔPSNR appaiato (PGD − standard) |
|---|---|---|---|
| −20 dB | **nulla** (0/12: il blocco CCSDS più corto non passa; JPEG 2000 non scende sotto ~150 B) | 133 B, 24,5 dB (12/12) | solo PGD |
| −15 dB | 442 B, 26,4 dB | 459 B, 29,1 dB | **+2,68 dB** (p = 0,0005) |
| −10 dB | 1776 B, 34,3 dB | 1524 B, 34,8 dB | **+0,55 dB** (p = 0,001) |
| −5 dB | 5328 B, 41,7 dB | 4509 B, 42,0 dB | +0,27 dB (p = 0,91, non significativo) |

A −0,5 dB dal target: standard 12/12 nelle configurazioni scelte; PGD 8/12 a −20,5 e 12/12 negli altri.

## Decisione: **CONFERMATA** (in simulazione, AWGN)
- Lo standard consegna più byte (+16–18%) grazie alla sincronizzazione regalata, ma l'immagine di PGD è **migliore o uguale** a tutti i
  punti e **nettamente migliore** a −15 e −10 dB.
- **Solo PGD** consegna un'immagine a −20 dB in 60 s.
- Limiti: CCSDS 122 vero non implementato (JPEG 2000 è un avversario più forte); interleaver non CCSDS; LDPC CCSDS non provato;
  canale solo AWGN; nessuna prova RF.
