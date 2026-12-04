# T1 — Il prezzo della ricerca: quanto costa in energia non sapere frequenza, tempo e profilo

*4 dicembre 2026. Stato: **IPOTESI CON PREVISIONE NUMERICA** (modello + Monte Carlo); da verificare con l'esperimento 013 e da formalizzare in Lean.*

## Perché (bisogno delle agenzie)
Fonti controllate in questa sessione (solo ciò che i risultati di ricerca riportano):
- La DSN è sovraccarica: la pianificazione parte spesso con il 20–40% di tempo richiesto in più di quello disponibile, e le
  missioni piccole ottengono poche sessioni a settimana (articoli JPL sulla pianificazione DSN, es.
  https://ai.jpl.nasa.gov/public/papers/johnston-iwpss2019-userprefopt.pdf). Ogni dB risparmiato si traduce in antenne più piccole
  o in meno tempo d'antenna.
- I CubeSat nello spazio profondo usano antenne a media gamma in modalità sicura a 62,5 bit/s verso le parabole da 70 m
  (MarCO, fonte secondaria: va confermato su fonti JPL primarie).
- La modalità "beacon" (Deep Space 1) riduce la telemetria a pochi toni che indicano l'urgenza
  (https://www.jpl.nasa.gov/nmp/ds1/tech/beacon.html): il "segno di vita" è un problema di rilevazione a SNR bassissimo.
- Nei telecomandi d'emergenza (2 byte, sonda in rotazione libera, SNR molto basso) i codici corti CCSDS sono ancora oggetto
  di studio (Baldi et al., https://arxiv.org/pdf/1310.0744).
- Nella letteratura sui pacchetti corti il costo del sincronismo è stato studiato per tempi e fading
  (es. https://arxiv.org/pdf/1712.06387, https://arxiv.org/pdf/1810.07834), **non ho trovato** una legge che dia l'energia
  minima includendo la ricerca congiunta di frequenza, velocità del Doppler, ritardo e profilo con più registrazioni.
  Questo è il buco candidato (da verificare ancora con una ricerca più profonda prima di dichiararlo nuovo).

## Modello
Statistica non coerente a blocchi: per ogni passaggio `nb` blocchi, rumore di ogni blocco esponenziale di media 1,
il pilota aggiunge `E_blk/N0 = p·S·2500·T/nb` (S in 2500 Hz come nel banco, `p` frazione di potenza del pilota, T = 59,7 s).
M celle di ricerca (frequenza × ppm × ritardo), J = 18 profili. Tre ricevitori:
- **A** (oggi, `eqlong.vote`): massimo per passaggio, poi somma dei massimi.
- **C** (congiunto realistico): frequenza, ppm e profilo comuni a tutti i passaggi, ritardo proprio di ogni passaggio.
- **B** (congiunto ideale): anche il ritardo è comune o noto (es. ora di trasmissione e tempo di luce noti dalle effemeridi).

## Previsione (p = 0,15, soglia al 50%; `EXPERIMENTS/014_search_price/teoria.py`)
| K passaggi | A (oggi) | C | B |
|---|---|---|---|
| 2 | −28,5 dB | −30,0 | −30,25 |
| 4 | −29,0 | −30,5 | −32,25 |
| 8 | −29,5 | −31,0 | −34,25 |
| 16 | −29,75 | −31,5 | −36,25 |

Lettura: con incognite private per passaggio il guadagno di più registrazioni quasi sparisce (A: +1,25 dB da 2 a 16
passaggi); se le incognite sono comuni l'aggancio migliora di ~1,5 dB per raddoppio (legge √K). **A K = 8 la differenza
fra il ricevitore di oggi e quello congiunto con tempi noti è ~4,75 dB solo sull'aggancio.**
Misura (iter. 7): soglia ~ −27,6 dB a K = 8 per p = 0,15, cioè ~2 dB peggio del modello A. Due spiegazioni possibili:
perdite pratiche dell'aggancio (copertura dei profili, griglia di ppm, PAPR) oppure il limite è già la decodifica dei dati.
L'esperimento 013 (solo aggancio) separa le due.

## Cosa si potrebbe dimostrare (traccia per Lean)
1. Limite d'unione: P(errore d'aggancio) ≤ (M·J − 1)·P(rumore > τ) + P(segnale < τ), con code di Chernoff per somme di
   esponenziali e per la chi-quadro non centrale → soglia `E/N0 ≥ √(n)·(√(2 ln MJ) + z) / K` (forma esplicita da derivare).
2. Inverso: nessun ricevitore fa meglio di `ln(MJ)` (tipo Fano sulle M·J ipotesi).
3. Conseguenza operativa: ogni dimezzamento del volume d'incertezza (frequenza, ritardo) vale una quantità calcolabile di dB;
   con il ritardo noto la soglia scende come √K. Insieme a H10 dà la frazione di pilota ottima p*(S, K, M).
Questi pezzi singolarmente sono classici (teoria della rilevazione); la novità candidata è la legge completa per la
trasmissione di immagini/telemetria a più registrazioni con griglia di Doppler e velocità del Doppler, con le costanti
certificate.

## Aggiornamento (stesso giorno)
- **Validazione**: l'esperimento 013 (solo aggancio, pilota 30%) dà la soglia al 50% a ~−31 dB (K=2) e ~−32 dB (K=4); il
  modello A prevede −31,5 e −32 dB. Il modello prevede la misura entro ~0,5 dB.
- **Congettura C1** (Monte Carlo fino a K=64, `014_search_price/congettura.py`): con incognite private per registrazione
  la soglia scende di ~0,33 dB per raddoppio di K (crescita logaritmica); con incognite comuni di 1,5–2 dB (legge √K).
  A K=64 la differenza è 9,2 dB.

  | K | 1 | 2 | 4 | 8 | 16 | 32 | 64 |
  |---|---|---|---|---|---|---|---|
  | A (oggi) | −28,20 | −28,79 | −29,16 | −29,56 | −29,89 | −30,19 | −30,50 |
  | B (congiunto) | −28,12 | −30,35 | −32,50 | −34,40 | −36,20 | −37,99 | −39,68 |
- **Congettura C2 (legge del pilota ottimo)**: se l'aggancio congiunto richiede `S ≥ a/(p√K)` e i dati, combinati su K
  registrazioni, `S ≥ b/((1−p)K)`, allora `p* = a√K/(a√K+b)` e `S*(K) = (a√K+b)/K`: per K piccolo dominano i dati
  (−3 dB per raddoppio), per K grande l'aggancio (−1,5 dB) e la quota ottima di pilota **cresce** con K. Con l'aggancio
  separato (C1) il guadagno di più registrazioni ha un tetto. Formalizzazione Lean in corso (V009).
- **Ricevitore congiunto con tempi noti** (`014_search_price/jacq.py`): prima prova a −31,5 dB, K=8, pilota 15% →
  profilo e frequenza giusti (metrica 145 contro 98 del secondo). Confronto appaiato in corso (`run_joint.py`).
- **C2 dimostrata in Lean** (V009, `Pgdproofs/PilotLaw.lean`, 7 teoremi senza sorry): pilota ottimo, sua crescita con K,
  guadagno per raddoppio fra −3 e −1,5 dB, tetto con aggancio separato.
- **H25 prima stima (solo modello, `segno_vita.py`)**: tutta la potenza nella firma (4 bit circa, 18 messaggi), trama da
  59,7 s: soglia C/N0 ≈ −2,5 dB-Hz con 1 registrazione; con 16 registrazioni −4,1 dB-Hz (ricevitore di oggi) contro
  −10,5 dB-Hz (congiunto con tempi noti). Da confrontare con le soglie dei toni beacon solo quando avrò una fonte che le dà.
