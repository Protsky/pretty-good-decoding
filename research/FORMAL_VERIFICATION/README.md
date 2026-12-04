# Verifica matematica indipendente

Scoperta (ipotesi, derivazioni) e verifica (strumenti) sono separate: ogni affermazione matematica usata nella ricerca
viene ricontrollata con uno strumento che non ripete il ragionamento originale.

| Strumento | Stato | Uso |
|---|---|---|
| SymPy 1.14 | installato | identità, derivate, integrali, limiti, matrici (`sympy/`) |
| mpmath 1.3 | installato | precisione arbitraria |
| Hypothesis 6.170 | installato | ricerca automatica di controesempi |
| Z3 | presente (Homebrew) | vincoli e soddisfacibilità |
| **Lean 4 + Mathlib** | installato su Windows (v4.37.0-rc2, cache Mathlib scaricata il 4/12/2026); vedi `PROVEN_RESULTS.md` | dimostrazioni formali senza `sorry`; installazione autorizzata dall'utente il 4/12/2026 |

Classi: PROVEN · SYMBOLICALLY VERIFIED · NUMERICALLY SUPPORTED · CONJECTURE · UNVERIFIED · REFUTED · INCONCLUSIVE.
Una verifica simbolica controlla l'algebra, **non** che il modello descriva bene il sistema fisico.

Esecuzione: `python sympy/v001_v004.py` (stampa OK/FALLITO per ogni controllo).
