# Registro dei risultati matematici e delle congetture

| ID | Iter. | Enunciato | Ipotesi | Classe | Evidenza |
|---|---|---|---|---|---|
| V001 | 1 | Con rumore gaussiano indipendente la LLR congiunta di più osservazioni è la somma delle LLR | BPSK, AWGN indipendente, guadagni noti | **PROVEN** (Lean, 4/12) | `sympy/v001_v004.py`. Implica: nessun guadagno da "relazioni tra osservazioni" (U4) in quel modello |
| V002 | 1 | Con rumore correlato la LLR ottima è 2a·1ᵀΣ⁻¹y; con due rami di pari varianza e correlazione ρ l'SNR combinato è 2a²/(σ²(1+ρ)) | gaussiano, Σ nota | **PROVEN** (Lean, 4/12) | idem |
| V003 | 1 | CRB della frequenza di un tono con fase incognita su durata T: 6/((2π)²(E/N0)T²), indipendente dalla posizione della finestra | tono complesso, AWGN, ampiezza nota | **PROVEN** (Lean, 4/12, finestra centrata; a partire dalle espressioni di Fisher) | idem; con fase nota il limite è diverso (V003d) |
| V004 | 1 | A potenza fissa C(B)=B·log2(1+P/(N0B)) è crescente in B con limite P/(N0 ln2) | AWGN, ingresso gaussiano | **PROVEN** (Lean, 4/12: monotonia e limite) | idem (derivata positiva via g(x)=ln(1+x)−x/(1+x), g(0)=0, g′>0) |
| C001 | v4 | Modello χ² non centrale (12K gradi di libertà) per la rivelazione della ricerca globale | blocchi coerenti indipendenti, soglia P_FA=1e-3 | NUMERICALLY SUPPORTED | previsione 0,97/0,76/0,38 contro misure 4/5, 3/5, 0/5 a −29/−30/−31 dB |
| C002 | 1 | Guadagno massimo dai priori di sorgente ≈ 10·log10(1/H(bit|contesto)) | regime limitato in potenza | NUMERICALLY SUPPORTED (stima per eccesso) | `EXPERIMENTS/001_source_priors` |
| C003 | 4 | Nel profilo profondo, una firma con 30 chip noti e 30 di dati aumenta i bit utili di ~17–19% con perdita di aggancio ≈3 dB, accettabile a −27/−28 dB × 8 | modello BI-AWGN per chip, aggancio come C001 con metà energia | **REFUTED** (iter. 6) | Con registrazioni della stessa trasmissione ≤ +3,6%; con trasmissioni distinte dominata da "15% della potenza al codice principale" (+21,4%). `EXPERIMENTS/006_mixed_signature` |
