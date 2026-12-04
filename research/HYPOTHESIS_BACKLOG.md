# Ipotesi — ordinate per (potenziale × fattibilità)

Stati: APERTA · IN CORSO · CONFERMATA · PARZIALE · RESPINTA · INCONCLUSIVA · TEORICAMENTE PROMETTENTE
Classe di novità: A tecnica nota · B combinazione/implementazione nuova · C possibile contributo algoritmico · D possibile principio matematico · E congettura

## Dieci direzioni ad alto potenziale
1. Efficienza tempo-energia della forma d'onda (prefisso ciclico, roll-off, pilota) — Traccia A
2. Post-elaborazione dei frame quasi decodificati (bit-flip guidati dalla affidabilità + CRC) — Traccia A
3. Ricostruzione morbida da strati falliti (stima a posteriori dei coefficienti) — Traccia B
4. Aggancio congiunto senza incognite comuni (statistiche invarianti tra passaggi) — Traccia B
5. Pilota portatore di informazione (codebook di firme) — Traccia B
6. Codice unico lungo invece di sotto-strati SIC ad alto SNR — Traccia A
7. Bilancio di collegamento realistico per spazio profondo e mappatura di PGD sui suoi parametri — Traccia A/B
8. Rumore correlato tra passaggi: combinazione con matrice di covarianza stimata — Traccia A
9. Ricostruzione con priori d'immagine forti (denoising) al ricevitore — Traccia A
10. Tetto di tempo/complessità del ricevitore come problema di decisione sequenziale — Traccia A

## Ipotesi non convenzionali (Traccia B) e prime valutazioni
| ID | Ipotesi | Stato | Classe | Nota |
|---|---|---|---|---|
| U1 | La sincronizzazione può restare una distribuzione e il decoder ci marginalizza sopra, guadagnando energia | TEORICAMENTE DEBOLE | A | I limiti CR (0,5–0,9 mHz) sono ~20× sotto la precisione necessaria: perdita da stima puntuale trascurabile in AWGN. Può contare solo con fading veloce |
| U2 | Il pilota può trasportare informazione scegliendo la firma da un codebook | **RESPINTA** (iter. 6) | B | Trascurabile nei profili normali (+0,07…+4,7%); nel profondo fino a +33–39% (limite superiore) in conflitto con l'aggancio coerente. Variante proposta: metà firma nota, metà dati → C003. Iter. 6: con le registrazioni della stessa trasmissione la firma è identica in tutti i passaggi (il ×8 dell iter. 4 vale solo per trasmissioni distinte); in ogni caso è meglio dare quella energia al codice principale |
| U3 | Il modello della sorgente dà priori utili al decoder di canale | **RESPINTA** (iter. 1) | A | Bit compressi quasi incomprimibili: guadagno ≤ 0,035 dB |
| U4 | Le relazioni tra osservazioni contengono informazione oltre la somma delle LLR | RESPINTA (teoria) | A | Con rumore indipendente la somma delle LLR è statistica sufficiente (fattorizzazione). Resta solo il caso di rumore correlato (direzione 8) |
| U5 | Gli strati che falliscono il CRC contengono informazione recuperabile per la ricostruzione, senza inventare dettagli | APERTA | C | Rischio: il codificatore aritmetico propaga gli errori; serve un criterio che garantisca di non peggiorare |

## Coda delle prossime iterazioni
1. ~~Iter. 2 — Prefisso ciclico corto~~ PARZIALE: ok in AWGN (−5,7% energia), −19,5% byte con eco 4 ms. (direzione 1): ipotesi che CP 8 invece di 24, con lo stesso tempo totale, dia +5–6% di byte utili senza perdite in AWGN e con il fading F.1487 "mp", grazie all'equalizzatore lungo. Falsificazione: perdita di successi in fading o guadagno < 3%.
2. ~~Iter. 3 — Bit-flip + CRC~~ RESPINTA.
3. ~~Iter. 4 — Quantificare U2~~ fatto: vedi U2.
5. ~~Iter. 6 — C003 firma mista~~ RESPINTA (analitica): ≤ +3,6% con registrazioni della stessa trasmissione; dominata dal concorrente "15% di potenza al codice principale" (+21,4%).
4. ~~Iter. 5 — Bilancio spazio profondo~~ fatto.
7. ~~Iter. 7 — H7: pilota al 15% nel profilo profondo~~ PARZIALE: +22% fino a −27 dB, perde −28 dB (126 B invece di 103 B, +22%). Falsificazione: meno successi appaiati a −26/−27/−28 dB × 8 registrazioni, o falsi positivi sul rumore. `EXPERIMENTS/007_deep_pilot15/`
8. Iter. 8 — H6: scala di profili fitta / tasso adattivo (perdita da granularità fino a ~5 dB).

