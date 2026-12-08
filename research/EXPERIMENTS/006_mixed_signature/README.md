# 006 — C003: firma del pilota mista (30 chip noti + 30 chip dati)

**Ipotesi (C003, iter. 4):** nel profilo profondo, usare metà dei 60 chip della firma del pilota per dati aumenta i bit utili
di ~17–19% con una perdita di aggancio di ~3 dB, accettabile a −27/−28 dB × 8 passaggi.

**Falsificazione prevista:** C003 è utile solo se batte il concorrente più semplice con la stessa perdita di aggancio.

## Revisione avversaria
1. **Che cosa sono gli 8 passaggi?** Nel banco (`bench/run.py`, `passes`) e nel README sono **registrazioni della stessa
   trasmissione**: la firma è identica in tutte. Allora i chip dati portano al massimo 30 bit in tutto (SNR sommato),
   non 30 per passaggio. Il conto dell'iterazione 4 (bit per passaggio × 8) vale solo per **trasmissioni distinte** con firme
   diverse; la "correzione" annotata nell'iter. 4 dipende quindi dal modello e va qualificata.
2. **Concorrente equo:** togliere la stessa energia (metà del pilota = 15% della potenza) dal pilota e darla al codice
   principale. Anche questo perde 3 dB di energia nota per l'aggancio, ma il codice principale (turbo lungo) lavora a un
   Eb/N0 più basso del codice corto da 30 chip.

## Risultato (`calcolo.py` → `calcolo.txt`, approssimazione normale BI-AWGN, ε = 1e-2)

| Variante | −27 dB | −28 dB |
|---|---|---|
| (a) C003, stessa trasmissione registrata 8 volte | +3,6% | +3,6% |
| (b) C003, 8 trasmissioni con firme diverse (limite superiore, senza CRC per passaggio) | +19,5% | +16,6% |
| (c) 15% della potenza al codice principale | **+21,4%** | **+21,4%** |

I chip dati di (b) costano Eb/N0 ≈ +3,2…+3,5 dB, mentre il codice principale lavora a ≤ +2,1 dB al limite di −28 dB.
(b) richiederebbe inoltre un CRC per passaggio (overhead non contato) e un protocollo con firme diverse per trasmissione.

## Decisione: **RESPINTA** (classe B → nessun contributo)
- Con il modello del progetto (registrazioni della stessa trasmissione) il guadagno è +3,6% al massimo.
- Con trasmissioni distinte, C003 è **dominata** da (c), che non cambia il protocollo.
- Resta aperta la domanda vera, comune a (b) e (c): **l'aggancio congiunto regge con il 15% di pilota a −27/−28 dB × 8?**
  Il profilo 7 (pilota 10%) era fallito nelle prove. Diventa l'ipotesi H7 (esperimento 007).

Classe di verifica: NUMERICALLY SUPPORTED (calcolo analitico con approssimazione normale; nessuna simulazione del modem).
