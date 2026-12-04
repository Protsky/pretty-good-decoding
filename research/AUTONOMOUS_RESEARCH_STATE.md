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
1–8, 10, 11 chiuse (8b parziale). In corso: 9 fase 2 (ricerca della velocità del Doppler, `res_rate2.jsonl` in pausa
per dare la GPU alla 014, riprende saltando gli id fatti), 12 (non regressione di `PRODUCT/pgd_next`: A, B, D identici o nel
rumore; C in corso su CPU; E da fare), 13 (soglia d'aggancio, assorbita dalla 014), **14 (T1 "prezzo della ricerca")**.
Verifica formale: V001–V010 (`FORMAL_VERIFICATION/PROVEN_RESULTS.md`): V007 ricerca del Doppler, V008 prezzo della ricerca,
V009 legge del pilota ottimo (C2), V010 separato contro congiunto e costo dei bit nella firma.

## Traccia matematica (dal 4/12 pomeriggio, richiesta dell'utente: teoremi nuovi utili alle agenzie)
`MATHEMATICAL_DERIVATIONS/T1_prezzo_della_ricerca.md`: modello che prevede la soglia d'aggancio misurata entro ~0,5 dB;
C1 (separato ~0,3 dB per raddoppio di K, congiunto ~1,5 dB) e C2 (pilota ottimo crescente con K, dimostrata in Lean);
H26 (bit nella firma quasi gratuiti). Controllo di priorità: T1 noto nella sostanza; dicotomia C1 e forma chiusa C2 non
trovate in letteratura (da confermare). Lezione: per le immagini il limite a K ≤ 8 è il codice dei dati; il guadagno grande
dell'aggancio congiunto è nei messaggi brevi (segno di vita, telemetria d'emergenza).

## Ambiente su questo PC (Windows 11, Ryzen 7 9800X3D 16 thread, 31 GB, GTX 1080 Ti 11 GB)
- Python `.venv\Scripts\python.exe` (3.12) con CuPy (CUDA 12) per l'aggancio su GPU.
- Lanciare gli esperimenti SEMPRE con `research\BENCHMARKS\bench\lancia.py` (1 thread per processo, priorità bassa, al massimo 14
  processi; suffisso `g` = processi che usano anche la GPU, con al massimo `PGD_GPU_SLOTS`=2 alla volta). Senza, OpenBLAS satura la CPU.
- Lean: `research\FORMAL_VERIFICATION\lean\pgdproofs`, `lake build`; assiomi con `lake env lean Axioms.lean`.

## Prossima azione esatta
1. 014: `analisi.py` su `res_joint.jsonl`/`res_vote.jsonl` (aggancio congiunto con tempi noti contro voto, stessi semi);
   `smoke_dec.py` e poi `run_dec.py` (decodifica completa con informazione laterale); `run_pil.py` (C2: pilota 7/10/15% a K=8).
2. Riprendere 009 con 1–2 processi `g` (`PGD_GPU_WAIT=1 PGD_RATEV=2`) e chiudere H16; poi 012 E.
3. H26 sperimentale (firme di Hadamard + trasformata veloce), H11 (codice a basso tasso: leva vera per le immagini).
Coda GPU: `PGD_GPU_WAIT=1` (il posto si prende dopo la preparazione su CPU); al massimo 12 processi miei.

## Riproducibilità
- Immagini di prova: `research/BENCHMARKS/bench/images.py` (12 da scikit-image + 12 NASA in `research/BENCHMARKS/nasa/`).
- Baseline misurata: `research/BENCHMARKS/baseline/e1_v4.jsonl` (Mac M1, CIRRUS v4, 2 dic. 2026). Le prove su PC usano lo stesso
  codice; differenze numeriche fra piattaforme possibili ma piccole (stessi semi).
- Ogni esperimento ha una cartella in `research/EXPERIMENTS/` con script, risultati grezzi e conclusione.
