# Registro della ricerca

| Iter. | Data | Ipotesi | Esito | Evidenza |
|---|---|---|---|---|
| 0 | 2026-12-04 | Impianto: ramo, banco, baseline (e1_v4, 240 prove appaiate) | — | `BENCHMARKS/baseline/` |
| 1 | 2026-12-04 | U3: priori di sorgente per il decoder di canale | **RESPINTA** | Entropia condizionata dei bit compressi 0,992 bit/bit su 24 immagini (10 182 B ciascuna) → guadagno massimo ≈ 0,035 dB. `EXPERIMENTS/001_source_priors/` |
| 2 | 2026-12-04 | Prefisso ciclico 8 invece di 24 (stesso numero di simboli, -5,7% di tempo/energia) | **PARZIALE** | A pari SNR nessuna perdita su AWGN (6 gruppi, 12–24 semi) e fading F.1487 mp (11/11): stesso risultato con il 5,7% di energia in meno. Manca il fading md (eco 4 ms). `EXPERIMENTS/002_short_cp/confronto_parziale.txt` |
| 3 | 2026-12-04 | Inversione bit + CRC sui frame turbo falliti | **RESPINTA** | 1 recupero su 162 fallimenti, 0 errori accettati. `EXPERIMENTS/003_crc_flip/` |
| — | 2026-12-04 | Integrato il motore di verifica (SymPy/mpmath/Hypothesis/Z3; Lean 4 non installabile per spazio) e verificate V001–V004 | SYMBOLICALLY VERIFIED | `FORMAL_VERIFICATION/` |
| 4 | 2026-12-04 | U2: informazione nella firma del pilota | TEORICAMENTE PROMETTENTE | Trascurabile nei profili normali; nel profondo limite superiore +33–39% ma in conflitto con l'aggancio; corretto un mio errore di conto (SNR sommato invece che per passaggio). `EXPERIMENTS/004_pilot_payload/` |
| 5 | 2026-12-04 | Bilancio di collegamento spazio profondo e posizione di PGD | NUMERICALLY SUPPORTED | Modello validato su New Horizons (1,6–2,6 kbit/s stimati, 1–4 dichiarati). PGD inadatto ad alto rate (banda fissa); nicchia: collegamenti di emergenza a basso guadagno; scala dei profili troppo rada (14% del limite a Marte con antenna a basso guadagno). `EXPERIMENTS/005_deep_space_link/` |
| — | 2026-12-04 | Trasferimento su PC Windows: CLAUDE.md, MISSION.md, setup_windows.ps1, immagini del banco nel repository | — | vedi `AUTONOMOUS_RESEARCH_STATE.md` |
| — | 2026-12-04 | Ambiente Windows (Ryzen 7 9800X3D, 16 thread, Python 3.12 .venv) | — | Problema: al primo `lake exe cache get` clang si è bloccato (codice 3236495362) e `lake build` ha iniziato a compilare Mathlib da sorgente; fermato, cache riscaricata al secondo tentativo. Script corretto con tentativi ripetuti |
| — | 2026-12-04 | Formalizzazione Lean di V001 e V004 | **PROVEN** | 6 teoremi senza `sorry`, solo assiomi standard. `FORMAL_VERIFICATION/PROVEN_RESULTS.md` |
| 6 | 2026-12-04 | C003: firma del pilota mista (30 chip noti + 30 dati) | **RESPINTA** | Revisione avversaria: con registrazioni della stessa trasmissione la firma è uguale in tutti i passaggi → ≤ 30 bit (+3,6%); con trasmissioni distinte +16,6…+19,5% ma dominata da "15% di potenza al codice principale" (+21,4%), con la stessa perdita di aggancio. Corregge la lettura dell'iter. 4. `EXPERIMENTS/006_mixed_signature/` |
