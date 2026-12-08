# 004 — Il pilota può trasportare informazione? (U2)

**Ipotesi:** i 60 segni della firma del pilota (uno per periodo di 1 s) possono portare un messaggio codificato invece di un motivo fisso noto.
**Modello:** dopo l'aggancio la fase è nota; ogni chip è un BPSK con energia E_p/60; capacità per chip da BI-AWGN, approssimazione normale a lunghezza 60 (ε=1e-2). Formule: `MATHEMATICAL_DERIVATIONS/limits.py`.
**Risultato analitico:** vedi `calcolo.txt`. Profili 0 e −10: +0,07% e +0,6% (trascurabile). Profilo −20: +4,7%. Profilo profondo: il guadagno per passaggio, sommato su 8 passaggi, è il più alto (vedi tabella).
**Errore corretto:** una prima versione usava l'SNR già sommato sugli 8 passaggi; il conto giusto è per passaggio.
**Conflitto:** l'aggancio (singolo e congiunto) somma in modo coerente blocchi da 7,5 s usando la firma **nota**. Con firma sconosciuta servirebbe un aggancio non coerente o differenziale, che perde sensibilità proprio nei profili profondi dove il guadagno sarebbe utile.
**Decisione:** TEORICAMENTE PROMETTENTE solo per il profilo profondo e solo se si trova un compromesso (per esempio metà chip noti e metà dati). Da sperimentare in una iterazione successiva. Classe B.
