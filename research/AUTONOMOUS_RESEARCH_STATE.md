# Stato della ricerca autonoma — Pretty Good Decoding

**Ramo:** `research/autonomous` (pubblicato su GitHub, `origin`). Il codice di `pgd/` sul ramo `main` è la baseline permanente.
**Comando di arresto:** STOP.
**Vincoli operativi:** si lavora solo mentre la sessione è attiva; push di `research/autonomous` su GitHub (pubblico) dopo ogni versione verificata, autore Protsky senza coautori (vedi `CLAUDE.md`); altre pubblicazioni o download solo con permesso; nessun microfono/altoparlante senza richiesta.

## Obiettivo di prodotto (dall'utente, 4 dicembre 2026) — vedi `MISSION.md`
Ogni iterazione deve far evolvere PGD verso un prodotto con **capacità che i sistemi delle agenzie spaziali oggi non offrono**
(difficili, non impossibili), misurate con prove appaiate e con le garanzie matematiche verificate in Lean.
Nicchia: collegamenti critici a segnale debolissimo (modalità sicura, antenna a basso guadagno, eventi critici), stazioni multiple non
coordinate, piccole sonde. Traccia in `HYPOTHESIS_BACKLOG.md` (H16–H20, più H9–H15 e iter. 7–8).

## Iterazioni
1–7 e 10 chiuse; 8 (scala fitta, verifica 8b del margine continuo), 9 (Doppler variabile) e 11 (difetti RF) in corso.
Dettagli in `RESEARCH_LOG.md`. Verifica formale: V001–V005 e `Shannon.lean` dimostrati (`FORMAL_VERIFICATION/PROVEN_RESULTS.md`).

## Ambiente su questo PC (Windows 11, Ryzen 7 9800X3D 16 thread, 31 GB, GTX 1080 Ti 11 GB)
- Python `.venv\Scripts\python.exe` (3.12) con CuPy (CUDA 12) per l'aggancio su GPU.
- Lanciare gli esperimenti SEMPRE con `research\BENCHMARKS\bench\lancia.py` (1 thread per processo, priorità bassa, al massimo 14
  processi; suffisso `g` = processi che usano anche la GPU, con al massimo `PGD_GPU_SLOTS`=2 alla volta). Senza, OpenBLAS satura la CPU.
- Lean: `research\FORMAL_VERIFICATION\lean\pgdproofs`, `lake build`; assiomi con `lake env lean Axioms.lean`.

## Prossima azione esatta
1. Quando finiscono: confronto appaiato di 007 (`res_p30.jsonl` contro `res_p15.jsonl`, `report.py A B tag`) e di 008
   (`res_mid.jsonl`: i profili intermedi decodificano a soglia e a −0,5 dB come quelli esistenti?), decisioni e registri.
2. Iterazione 9 (H16): curva di rottura della baseline al variare della velocità del Doppler (`EXPERIMENTS/009_doppler_rate/`),
   poi ricevitore con ricerca anche sulla velocità del Doppler; formula della perdita di coerenza verificata in Lean.
3. Poi H19 (soglia del "segno di vita"), H17 (stazioni indipendenti), H14 (senza tasso fisso).

## Riproducibilità
- Immagini di prova: `research/BENCHMARKS/bench/images.py` (12 da scikit-image + 12 NASA in `research/BENCHMARKS/nasa/`).
- Baseline misurata: `research/BENCHMARKS/baseline/e1_v4.jsonl` (Mac M1, CIRRUS v4, 2 dic. 2026). Le prove su PC usano lo stesso
  codice; differenze numeriche fra piattaforme possibili ma piccole (stessi semi).
- Ogni esperimento ha una cartella in `research/EXPERIMENTS/` con script, risultati grezzi e conclusione.
