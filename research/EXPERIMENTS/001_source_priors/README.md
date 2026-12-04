# 001 — Priori di sorgente per il decoder di canale (U3)

**Ipotesi:** il modello probabilistico del codec d'immagine fornisce priori non uniformi sui bit d'informazione del turbo, utili in decodifica.
**Matematica:** il guadagno massimo è limitato dalla ridondanza residua R = 1 − H(bit | passato) del flusso compresso; in regime limitato in potenza il guadagno in energia vale ≈ 10·log10(1/H).
**Esperimento:** 24 immagini, flusso a 10 182 B; entropia di ordine 0 e condizionata a 8 bit di contesto (stima per eccesso della ridondanza per campioni finiti).
**Risultato:** H0 = 0,99938 bit/bit; H(·|8) = 0,992 (min 0,859 su un'immagine con flusso molto regolare). Guadagno massimo ≈ 0,035 dB.
**Decisione:** RESPINTA. Classe A (atteso: un buon codificatore entropico produce bit quasi i.i.d. uniformi).
