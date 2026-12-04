# Registro della ricerca

| Iter. | Data | Ipotesi | Esito | Evidenza |
|---|---|---|---|---|
| 0 | 2026-12-04 | Impianto: ramo, banco, baseline (e1_v4, 240 prove appaiate) | — | `BENCHMARKS/baseline/` |
| 1 | 2026-12-04 | U3: priori di sorgente per il decoder di canale | **RESPINTA** | Entropia condizionata dei bit compressi 0,992 bit/bit su 24 immagini (10 182 B ciascuna) → guadagno massimo ≈ 0,035 dB. `EXPERIMENTS/001_source_priors/` |
| 2 | 2026-12-04 | Prefisso ciclico 8 invece di 24 (stesso numero di simboli, -5,7% di tempo/energia) | IN CORSO | `EXPERIMENTS/002_short_cp/` |
| 3 | 2026-12-04 | Inversione bit + CRC sui frame turbo falliti | **RESPINTA** | 1 recupero su 162 fallimenti, 0 errori accettati. `EXPERIMENTS/003_crc_flip/` |
| — | 2026-12-04 | Integrato il motore di verifica (SymPy/mpmath/Hypothesis/Z3; Lean 4 non installabile per spazio) e verificate V001–V004 | SYMBOLICALLY VERIFIED | `FORMAL_VERIFICATION/` |
| 4 | 2026-12-04 | U2: informazione nella firma del pilota | TEORICAMENTE PROMETTENTE | Trascurabile nei profili normali; nel profondo limite superiore +33–39% ma in conflitto con l'aggancio; corretto un mio errore di conto (SNR sommato invece che per passaggio). `EXPERIMENTS/004_pilot_payload/` |
| 5 | 2026-12-04 | Bilancio di collegamento spazio profondo e posizione di PGD | NUMERICALLY SUPPORTED | Modello validato su New Horizons (1,6–2,6 kbit/s stimati, 1–4 dichiarati). PGD inadatto ad alto rate (banda fissa); nicchia: collegamenti di emergenza a basso guadagno; scala dei profili troppo rada (14% del limite a Marte con antenna a basso guadagno). `EXPERIMENTS/005_deep_space_link/` |
