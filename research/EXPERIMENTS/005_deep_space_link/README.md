# 005 — Bilancio di collegamento per lo spazio profondo e posizione di PGD

**Domanda:** dove si colloca PGD in collegamenti realistici con sonde?
**Modello:** C/N0 = P + Gt − FSPL + Gr − k − 10log10(Tsys) − perdite. Parametri pubblici di New Horizons: TWTA 12 W, antenna 2,1 m, X-band 8,4 GHz, DSN 70 m ([ARRL](https://www.arrl.org/news/new-horizons-phones-home), [JHU](https://engineering.jhu.edu/magazine-archive/2016/01/data-downlink)); Tsys ~15 K a 30° di elevazione per il 70 m a 8420 MHz ([NASA NTRS 19890018534](https://ntrs.nasa.gov/api/citations/19890018534/downloads/19890018534.pdf)); qui 20 K e 3 dB di perdite complessive (ipotesi mie, prudenti). Efficienze d'antenna 0,55/0,60 (ipotesi).
**Validazione del modello:** Pluto 32 AU → 35,2 dB-Hz → 1,6–2,6 kbit/s con Eb/N0 richiesto 3–1 dB; dichiarato 1–4 kbit/s. Coerente.
**Risultati:** `calcolo.txt`.
1. Con antenna ad alto guadagno PGD (banda fissa 2,25 kHz) è limitato dalla banda: 0–2% della capacità a Marte/Giove. Non è un modem per collegamenti ad alto rate.
2. A Pluto (SNR +1,2 dB in 2500 Hz) PGD mono trasporta 1592 b/s = 33% del limite di Shannon, contro ~55% stimato per un collegamento turbo con 1 dB di Eb/N0.
3. Nicchia credibile: collegamenti a basso guadagno o di emergenza (C/N0 ≈ 10–25 dB-Hz). Lì l'ipotesi chiave dell'aggancio congiunto (frequenza comune tra passaggi) è realistica: oscillatori di bordo ultra-stabili e Doppler previsto. Ma la scala dei profili è troppo rada: a Marte con antenna a basso guadagno (−14,4 dB) PGD usa il profilo −20 e rende il 14% del limite.
**Classificazione:** NUMERICALLY SUPPORTED (modello validato su un caso reale; parametri in parte ipotizzati).
**Nuova ipotesi generata:** H6 — una scala di profili fitta (passo 2,5 dB) o un tasso adattivo recupera gran parte del divario dovuto alla granularità (fino a ~5 dB nel caso peggiore).
**Limiti:** perdite, puntamento, meteo, rumore di fase non modellati in dettaglio; PGD è stato provato solo in banda audio, non su una catena RF spaziale.
