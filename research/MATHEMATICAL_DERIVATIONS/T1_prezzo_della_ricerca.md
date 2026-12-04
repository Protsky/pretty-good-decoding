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

## C2 applicata ai nostri numeri (`014_search_price/c2_numeri.py`, stima)
Costanti: aggancio congiunto `a = p·S·√K` alla soglia del modello B (1,54e-4); dati `b = (1−p)·S·K` dalla soglia dell'iter. 7
(1,18e-2, nell'ipotesi che a K=8 il limite sia la decodifica, come suggerisce il modello A che mette l'aggancio a −29,5 dB).

| K | p* congiunto | S* congiunto | p* separato | S* separato | guadagno |
|---|---|---|---|---|---|
| 1 | 0,013 | −19,22 | 0,019 | −19,19 | 0,03 dB |
| 8 | 0,036 | −28,15 | 0,101 | −27,84 | 0,31 dB |
| 16 | 0,050 | −31,10 | 0,173 | −30,49 | 0,60 dB |
| 64 | 0,094 | −36,91 | 0,420 | −34,97 | 1,94 dB |

**Lettura.** (1) Per le immagini con poche registrazioni il limite è la decodifica dei dati: l'aggancio congiunto vale
0,3 dB a K=8, 2 dB a K=64. (2) La legge spiega l'iter. 7 (15% meglio di 30% a K=8) e prevede l'ottimo attuale a ~10%:
previsione verificabile. (3) Il guadagno grande è nel regime dei **messaggi brevi** (segno di vita, telemetria
d'emergenza), dove l'energia è quasi tutta prezzo della ricerca: lì il congiunto vale 3–6 dB (H25).
(4) Per le immagini la leva vera resta il codice dei dati (H11): lì il divario da Shannon misurato è ≥ 1,58 dB.

## Congettura C1 — perché il ricevitore separato cresce solo come log K (argomento euristico)
Per registrazione il profilo giusto vale `Y = max(S, N_max)` e uno sbagliato `X ≈ N_max` (massimo di M celle, coda
esponenziale → Gumbel di scala ~1). La somma su K vince se `K·Δ(λ) ≳ √K·σ·√(2 ln J)`, con `Δ(λ) = E[(S − N_max)^+]`.
Sotto la soglia della singola registrazione `Δ(λ) ~ exp(−(t_M − λ))`, quindi `λ_A(K) ≈ λ_1 − ½·ln K`: in unità lineari
la soglia scende di una costante per raddoppio, in dB di ~0,3 dB (misurato nel Monte Carlo: 0,33). Con incognite
comuni la statistica è una sola somma e vale √K. Dimostrazione formale: da fare (servono code di Gumbel).

## Idea H26 (da esplorare): messaggio d'emergenza nella firma con codici di Hadamard
Le firme dei profili sono 60 segni ±1. Con 64 firme di Hadamard (6 bit) tutte le correlazioni si calcolano insieme
con una trasformata di Walsh-Hadamard veloce dentro l'aggancio: il costo d'energia cresce solo come `ln(M·J)`
(T1), quindi 6 bit di stato costano poco più del solo "segno di vita".

## H26 — i bit nella firma costano quasi nulla (modello, soglia 90%, `014_search_price/h26.py`)
| K | J messaggi (bit) | C/N0 separato | C/N0 congiunto |
|---|---|---|---|
| 1 | 2 (1) | −1,77 | −1,34 |
| 1 | 4096 (12) | −0,33 | −0,41 |
| 16 | 2 (1) | −3,92 | −9,61 |
| 16 | 18 (4,2) | −3,36 | −9,44 |
| 16 | 1024 (10) | −3,08 | −9,06 |
Passare da 1 a 10–12 bit di stato costa ~0,5–1,4 dB di C/N0 (prezzo ∝ ln(M·J), con M ≫ J). Con 16 registrazioni e
tempi noti il messaggio di emergenza da 10 bit sta a −9 dB-Hz contro −3 dB-Hz del ricevitore separato (6 dB).
Regola di progetto proposta: un beacon a toni con pochi stati spreca l'energia "pagata" per la ricerca; conviene
caricare la firma con 6–12 bit (codici di Hadamard / firme quasi ortogonali). Va confrontato con i toni reali quando ne
avrò le soglie da una fonte.

## Controllo di priorità (ricerca web, sola lettura di titoli/abstract — da approfondire)
- **T1** (costo ∝ log del numero di celle): **noto** nella sostanza (valori estremi, Pfa globale in GNSS). Nuova solo la
  presentazione con le J firme e come "prezzo energetico".
- **C1**: il ramo congiunto (√K, perdita d'integrazione non coerente) è **noto** (Borio & Akos 2008; letteratura GNSS
  sulla post-detection integration). La dicotomia log K contro √K legata a incognite condivise o private per
  registrazione **non trovata**: probabilmente nuova come enunciato quantitativo.
- **C2**: la ripartizione pilota/dati è un tema noto (GNSS: BeiDou B1C, Won et al. TAES 2012) ma per un singolo
  ricevitore; la forma chiusa p*(K) crescente con le registrazioni **non trovata** (confidenza media: è una derivazione
  elementare, potrebbe stare in rapporti JPL/ESA non indicizzati).
- **Formalizzazione**: esistono teoremi di Shannon in Coq e probabilità per comunicazioni in HOL; **nessuna** legge di
  progetto di aggancio/pilota formalizzata in Lean trovata.
- Da leggere prima di dichiarare novità: tesi di Borio sull'acquisizione GNSS, Won et al. 2012, rapporti TDA 42-103/42-104.

## Conseguenza per le reti di piccole stazioni (H17)
La stessa dicotomia C1 vale per N stazioni che ascoltano la stessa sonda: con oscillatori e orologi indipendenti
(incognite private) l'aggancio guadagna ~0,3 dB per raddoppio di N; con un riferimento comune (oscillatori agganciati al
GPS, tempi noti) ~1,5–2 dB. Modello, N=16: −29,9 dB contro −36,2 dB (6,3 dB). Da verificare in simulazione con oscillatori
indipendenti.

