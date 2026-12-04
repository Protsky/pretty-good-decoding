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
