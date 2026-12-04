# Stato della ricerca autonoma — Pretty Good Decoding

**Ramo:** `research/autonomous` (locale, non pubblicato). Il codice di `pgd/` sul ramo `main` è la baseline permanente.
**Comando di arresto:** STOP.
**Vincoli operativi:** si lavora solo mentre la sessione è attiva; nessun push, pubblicazione o download senza permesso esplicito; nessun microfono/altoparlante senza richiesta.

## Ultima iterazione completata
Iterazione 5 (bilancio spazio profondo). Iterazione 2 parzialmente completata. Dettagli in `RESEARCH_LOG.md`.

## Trasferimento
Il 4 dicembre 2026 la ricerca è stata spostata dal Mac a un PC Windows. Lean 4 + Mathlib: progetto creato in
`research/FORMAL_VERIFICATION/lean/pgdproofs` (toolchain v4.37.0-rc2), cache non ancora scaricata: `lake exe cache get`.

## Prossima azione esatta
1. Completare l'ambiente (`research/setup_windows.ps1`), poi `lake build` nel progetto Lean.
2. Chiudere l'iterazione 2: eseguire il caso mancante `fadmd_strati0` (fading F.1487 "md", 12 semi) sia per CP=24 sia per CP=8:
   `.venv\Scripts\python.exe research\EXPERIMENTS\002_short_cp\run_cp24_md.py <percorso assoluto di pgd> <percorso assoluto>\research\EXPERIMENTS\002_short_cp\res_cp24.jsonl`
   (per CP=8: stessa cosa con `research\EXPERIMENTS\002_short_cp\code_cp8` e `res_cp8.jsonl`; `run.py` riprende saltando gli id già fatti).
   Poi confronto appaiato con `research\BENCHMARKS\bench\report.py A B tag` e decisione finale.
3. Formalizzare in Lean V001 (ring) e V004c (log(1+x) > x/(1+x) per x>0) senza `sorry`.
4. Iterazione 6: esperimento C003 (firma del pilota mista) — vedi `HYPOTHESIS_BACKLOG.md`.
5. Iterazione 7: H6 scala di profili fitta.

## Direzione corrente
Vedi la prima voce APERTA di `HYPOTHESIS_BACKLOG.md`.

## Riproducibilità
- Ambiente: Python 3.14, numpy/scipy/numba/pillow (versioni in `requirements.txt` del ramo main), Mac M1.
- Immagini di prova: `research/BENCHMARKS/bench/images.py` (12 da scikit-image + 12 NASA in `research/BENCHMARKS/nasa/`).
- Baseline misurata: `research/BENCHMARKS/baseline/e1_v4.jsonl` = stesso codice di `pgd/` (provenienza: CIRRUS v4, 2 dic. 2026, 240 prove appaiate con la v3).
- Ogni esperimento ha una cartella in `research/EXPERIMENTS/` con script, risultati grezzi e conclusione.
