# Controllo Shannon di tutti i risultati misurati di PGD

Data: 4 dicembre 2026. Ramo `research/autonomous` (nessun commit: file nuovi in questa cartella e `lean/pgdproofs/Pgdproofs/Shannon.lean`).
Riproduzione: `.venv\Scripts\python.exe -I research\FORMAL_VERIFICATION\shannon_audit\audit.py` (≈75 s; uscita in `audit_output.txt`,
dati in `audit_result.json`); Lean: `lake env lean Pgdproofs/Shannon.lean` in `research\FORMAL_VERIFICATION\lean\pgdproofs` (uscita in `lean_output.txt`).

## Esito in breve

* **Nessuna violazione, nemmeno apparente.** 1039 righe lette da 9 file; 869 prove riuscite (`ok=true`) controllate; 78 righe di solo rumore.
* **Margine minimo dalla capacità AWGN (a): +1,58 dB** (W = 2250 Hz; +1,58 dB anche con la banda occupata 2385 Hz).
* **Margine minimo dal limite in banda infinita (b), Eb/N0 ≥ −1,59 dB: +1,72 dB** (Eb/N0 utile più basso misurato: **+0,13 dB**).
* Margine minimo dall'approssimazione normale a lunghezza finita (c), ε = 10⁻²: +1,42 dB (sia BI-AWGN sia ingresso gaussiano).
* Caso peggiore in tutti i limiti: gruppo `mono-10_m05` del ramo CP = 8 (`EXPERIMENTS/002_short_cp/res_cp8.jsonl`), 1524 B a −10,5 dB.
* Nessuna riga di solo rumore con `ok=true` o byte > 0 (nessun falso CRC accettato). Byte osservati tutti coerenti con gli strati del trasmettitore.
* Prove a livello di codice (turbo Monte Carlo e iter. 3): margine minimo +0,69 dB dal limite di Shannon a tasso 1/30, +0,79 dB da −1,59 dB.

## Convenzioni di conto (verificate nel codice, non assunte)

| Voce | Dove | Come è trattata |
|---|---|---|
| SNR | `BENCHMARKS/bench/channels.py` | rumore reale con varianza `p/snr·(FS/2)/2500`, `p` = potenza media del segnale trasmesso ⇒ **P/N0 = snr·2500 Hz** esatto (N0 monolatero). L'SNR "in 2500 Hz" non è una banda di capacità: entra solo come P/N0. |
| Banda della capacità | `pgd/modem.py` (`FB=2250`, `RO=.06`, filtro RRC) | (a) calcolata sia con W = 2250 Hz (nominale) sia con W = 2385 Hz (banda occupata, più favorevole allo schema ⇒ controllo più severo). Differenza ≤ 0,07 dB. |
| Durata e energia | `modem.transmit` | `p` è misurata sull'intero segnale (dopo il clipping PAPR, zeri di bordo compresi), quindi E = p·len(x)/FS = P·T_x con T_x = n0/2250, n0 = 480·(256+CP)+128 (+arrotondamento a multiplo di 3). **CP = 24: T = 59,79 s; CP = 8: T = 56,38 s.** Usare 480·280/2250 = 59,73 s anche per il ramo CP = 8 avrebbe *sovrastimato* l'energia di 0,25 dB, nascondendo una parte del margine: errore evitato. |
| Pilota, CP, strato analogico | `modem2.setp` | energia spesa e non portatrice di bit: **inclusa** in E (è il conto corretto per Shannon). Colonna informativa `b_dati`: margine con la sola energia dei simboli dati digitali (senza pilota, CP, analogico) — non è un limite rigoroso, ma anche così il minimo è +1,32 dB. |
| Byte | `modem.receive`: `len(got)` | solo byte utili degli strati con CRC valido; **CRC (4 B/strato) escluso**. Variante con il CRC contato come informazione: minimo (b) +1,71 dB. Lo strato analogico migliora la PSNR ma non è contato in bit (la sua energia è comunque in E). |
| Più registrazioni (`passes`) | `bench/run.py` | K ricezioni della stessa x con rumori indipendenti ⇒ energia K·P·T con lo stesso N0 (statistica sufficiente = somma). Gruppi `deep-26`: K = 8. |
| Fading (F.1487 mp/md) | `channels.watterson` | guadagni Rayleigh normalizzati a potenza media 1 per percorso. Lo script **riproduce esattamente** i guadagni dei semi usati e li applica a un segnale surrogato in banda: potenza ricevuta/trasmessa al massimo **+0,03 dB**, molto sotto i margini (> 5,5 dB). Per media su un canale con E|h|² = 1, la capacità AWGN alla potenza media è comunque un maggiorante (Jensen). |
| Strati per profilo | `modem2.setp` copiato in numpy | profili ricostruiti (mono-20: [133]; mono-10: [1524]; mono0: 3×3980; strati0: [43,191,733,4057,4057,1101]; profondo 30 %: [103], 15 %: [126]): ogni valore di `bytes` osservato è una somma di prefisso ⇒ file e modello coerenti. |