## Controllo di priorità approfondito (fonti aperte e lette)
- Borio, tesi PoliTo 2008 (https://www.ucalgary.ca/engo_webdocs/other/DBorio_Torino_Apr08.pdf): perdita d'integrazione
  non coerente (cap. 5); nessuna ottimizzazione pilota/dati; "channel combining" = dati/pilota, non antenne.
- Axelrad et al., *Collective detection*, GPS World 2010 (https://gge.ext.unb.ca/Resources/gpsworld.january10.pdf): ricerca
  congiunta con incognite condivise, solo qualitativa, nessuna legge in K né confronto con "massimo poi somma".
- Rogstad, TDA 42-107 (https://ntrs.nasa.gov/api/citations/19920005021/downloads/19920005021.pdf) e Mileant & Hinedi,
  TDA 42-104 (https://ipnpr.jpl.nasa.gov/progress_report/42-104/104K.html): nel DSN la combinazione a portante debole
  richiede di allineare ritardo e fase prima di sommare; lo schema "ogni antenna aggancia da sola" fallisce sotto soglia.
  Concetto qualitativo, senza leggi di scala.
- Hassibi & Hochwald 2003 (https://authors.library.caltech.edu/6794): energia di training ottima rispetto a SNR, coerenza e
  antenne, non rispetto al numero di osservazioni combinate.
**Verdetto provvisorio**: C1 PARZIALMENTE NOTO (meccanismo noto e "ovvio a posteriori"; la formulazione quantitativa
log K contro √K con la regola per le reti non trovata). C2 NON TROVATO nella forma p*(K), idea generale nota; algebra
elementare. Da controllare ancora: Won et al. TAES 2012, MUSTER / collective detection multi-ricevitore,
Bradley et al. ION GNSS 2010, letteratura radar sulla "collapsing loss".

## Sera del 4/12: catena formale V011–V014 e prime misure appaiate
- **V011**: coda di Chernoff per la somma di blocchi di rumore esponenziali (prima ipotesi tolta).
- **V012**: coda inferiore del segnale (modello gaussiano dichiarato) e limite di raggiungibilità T1 completo:
  P(errore) ≤ MJ·e^{−n(δ−log(1+δ))} + e^{−ns²/(2v)}; condizione sufficiente esplicita su λ.
- **V013**: conoscere i tempi riduce M; il guadagno che ne viene è fra 5·log10(L/L′) e 10·log10(L/L′) dB, cioè solo
  **0,5–0,8 dB** per 20 000 → 200 ritardi. Lezione: il guadagno grande NON viene dal restringere la ricerca.
- **V014**: per il ricevitore separato il vantaggio del profilo giusto è al più Σ_k (S_k − N_k)⁺, la somma degli eccessi del
  segnale sopra il massimo del rumore della singola registrazione (deterministico); con ipotesi dichiarate la soglia
  scende solo linearmente in log K. Monte Carlo (M=1e6, n=6): separato λ ≈ 3,76 − 0,43·ln K; congiunto ∝ K^−0,62;
  differenza 8,4 dB a K=64. Ipotesi aperte: criterio Δ ≥ c/√K (anti-concentrazione dei massimi) e segnale gaussiano.
- **Il meccanismo, ora chiaro**: il guadagno di più registrazioni viene dal *sommare prima di massimizzare*, possibile
  solo se le incognite (frequenza, deriva, ritardo) sono comuni o note relativamente.
- **Misure appaiate (014, solo aggancio, pilota 30%, 12 semi)**: K=2, 4 dB sotto la soglia stimata: separato 3/12,
  congiunto 12/12 (McNemar p=0,004); K=4, −4 dB: separato **0/12**, congiunto **12/12** (p<0,001).
- **H26, progetto delle firme (`014_search_price/firme.py`)**: con somma non coerente a blocchi da 10 periodi conta la
  correlazione per blocco. 64 firme casuali: energia raccolta in media da una firma sbagliata 0,100 (peggiore 0,400); insieme
  ottimizzato 0,086 (0,367), che coincide con il limite di Welch (J−L)/(L(J−1)) = 0,0857. **Risultato negativo**: le firme
  casuali sono già quasi ottime, il guadagno del progetto è trascurabile.