## Nuove ipotesi (4 dicembre 2026, dopo le iterazioni 1–8), ordinate per potenziale × fattibilità
| ID | Ipotesi | Guadagno atteso | Costo | Note |
|---|---|---|---|---|
| H9 | CP scelto dal profilo: corto (8) nei profili profondi/AWGN, lungo (24) negli altri; segnalato dalla firma | +5,7% energia (0,25 dB) dove non c'è eco | basso | segue dall'iter. 2 |
| H10 | Frazione ottima del pilota in funzione di SNR e numero di registrazioni (formula: probabilità di aggancio × byte) | generalizza l'iter. 7 | medio | ottimizzazione formalizzabile in Lean |
| H11 | Codice a basso tasso nativo invece della ripetizione ciclica del turbo 1/6 (che non scende sotto −1,08 dB) | 0,3–0,5 dB nei profili ≤ −10 | medio-alto | carte EXIT; vedi audit v4 §codice |
| H12 | Costellazione non binaria (4-PAM / shaping) nei profili ad alto SNR | ~+20% byte a +5 dB (0,94 dB di divario binario) | medio | solo profili ≥ 0 dB |
| H13 | U5 rivisto: stima MMSE dei coefficienti degli strati falliti dalle LLR; per costruzione non peggiora l'MSE atteso rispetto a non usarli | qualità sotto soglia, senza inventare dettagli | alto | classe C; teorema MMSE dimostrabile in Lean |
| H14 | Trasmissione senza tasso fisso (incrementale nel tempo): il ricevitore si ferma appena il CRC passa | risolve la granularità senza conoscere l'SNR | alto | alternativa a H6 per collegamenti senza bilancio noto |
| H15 | Equalizzatore migliore per eco lungo, per rendere CP 8 valido anche nel fading md | +5,7% energia anche su HF | medio | segue dall'iter. 2 |

## Traccia "agenzie spaziali" (4 dicembre 2026): cosa servirebbe perché PGD interessi
Nicchia: collegamenti critici a segnale debolissimo (modalità sicura, antenna a basso guadagno, eventi critici), stazioni multiple
non coordinate, piccole sonde oltre l'orbita bassa. Non i collegamenti principali ad alto rate (già vicini al limite con CCSDS).
| ID | Ipotesi | Perché conta | Costo |
|---|---|---|---|
| H16 | Robustezza alla **velocità di variazione del Doppler** (Hz/s): oggi il canale del banco ha solo offset costante + deriva di clock; il pilota coerente su 60 s si rompe con un chirp Doppler | requisito per eventi critici e manovre; senza questo PGD non è credibile per lo spazio | medio |
| H17 | **Ricezione distribuita**: K stazioni economiche, ognuna sotto soglia, con ritardi, offset e oscillatori *indipendenti*; aggancio e combinazione congiunti | rete di stazioni piccole/amatoriali; l'audit v4 avverte che con incognite indipendenti il guadagno dell'aggancio congiunto sparisce: va misurato | medio-alto |
| H18 | **Confronto equo con lo standard**: stessa energia, banda, durata — CCSDS 122 + turbo CCSDS contro PGD, in bit e in qualità d'immagine | senza questo confronto un'agenzia non legge oltre | alto; CCSDS 122 solo con permesso dell'utente |
| H19 | **Soglia minima di "segno di vita"**: a quale C/N0 PGD consegna almeno un identificativo/stato verificato (pochi byte con CRC) contro i toni di segnalazione usati nelle modalità sicure | valore diretto in caso di anomalia | basso-medio |
| H20 | **Prova su catena RF reale** (SDR in trasmissione e ricezione, attenuatori) | passa da simulazione a misura | richiede hardware e permesso |