## Tabella per gruppo (margine minimo in dB sul gruppo; positivo = rispetta il limite)

Colonne: (a) capacità AWGN W = 2250 / 2385 Hz; (b) banda infinita (−1,59 dB); (c) approssimazione normale ε = 10⁻², BI-AWGN e gaussiana.
`A_cp24_combinato.jsonl` riproduce i numeri di `e1_v4.jsonl` + `res_cp24.jsonl` (stesse righe) e non è ripetuto.

| File | Gruppo | n ok | SNR dB | K | CP | bit (max) | Eb/N0 min | (a) 2250 | (a) 2385 | (b) | (c) BI-AWGN | (c) gauss |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline e1_v3 / e1_v4 | mono-20_at | 48 / 24 | −20,0 | 1 | 24 | 1064 | +1,48 | +3,06 | +3,06 | +3,07 | +2,57 | +2,57 |
| baseline e1_v3 / e1_v4 | mono-20_m05 | 22 / 15 | −20,5 | 1 | 24 | 1064 | +0,98 | +2,56 | +2,56 | +2,57 | +2,07 | +2,07 |
| baseline e1_v3 / e1_v4 | mono-10_at | 24 / 24 | −10,0 | 1 | 24 | 12192 | +0,88 | +2,34 | +2,35 | +2,48 | +2,19 | +2,19 |
| baseline e1_v3 / e1_v4 | mono-10_m05 | 24 / 24 | −10,5 | 1 | 24 | 12192 | +0,38 | +1,84 | +1,85 | +1,98 | +1,69 | +1,69 |
| baseline e1_v3 / e1_v4 | mono0_at | 24 / 24 | 0,0 | 1 | 24 | 95520 | +1,94 | +2,42 | +2,49 | +3,54 | +2,30 | +2,37 |
| baseline e1_v3 / e1_v4 | mono0_m05 | 21 / 21 | −0,5 | 1 | 24 | 63680 | +3,21 | +4,07 | +4,11 | +4,80 | +3,98 | +4,00 |
| baseline e1_v3 / e1_v4 | strati0_at | 24 / 24 | 0,0 | 1 | 24 | 72648 | +3,13 | +3,89 | +3,94 | +4,73 | +3,79 | +3,82 |
| baseline e1_v3 / e1_v4 | strati0_m5 | 24 / 24 | −5,0 | 1 | 24 | 7736 | +7,86 | +9,37 | +9,37 | +9,45 | +9,18 | +9,18 |
| baseline e1_v3 / e1_v4 | fadmp_strati0 | 24 / 24 | +2,0 | 1 | 24 | 72648 | +5,13 | +5,89 | +5,94 | +6,73 | +5,79 | +5,82 |
| 002 res_cp24 | fadmd_strati0 | 35 | +3,0 | 1 | 24 | 72648 | +6,13 | +6,89 | +6,94 | +7,73 | +6,79 | +6,82 |
| 002 res_cp8 | mono-20_at | 24 | −20,0 | 1 | 8 | 1064 | +1,22 | +2,80 | +2,80 | +2,81 | +2,31 | +2,31 |
| 002 res_cp8 | mono-20_m05 | 10 | −20,5 | 1 | 8 | 1064 | +0,72 | +2,30 | +2,30 | +2,31 | +1,81 | +1,81 |
| 002 res_cp8 | mono-10_at | 24 | −10,0 | 1 | 8 | 12192 | +0,63 | +2,08 | +2,08 | +2,22 | +1,92 | +1,92 |
| **002 res_cp8** | **mono-10_m05** | 12 | −10,5 | 1 | 8 | 12192 | **+0,13** | **+1,58** | **+1,58** | **+1,72** | **+1,42** | **+1,42** |
| 002 res_cp8 | mono0_at | 24 | 0,0 | 1 | 8 | 95520 | +1,69 | +2,10 | +2,17 | +3,28 | +1,96 | +2,04 |
| 002 res_cp8 | mono0_m05 | 11 | −0,5 | 1 | 8 | 63680 | +2,95 | +3,76 | +3,81 | +4,54 | +3,67 | +3,70 |
| 002 res_cp8 | fadmp_strati0 | 12 | +2,0 | 1 | 8 | 72648 | +4,88 | +5,58 | +5,63 | +6,47 | +5,48 | +5,52 |
| 002 res_cp8 | fadmd_strati0 | 33 | +3,0 | 1 | 8 | 72648 | +5,88 | +6,58 | +6,63 | +7,47 | +6,48 | +6,52 |
| 007 res_p15 | deep-26 | 3 | −26,0 | 8 | 24 | 1008 | +4,74 | +6,32 | +6,32 | +6,33 | +5,82 | +5,82 |
| 007 res_p30 | deep-26 | 3 | −26,0 | 8 | 24 | 824 | +5,62 | +7,20 | +7,20 | +7,21 | +6,65 | +6,65 |
| **Minimo globale** | | 869 | | | | | **+0,13** | **+1,58** | **+1,58** | **+1,72** | **+1,42** | **+1,42** |

