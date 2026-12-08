# 015 — Rete di stazioni (H17): oscillatori propri contro riferimento comune

**Domanda.** N stazioni piccole ascoltano la stessa trasmissione (profilo profondo `pgd_next`, pilota 30%). Aggiungere stazioni
aiuta l'aggancio? Dipende dal fatto che le incognite siano private (ogni stazione ha oscillatore e orologio propri) o comuni
(riferimento GPS: stesso ppm, scarti di frequenza relativi e istanti noti)?

**Previsione (modello T1, `MATHEMATICAL_DERIVATIONS/T1_prezzo_della_ricerca.md`).** Con incognite private e ricevitore
separato la soglia migliora solo ~0,3 dB per raddoppio di N (logaritmico); con incognite comuni e ricevitore congiunto
~1,5–2 dB per raddoppio (√N). Con riferimento comune ma ricevitore separato ci si aspetta circa come il caso privato
(il guadagno viene dal ricevitore congiunto, reso possibile dal riferimento comune).

**Bracci** (`ARM`):
- `priv_sep`: frequenza 14 + U(−20,20) Hz, ppm U(−30,30), ritardo proprio per stazione; aggancio per stazione e somma delle
  metriche per profilo (come `eqlong.vote`). Successo: profilo giusto e frequenza di ogni stazione entro 0,3 Hz in almeno metà.
- `com_sep`: ppm 20 per tutti, frequenza 14 − 1,3·k, istanti noti; stessi segnali di `com_joint`, ricevitore separato.
- `com_joint`: stessi segnali, `014_search_price/jacq.joint_known`. Successo: profilo giusto e frequenza comune entro 0,3 Hz.

**Griglia.** N ∈ {2,4,8}; SNR per stazione = 10·log10(7,5e-4/(0,3·√N)) + o, o ∈ {0,−2,−4,−6} dB; 12 semi (7000+s).
Prova surrogata (solo aggancio, H22).

**Lancio** (coda GPU in ordine d'arrivo; rispettare il tetto di 12 processi):
```
set PGD_GPU_WAIT=1
set ARM=com_joint & C:\Users\donat\Desktop\pretty-good-decoding\.venv\Scripts\python.exe C:\Users\donat\Desktop\pretty-good-decoding\research\BENCHMARKS\bench\lancia.py C:\Users\donat\Desktop\pretty-good-decoding\research\EXPERIMENTS\015_station_network\run_net.py C:\Users\donat\Desktop\pretty-good-decoding\research\PRODUCT\pgd_next C:\Users\donat\Desktop\pretty-good-decoding\research\EXPERIMENTS\015_station_network\res_com_joint.jsonl 1g
```
(idem con `ARM=com_sep` → `res_com_sep.jsonl` e `ARM=priv_sep` → `res_priv_sep.jsonl`).

**Prova di funzionamento** (N=2, o=0, seme 7000): `com_joint` profilo 6, frequenza 14,005 Hz, ok (14,6 s);
`priv_sep` profilo 6, frequenze di entrambe le stazioni giuste, ok (28,8 s).

## Previsione T1 calcolata prima dei dati (`previsione.py`)
| N | separato (o) | congiunto (o) |
|---|---|---|
| 2 | −4,3 | −6,6 |
| 4 | −3,2 | −7,2 |
| 8 | −2,0 | −7,6 |
| 16 | −0,9 | −7,9 |
Griglia allargata a o ∈ {0, −2, −4, −6, −8, −10} perché con la griglia iniziale il congiunto sarebbe stato 12/12 ovunque.
