# Idee ad alto impatto (4 dicembre 2026, notte) — da dimostrare o smontare

## O1 — Legge dell'oscillatore per l'accumulo di più passaggi (candidato principale)
**Enunciato.** Fra due passaggi la frequenza dell'oscillatore di bordo deriva di circa f_c·σ_y(τ) (deviazione di Allan
sull'intervallo τ fra i passaggi, dopo aver tolto il Doppler previsto dalle effemeridi). Se f_c·σ_y(τ) ≲ 1/T_b (risoluzione
di un blocco coerente) la frequenza è **comune** e i passaggi si sommano con la legge √K; altrimenti diventa incertezza
**privata** con Mp ≈ 2·f_c·σ_y(τ)·T_b celle per passaggio e, per C1g/V020/V021, il guadagno di K passaggi crolla verso il
regime logaritmico.
**Conto illustrativo** (`EXPERIMENTS/014_search_price/oscillatore.py`; f_c = 8,4 GHz, T_b ≈ 10 s; i valori di σ_y sono
ordini di grandezza illustrativi da verificare su fonti): guadagno da 1 a 64 passaggi ≈ 8,1 dB con oscillatore ultra-stabile
(σ_y ~ 1e-12, deriva ~0,008 Hz), 6,1 dB con OCXO (1e-10), 3,8 dB con TCXO da CubeSat (1e-8). Cioè: **una piccola sonda con
oscillatore economico perde circa metà del guadagno di ascoltarla più volte**, e la legge dice quale stabilità serve.
**Perché è nuovo (da verificare)**: unisce la stabilità di Allan con la dicotomia comune/privato (C1g) in un requisito di
progetto per l'oscillatore, legato al numero di passaggi; non visto nei controlli di letteratura fatti finora.
**Impatto**: specifica d'oscillatore per CubeSat nello spazio profondo; scelta fra USO e TCXO quantificata in dB.
**Verifiche**: (1) Lean: condizione di "comunanza" da V007d (varianza di fase lineare) + C1g; (2) simulazione: deriva casuale
di frequenza per passaggio con σ data, ricevitore congiunto con finestra di frequenza privata stretta; (3) fonti sui valori
reali di σ_y(τ) per USO/OCXO/TCXO.

## N1 — Navigazione dal solo segnale di vita (funzione di prodotto, novità bassa)
Dati 014: dove la telemetria non passa (≈ −34 dB in 2500 Hz, ≈ 0 dB-Hz) l'aggancio congiunto stima la frequenza con errore
rms 0,005–0,02 Hz, limitato dalla griglia (il limite di Cramér–Rao è ~0,001 Hz): in banda X ≈ 0,2–0,7 mm/s di velocità radiale.
Il Doppler da portante debolissima con ricevitori a ciclo aperto è tecnica nota: valore come funzione (ritrovare una sonda
persa con lo stesso segnale che porta lo stato), non come teorema. Miglioramento semplice: rifinitura di frequenza dopo
l'aggancio fino al limite di Cramér–Rao.

## P1 — Bilancio di collegamento certificato (prodotto)
Ogni margine del bilancio (aggancio, beacon, pilota, scala) come teorema Lean con ipotesi dichiarate: V008–V021 coprono già
aggancio, beacon certificato (V018), pilota (V009), scala (V016). Novità: nessuna formalizzazione del genere trovata.
Impatto: margini "dimostrati" per le modalità di emergenza.