Prove a livello di codice (Eb/N0 imposto, BPSK reale, n = 30·K; punti con almeno un frame decodificato; Eb sui K bit con CRC o sui K−32 utili):

| File | K | Eb/N0 min con successi | (a) Shannon a R = 1/30 | (b) −1,59 dB | (c) BI-AWGN, ε = max(FER, 10⁻²) |
|---|---|---|---|---|---|
| baseline/turbo_mc.jsonl | 896, 3232 | −0,80 dB (FER 0,92–0,97) | +0,69 | +0,79 | +0,87 |
| 003_crc_flip/res.jsonl | 1096, 8136 | −0,60 dB | +0,89 | +0,99 | +0,95 |

Il caso peggiore (a) è controllato in modo indipendente con mpmath a 30 cifre: +1,5760 dB (W = 2250), +1,5842 dB (W = 2385), (b) +1,7214 dB, Eb/N0 = +0,1297 dB: coincide con lo script.

## Anomalie

Nessuna violazione, quindi nessuna causa da cercare. Note di contabilità emerse e già corrette nello script:

1. **Durata del ramo CP = 8.** La durata 480·280/2250 s vale solo per CP = 24; il ramo CP = 8 trasmette per 56,38 s. Con la durata sbagliata l'energia sarebbe sovrastimata di 0,25 dB (margine apparente più basso del vero: errore *prudente*, non pericoloso, ma inesatto). Lo script usa la durata reale per variante di codice.
2. **Zeri di bordo.** `transmit` aggiunge 64+64 campioni nulli e la potenza `p` è misurata anche su di essi: l'energia vera è p·T_x con T_x = 59,79 s (non 59,73). Effetto 0,004 dB, ininfluente, ma è il conto esatto.
3. **Righe duplicate.** `A_cp24_combinato.jsonl` ripete righe di altri file e `res_p15/res_p30` contengono un id ripetuto (ripresa dopo interruzione); i minimi non cambiano.
4. **Esperimenti in corso.** I gruppi `deep-27`/`deep-28` (iter. 7) e i risultati di `008_dense_ladder` non erano ancora scritti al momento del controllo: rieseguire `audit.py` quando arrivano (lo script legge tutti i `res*.jsonl` e conosce già i parametri di `code_p15`, `code_cp8` e `code_mid`).

