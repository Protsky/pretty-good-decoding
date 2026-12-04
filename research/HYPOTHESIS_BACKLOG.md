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
| U2 | Il pilota può trasportare informazione scegliendo la firma da un codebook | TEORICAMENTE PROMETTENTE (iter. 4) | B | Trascurabile nei profili normali (+0,07…+4,7%); nel profondo fino a +33–39% (limite superiore) in conflitto con l'aggancio coerente. Variante proposta: metà firma nota, metà dati → C003 |
| U3 | Il modello della sorgente dà priori utili al decoder di canale | **RESPINTA** (iter. 1) | A | Bit compressi quasi incomprimibili: guadagno ≤ 0,035 dB |
| U4 | Le relazioni tra osservazioni contengono informazione oltre la somma delle LLR | RESPINTA (teoria) | A | Con rumore indipendente la somma delle LLR è statistica sufficiente (fattorizzazione). Resta solo il caso di rumore correlato (direzione 8) |
| U5 | Gli strati che falliscono il CRC contengono informazione recuperabile per la ricostruzione, senza inventare dettagli | APERTA | C | Rischio: il codificatore aritmetico propaga gli errori; serve un criterio che garantisca di non peggiorare |

## Coda delle prossime iterazioni
1. **Iter. 2 — Prefisso ciclico corto** (direzione 1): ipotesi che CP 8 invece di 24, con lo stesso tempo totale, dia +5–6% di byte utili senza perdite in AWGN e con il fading F.1487 "mp", grazie all'equalizzatore lungo. Falsificazione: perdita di successi in fading o guadagno < 3%.
2. ~~Iter. 3 — Bit-flip + CRC~~ RESPINTA.
3. ~~Iter. 4 — Quantificare U2~~ fatto: vedi U2.
5. Iter. 6 — Esperimento C003: firma mista (30 chip noti + 30 chip dati) nel profilo profondo.
4. ~~Iter. 5 — Bilancio spazio profondo~~ fatto.
6. Iter. 7 — H6: scala di profili fitta / tasso adattivo (perdita da granularità fino a ~5 dB).
