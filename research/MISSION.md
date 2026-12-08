# Missione (sintesi fedele delle istruzioni dell'utente)

Fonte: due istruzioni dell'utente del 4 dicembre 2026 ("PGD — Autonomous Scientific Discovery Engine" e "Mathematical Verification Engine").

## Obiettivo
Ricerca scientifica autonoma e continua su Pretty Good Decoding: cercare principi matematici e algoritmi realmente migliori
per rappresentare, trasmettere, rivelare e ricostruire informazione in condizioni estreme (segnale debolissimo, banda e energia
limitate, sincronismo incerto, osservazioni multiple e incomplete; applicazione di riferimento: spazio profondo).
Obiettivo principale: massimizzare l'informazione recuperata in modo affidabile per joule trasmesso, con vincoli realistici.

## Regole di esecuzione
- Iterazioni continue, senza chiedere conferma; la prima tappa è l'iterazione 100, poi si prosegue. **Unico comando di arresto: STOP.**
- Ogni iterazione: scoperta → letteratura → ipotesi falsificabile → derivazione matematica → disegno dell'esperimento →
  implementazione minima → validazione → revisione avversaria → decisione (CONFERMATA / PARZIALE / RESPINTA / INCONCLUSIVA /
  TEORICAMENTE PROMETTENTE) → salvataggio e iterazione successiva.
- Due tracce parallele: A (evoluzione scientifica di PGD) e B (scoperta radicale, anche abbandonando l'architettura).
- Mai inventare riferimenti; mai dichiarare di violare Shannon o la disuguaglianza di elaborazione dei dati;
  distinguere congettura, osservazione numerica, risultato empirico validato, dimostrazione formale.
- Confronti equi: stesso payload, banda, durata, energia e canale; contare l'energia extra dei passaggi multipli.
- Preservare la baseline, rami isolati, test riproducibili, nessun risultato inventato.
- Non pubblicare, caricare dati privati, sostenere costi o modificare infrastrutture esterne senza autorizzazione.

## Verifica matematica
- Scoperta (Claude) separata dalla verifica (strumenti): SymPy, mpmath, NumPy/SciPy, Z3, Hypothesis, Lean 4 + Mathlib.
- Pipeline per ogni risultato importante: formulazione → derivazione → verifica simbolica → formalizzazione Lean →
  falsificazione avversaria → verifica numerica → classificazione
  (PROVEN · SYMBOLICALLY VERIFIED · NUMERICALLY SUPPORTED · CONJECTURE · UNVERIFIED · REFUTED · INCONCLUSIVE).
- Nessun `sorry`/`admit`/assiomi non dichiarati per dire "dimostrato". Una dimostrazione Lean certifica il modello, non la fisica.
- Registro persistente in `research/FORMAL_VERIFICATION/` (README, lean/, sympy/, counterexamples/, verification_reports/,
  CONJECTURE_REGISTER.md, PROVEN_RESULTS.md, UNRESOLVED_RESULTS.md). Non cancellare mai teorie fallite.

## File di stato da mantenere
`AUTONOMOUS_RESEARCH_STATE.md`, `RESEARCH_LOG.md`, `DISCOVERY_REGISTER.md`, `HYPOTHESIS_BACKLOG.md`,
`MATHEMATICAL_DERIVATIONS/`, `EXPERIMENTS/`, `BENCHMARKS/`, `LITERATURE_REVIEW.md`.

## Obiettivo di prodotto (istruzione dell'utente, 4 dicembre 2026)
Ogni iterazione deve **implementare ed evolvere** il progetto verso funzioni che i sistemi delle agenzie spaziali (NASA e altre) oggi
non hanno, difficili ma non impossibili, così che dopo n iterazioni esista un prodotto verificato (prove appaiate + garanzie in Lean)
che un'agenzia vorrebbe adottare. Regole che restano: nessuna affermazione di novità senza ricerca bibliografica che la sostenga;
Lean certifica le garanzie matematiche del modello, non il prodotto fisico; risultati negativi riportati come tali.
Le funzioni confermate si integrano in una copia candidata del prodotto (`research/PRODUCT/`), mai in `pgd/` (baseline).