I margini dal limite (≈ 1,6–3 dB nel banco AWGN) sono dell'ordine atteso da codici turbo a tasso 1/30 di qualche migliaio di bit più l'energia del pilota (6–30 %) e del CP (0,4 dB): nessun segnale di risultati "troppo buoni".

## Teoremi Lean (`Pgdproofs/Shannon.lean`, modulo nuovo, compila senza `sorry`)

Modello: `cap B P N0 = B · log(1 + P/(N0·B))` (nat/s). Tutti dipendono solo dagli assiomi standard `[propext, Classical.choice, Quot.sound]` (`#print axioms`).

| Teorema | Enunciato | Ipotesi | Stato |
|---|---|---|---|
| `cap_lt_infinite_band` | B·log(1 + P/(N0 B)) < P/N0 | B, P, N0 > 0 | **PROVEN** |
| `capBits_lt` | B·log₂(1 + P/(N0 B)) < P/(N0 ln 2) | B, P, N0 > 0 | **PROVEN** |
| `ebn0_gt_log_two` | ln 2 < (P·T/k)/N0, cioè Eb/N0 > −1,59 dB | B, P, N0, T, k > 0 e **`hconv`: k ≤ T·B·log₂(1 + P/(N0 B))** | **PROVEN dato `hconv`** |
| `cap_strictMono_passes` | K ↦ B·log(1 + K·P/(N0 B)) strettamente crescente su ℕ | B, P, N0 > 0 | **PROVEN** |
| `ebn0_gt_log_two_passes` | ln 2 < (K·P·T/k)/N0 (energia di tutte le K registrazioni) | come sopra con K·P, K ≥ 1 | **PROVEN dato `hconv`** |
| `audit_worst_case` | ln 2 < snr·2500·(126849/2250)/12192 | **`snr ≥ 0,0891`** (valore lineare di −10,5 dB = 0,089125…, dato numerico) | **PROVEN dato il dato** |

**L'inverso del teorema di codifica di Shannon NON è dimostrato in Lean**: compare come ipotesi esplicita `hconv` negli enunciati.
Lean certifica che *se* uno schema rispetta la capacità *allora* Eb/N0 > ln 2 (anche contando K registrazioni), e che il limite in banda
infinita è un massimo stretto mai raggiunto a banda finita; non certifica la fisica del canale, né che il modem rispetti il modello AWGN.
`audit_worst_case` certifica l'aritmetica del caso peggiore (con `Real.log_two_lt_d9`), dato il valore lineare dell'SNR.

## Classificazione

| Affermazione | Classe |
|---|---|
| B·log(1+P/(N0B)) < P/N0; monotonia nel numero di registrazioni | PROVEN (Lean, senza `sorry`) |
| Capacità rispettata ⇒ Eb/N0 > ln 2 (anche con K registrazioni) | PROVEN, condizionato all'ipotesi dichiarata `hconv` (inverso di Shannon, teorema noto ma non formalizzato qui) |
| Tutte le 869 prove riuscite rispettano (a) e (b) con margine ≥ +1,58 dB | NUMERICALLY SUPPORTED (script + controllo mpmath; aritmetica del caso peggiore PROVEN in Lean dato l'SNR) |
| Tutte rispettano l'approssimazione normale (c) con margine ≥ +1,42 dB | NUMERICALLY SUPPORTED (approssimazione, non un limite rigoroso) |
| Il fading dei semi usati non aumenta la potenza ricevuta di oltre 0,03 dB | NUMERICALLY SUPPORTED (guadagni esatti dei semi, segnale surrogato) |
| Coerenza dei byte con gli strati del trasmettitore | NUMERICALLY SUPPORTED (modello `setp` ricostruito, 869/869 coerenti) |
