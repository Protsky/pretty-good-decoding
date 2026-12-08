# Istruzioni per Claude Code — ripresa della ricerca PGD

Se l'utente scrive "prosegui da qui" (o simile), fai **esattamente** questo, senza chiedere altro.

## 1. Prepara l'ambiente (solo ciò che manca)
Questo PC è Windows. Esegui da PowerShell, nella cartella del repository:

```powershell
powershell -ExecutionPolicy Bypass -File research\setup_windows.ps1
```

Lo script controlla e installa solo ciò che manca: Git, Python ≥3.12 (via winget), l'ambiente `.venv` con le librerie,
Lean 4 (elan) e la cache di Mathlib nel progetto `research\FORMAL_VERIFICATION\lean\pgdproofs`.
Se un passo fallisce, leggi l'errore, correggilo e riprova; annota il problema in `research/RESEARCH_LOG.md`.
Usa sempre `.venv\Scripts\python.exe` per eseguire il codice.

## 2. Riprendi la missione
1. Leggi la missione e le regole: `research/MISSION.md`.
2. Leggi lo stato: `research/AUTONOMOUS_RESEARCH_STATE.md`, poi l'ultima riga di `research/RESEARCH_LOG.md`.
3. Prendi la prossima azione da "Prossima azione esatta" in `AUTONOMOUS_RESEARCH_STATE.md` e la coda in `research/HYPOTHESIS_BACKLOG.md`.
4. Continua le iterazioni senza chiedere conferma finché l'utente non scrive **STOP**.

## Regole che non cambiano
- Ramo di lavoro: `research/autonomous`. Il codice in `pgd/` sul ramo `main` è la baseline: non modificarlo per gli esperimenti; usa copie in `research/EXPERIMENTS/<nnn>/`.
- Commit locali con autore `Protsky <93293872+Protsky@users.noreply.github.com>`, **senza** righe di coautore.
- **Push (istruzione dell'utente, 4/12/2026):** dopo ogni versione chiusa e verificata (iterazione decisa, Lean che compila senza `sorry`,
  risultati senza errori) fare `git push origin research/autonomous`. Autore e committer sempre Protsky, **mai** righe di coautore o
  attribuzioni a Claude. Mai push su `main` né di altri rami (es. `backup/*`). Il repository è **pubblico**: niente documenti di terzi
  (PDF in `research/LITERATURE/` restano locali), niente dati privati.
- Nessuna altra pubblicazione, acquisto o download di software non elencato qui senza permesso esplicito dell'utente.
- Non usare microfono o altoparlanti senza richiesta esplicita.
- Ogni affermazione matematica: verifica con SymPy (`research/FORMAL_VERIFICATION/sympy/`) e, quando possibile, con Lean senza `sorry`.
- Riporta anche i risultati negativi; non dichiarare miglioramenti senza confronto appaiato sugli stessi semi.
- Le immagini del banco sono in `research/BENCHMARKS/nasa/` + scikit-image; non serve impostare `PGD_IMAGES`.