**Iter. 10 (H18) avviata il 4/12/2026** con permesso dell'utente: specifica CCSDS 122.0-B-2 scaricata in `research/LITERATURE/`.
Catena standard simulata in `EXPERIMENTS/010_ccsds_chain/` con ipotesi tutte favorevoli allo standard (sincronizzazione perfetta,
nessun pilota, JPEG 2000 al posto di CCSDS 122, scelta a posteriori di blocchi e lunghezze). Osservazioni iniziali: JPEG 2000 non
scende sotto ~150 B (intestazione); il blocco turbo CCSDS più corto (1784 bit) non passa a −20 dB in 60 s. H20 (prova RF) in attesa
di sapere quale hardware è disponibile; trasmissione via etere solo con licenza, altrimenti via cavo con attenuatori.
- **H20 bloccata (4/12/2026):** l'utente non ha hardware SDR per ora. Microfono/altoparlante esclusi dalle regole senza richiesta esplicita.
- **H20b (solo software):** difetti di una catena radio reale nel banco — rumore di fase dell'oscillatore (profilo tipo TCXO/OCXO),
  squilibrio I/Q, quantizzazione a 8 bit (come RTL-SDR), controllo automatico del guadagno — per misurare la robustezza prima della prova RF.

## Velocità del ciclo di prova (4 dicembre 2026, su richiesta dell'utente: iterare più in fretta)

| ID | Idea | Guadagno atteso | Note |
|---|---|---|---|
| H21 | **RESPINTA per analisi dei costi (4/12)**: per velocità le somme deriva×ritardo×profilo (~6e10 operazioni) dominano sulle trasformate (~5e9); la versione separabile deve rifarle tutte, guadagno ≤ ~10%. Leve vere: meno ritardi da cercare (tempi noti, H23) o meno profili. Testo originale: **Ricerca della velocità del Doppler separabile**: per V007c il residuo quadratico dentro un blocco da 3 s è trascurabile (Var 1,1e-4 rad²), quindi un dechirp di velocità `a` equivale a spostare la frequenza del blocco k di `a·(t_k − t_c)`. La ricerca su `a` diventa una somma spostata di tabelle calcolate una volta sola (come la deriva di clock già fa sui ritardi): da 21 agganci completi a ~1 | ~10–20× sulla ricerca | memoria: tabella (bin × blocchi × profili × ritardi) troppo grande intera; servono finestra di frequenza o pochi profili. Il teorema che serve (blocco ≈ spostamento di frequenza, perdita ≤ V007c) è già in Lean |
| H22 | **Prove surrogate**: per le domande sull'aggancio (H10, H16, H19) misurare solo la metrica di aggancio (secondi) invece della decodifica completa (minuti), e confermare con decodifiche complete solo i punti decisivi | ~10× sul numero di punti esplorabili | il criterio va validato: aggancio riuscito ⇒ decodifica riuscita, su un campione |

## Traccia matematica guidata dai bisogni delle agenzie (4 dicembre 2026, richiesta dell'utente: trovare teoremi nuovi utili)
| ID | Problema | Perché conta | Primo passo |
|---|---|---|---|
| H23 | **Prezzo della ricerca** (T1): energia minima d'aggancio in funzione del volume d'incertezza (frequenza, velocità del Doppler, ritardo, profilo) e del numero di registrazioni | il modello prevede ~4,75 dB a K = 8 fra l'aggancio di oggi e uno congiunto con tempi noti | `MATHEMATICAL_DERIVATIONS/T1_prezzo_della_ricerca.md`; confronto con 013; aggancio congiunto con ritardo noto |
| H24 | **Pilota ottimo** p*(S, K, M) combinando T1 con la soglia di decodifica dei dati | rende H10 una formula dimostrata | dopo 013 |
| H25 | **Segno di vita certificato**: la firma del profilo come beacon con identificativo; soglia minima dimostrata contro i toni DS1 | modalità sicura delle sonde | H19 + T1 con J = numero di messaggi |
