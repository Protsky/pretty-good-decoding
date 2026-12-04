# Stato della ricerca autonoma — Pretty Good Decoding

**Ramo:** `research/autonomous` (locale, non pubblicato). Il codice di `pgd/` sul ramo `main` è la baseline permanente.
**Comando di arresto:** STOP.
**Vincoli operativi:** si lavora solo mentre la sessione è attiva; nessun push, pubblicazione o download senza permesso esplicito; nessun microfono/altoparlante senza richiesta.

## Ultima iterazione completata
Vedi `RESEARCH_LOG.md` (la riga più recente è lo stato vero).

## Direzione corrente
Vedi la prima voce APERTA di `HYPOTHESIS_BACKLOG.md`.

## Riproducibilità
- Ambiente: Python 3.14, numpy/scipy/numba/pillow (versioni in `requirements.txt` del ramo main), Mac M1.
- Immagini di prova: `research/BENCHMARKS/bench/images.py` (12 da scikit-image + 12 NASA in una cartella `nasa/` indicata da `PGD_IMAGES`; le NASA non sono nel repository).
- Baseline misurata: `research/BENCHMARKS/baseline/e1_v4.jsonl` = stesso codice di `pgd/` (provenienza: CIRRUS v4, 2 dic. 2026, 240 prove appaiate con la v3).
- Ogni esperimento ha una cartella in `research/EXPERIMENTS/` con script, risultati grezzi e conclusione.