## Lezioni dai controlli di priorità (per non ripetere)
T1 e T4 erano noti (valori estremi; Chandar–Tchamkerten–Tse 2013). La novità realistica sta nelle **combinazioni** con
quantità operative (numero di passaggi, stabilità dell'oscillatore, densità della scala) e nella certificazione.

### O1 — valori reali e controllo di priorità (4/12 notte)
- USO di classe spaziale (Asmar 1997, TDA 42-129, https://tda.jpl.nasa.gov/progress_report/42-129/129F.pdf): σ_y ≈ 1e-13
  a 10–1000 s (Cassini, Mars Observer); invecchiamento 2–7e-11 al giorno, in gran parte deterministico. GRAIL in volo < 1e-13.
- TCXO dell'Iris (MarCO, CAPSTONE) (Ely, Towfic, Sorensen 2024, https://navi.ion.org/content/71/1/navi.633): specifica
  < 1e-9 a 1 s (misura ~4e-11 a 1 s); bias sceso di ~50 Hz in 8 h nella prova di laboratorio.
- Lettura con V023 (σ_y ≤ 3e-12 a 8,4 GHz per frequenza comune entro 1 dB): con USO la parte **residua non modellata**
  della deriva fra passaggi resta comune (l'invecchiamento si stima come parametro comune, come lo spin-down nelle ricerche
  di onde gravitazionali); con il TCXO di un CubeSat la deriva fra passaggi (decine di Hz) è privata ⇒ regime C1g.
- **Priorità: PARZIALMENTE NOTO.** Il criterio "deriva entro un bin del segmento" è noto (onde gravitazionali: Suvorova
  et al. 2016, arXiv:1606.02412, con inseguimento HMM quando la frequenza vaga; GNSS). Non trovati: la formulazione
  comune/privata per più passaggi o stazioni di sonde, il crollo del guadagno da √K al regime logaritmico, il requisito
  d'oscillatore in funzione di K con il confronto USO/OCXO/TCXO. Avvertenza: con frequenza correlata fra passaggi
  (inseguimento tipo HMM) esiste una via di mezzo fra comune e privato, da modellare.

## S1 — Ago in K pagliai: il massimo è subottimo di un fattore ~M (candidato matematico principale, 4/12 notte)
**Problema.** K registrazioni indipendenti; in ciascuna una sola di M celle private contiene il segnale (posizione
uniforme, indipendente fra registrazioni). Statistica di oggi: massimo per registrazione, poi somma. Statistica ottima
(Neyman–Pearson): log-rapporto di verosimiglianza mediato sulle celle, log((1/M)Σ_c f1(X_c)/f0(X_c)) ("massimo morbido").
**Enunciato (modello gaussiano).** E₀[L_K²] = (1 + (e^{μ²}−1)/M)^K ⇒ confine di rivelazione μ² ≈ log(1 + M/K):
log(M/K) per K ≪ M, M/K per K ≫ M. Il test del massimo richiede invece μ² ≳ M²/(K log M) per K grande: perde un fattore
≈ M/log M in potenza e cambia regime a K ≈ M² invece di K ≈ M.
**Evidenze (modello Gamma del ricevitore, `014_search_price/s1_lr.py`)**: Mp=100: guadagno della verosimiglianza sul
massimo 0,19 dB (K=1), 0,41 (K=64), 0,53 (K=256), 2,8–3,5 dB (K ≥ 1024: cambio di regime vicino a K ≈ M, come previsto).
**Impatto se regge**: per i casi con incognite private (CubeSat con TCXO, stazioni indipendenti) un ricevitore a
"massimo morbido" recupera parte del guadagno che oggi si perde; e un teorema di confine di rivelazione con la
quantificazione della perdita del massimo.
**Da fare**: Lean V024 (secondo momento esatto, impossibilità, confine, perdita del massimo), controllo di letteratura
mirato (Ingster, Donoho–Jin, Addario-Berry–Broutin–Devroye–Lugosi 2010 sui test combinatori), ricevitore reale.
**Controllo di priorità S1 (4/12 notte)**: (a) NOTO — corollario di Addario-Berry, Broutin, Devroye, Lugosi, *On combinatorial
testing problems*, Ann. Statist. 2010 (https://arxiv.org/pdf/0908.3437), Prop. 3.2/3.4 con la classe dei "trasversali";
probabilmente anche Jin 2004 ("Detecting a target in very noisy data from multiple looks", non letto). (b) PARZIALMENTE
NOTO: il test "massimo poi somma" è il loro *maximum test*, analizzato solo grossolanamente (μ ≳ √(2 log M)); la legge
locale μ² ≳ M²/(K log M), la perdita ≈ M/log M e il cambio di regime a K ≈ M² non trovati. Ridimensionamento: il semplice
test di somma globale (Prop. 2.1) raggiunge già l'ordine ottimo μ² ≍ M/K. Per le comunicazioni restano da leggere
Beaulieu–Hopkins–McLane (JSAC 1990, intercettazione di salti di frequenza, ricevitore "average likelihood") e Chung (GLR per
segnali a salti multipli). Lezione: il nucleo di S1 è statistica nota; l'uso pratico (ricevitore a massimo morbido per
passaggi con incognite private) resta da misurare: braccio `priv_soft` in `015_station_network`.

## S1b — Diagramma di fase esatto del test "somma dei massimi per blocco" (candidato, 4/12 notte)
**Modello**: K = M^α blocchi, M celle N(0,1) per blocco, una cella per blocco con media μ (posizione uniforme e
indipendente). Statistica: Σ_k max_c X_{k,c} (= *maximum test* di Addario-Berry et al. 2010 per la classe dei trasversali).
**Enunciato congetturato** (in unità ρ = μ²/(2 ln M)):
  ρ_SM(α) = (1 − √(α/2))²  per 0 ≤ α < 2;  μ² ≍ M²/K (a meno di log) per α > 2.
**Verifica numerica** (`014_search_price/s1b_fase.py`, momenti esatti per blocco, somma normale): μ/√(2 ln M) converge al
valore previsto: α=0,5 → 0,541/0,528/0,522 (M=1e3/1e5/1e7) contro 0,500; α=1 → 0,328/0,316/0,311 contro 0,293;
α=1,5 → 0,169/0,152/0,146 contro 0,134 (convergenza lenta, correzioni logaritmiche).
**Confronto con il confine ottimo** (sparse mixture di Ingster/Donoho–Jin con n = KM, ε = 1/M, β = 1/(1+α), convertito
in unità di 2 ln M: ρ_opt = (√(1+α) − √α)² per α ≤ 1/3; (1−α)/2 per 1/3 ≤ α ≤ 1; → 0 per α > 1):
- per 1/3 ≤ α ≤ 1: **ρ_SM − ρ_opt = (√α − 1/√2)²**, un quadrato perfetto: il test del massimo è asintoticamente ottimo
  **solo per α = 1/2 (K = √M)**, dove le due frontiere sono tangenti; altrove è strettamente peggiore;
- per α ≤ 1/3 è peggiore di una costante nell'esponente; per 1 < α < 2 il massimo ha soglia ~ √(2 ln M)·(1−√(α/2)) mentre
  l'ottimo scende polinomialmente: perdita illimitata.
**Da verificare**: (1) che il confine ottimo del modello a blocchi coincida con quello della sparse mixture (indicazione
da Castro–Tánczos, arXiv:1702.07899, caso con supporto rinnovato); (2) dimostrazione rigorosa di ρ_SM; (3) letteratura:
Jin 2004 ("multiple looks"), test del massimo per blocchi.

## S2 — Potenza ottima dei livelli di una scala a degrado graduale con SNR ignoto (candidato, 4/12 notte)
Regime a basso SNR: un livello con soglia u e quota di potenza ρ(u) rende ~u·ρ(u); il ricevitore con SNR s decodifica i
livelli con u ≤ s: R(s) = ∫₀ˢ u ρ(u) du; immagine con D = R^{−γ} (γ misurato: ~0,7 a basso tasso, ~1,5 ad alto tasso;
immagini NASA 0,3–0,5 a basso tasso). Obiettivo: minimizzare E_s[D(R(s))] con ∫ρ = 1.
**Eulero–Lagrange**: γ f(s) R^{−γ−1} = λ/s² ⇒ R(s) = (γ s² f(s)/λ)^{1/(1+γ)} dove s² f(s) cresce (altrimenti vincolo di
monotonia attivo). Con SNR log-uniforme (f ∝ 1/s): **R(s) ∝ s^{1/(1+γ)}**, potenza ottima **ρ(u) ∝ u^{1/(1+γ) − 2}**, e
distorsione attesa con esponente **γ/(1+γ)** (contro γ se l'SNR fosse noto).
**Verifica numerica** (`017_ladder_power/variazionale.py`, problema convesso, 120 livelli su 3 decadi): pendenza log R/log s
0,665 / 0,494 / 0,409 contro 0,667 / 0,500 / 0,400 previsti per γ = 0,5 / 1 / 1,5.
**Da fare**: controllo di priorità (approccio broadcast di Shamai–Steiner, Ng–Gündüz–Goldsmith–Erkip per sorgenti
gaussiane; qui sorgente a legge di potenza e regime a basso SNR); dimostrazione (Hölder); confronto con la scala di PGD.
**Controllo di priorità S2: PARZIALMENTE NOTO.** Il nucleo variazionale è pubblicato: Tian, Steiner, Shamai, Diggavi
(Technion CCIT 665, https://ece.technion.ac.il/wp-content/uploads/2021/01/publication_665-1.pdf), eq. (43):
I(s) = (b f(s) s²/λ)^{1/(b+1)} con la condizione d/ds[f(s)s²] ≥ 0 — è esattamente la nostra forma generale con I→R, b→γ
(a basso SNR il vincolo ∫R'/u integrato per parti dà lo stesso funzionale ∫R/u²). Anche Ng–Gündüz–Goldsmith–Erkip
arXiv:0704.2659, eq. (21)–(25). Tutti per sorgente gaussiana. Non trovati: applicazione a sorgente a legge di potenza nel
regime a basso SNR, caso esplicito log-uniforme (R ∝ s^{1/(1+γ)}), esponente γ/(1+γ) come prezzo dell'SNR ignoto.
Da controllare ancora: Ng et al. arXiv:0705.3099 (costi di distorsione convessi generici). Da presentare come estensione
di Tian et al. eq. (43), citandola.
