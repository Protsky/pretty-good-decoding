# Teoremi candidati legati a PGD (4 dicembre 2026, sera)

Elenco ragionato: per ogni candidato enunciato, perché conta per le agenzie, stato (Lean / numeri / dati), e una stima
onesta della novità (controllo di letteratura fatto solo dove indicato). Ordine: novità × utilità.

| # | Enunciato (forma breve) | Perché conta | Stato | Novità stimata |
|---|---|---|---|---|
| 1 | **C1 – dicotomia separato/congiunto**: con incognite private per registrazione/stazione la soglia d'aggancio scende come ~log K (0,3 dB per raddoppio); con incognite comuni come 1/√K (1,5 dB) | reti di piccole stazioni, più passaggi DSN, sonde in emergenza | Lean V008d (congiunto), V014+V015 (separato, con ipotesi sui momenti dichiarate); Monte Carlo fino a K=64; **dati 014: K=4, −4 dB: 0/12 contro 12/12** | meccanismo noto (collective detection, arraying), legge quantitativa e regola per le reti **non trovate** (controllo approfondito) |
| 1b | Corollario reti: senza riferimento comune (GPSDO / tempi noti) aggiungere stazioni quasi non aiuta l'aggancio; con riferimento comune ~6 dB a 16 stazioni | progetto di reti amatoriali/universitarie | previsione T1 scritta prima dei dati; esperimento 015 pronto | come 1 |
| 2 | **T3 – densità ottima della scala di profili**: efficienza della scala a passo D in forma chiusa η(D) = (1−e^{−βD})/(βD) (β = 0,213/dB dai dati) e passo ottimo D* = c/A che bilancia perdita di quantizzazione e prezzo delle firme (log J) | quanti profili deve avere un sistema a degrado graduale | formula chiusa verificata sulla tabella dell'iter. 8 (61,5% contro 63,2% a 5 dB); Lean V016 in corso | combinazione probabilmente nuova (quantizzazione della scala + prezzo della ricerca); da verificare |
| 3 | **C2 – pilota ottimo crescente con K**: p* = a√K/(a√K+b) | ripartire l'energia della sonda secondo quante volte la si ascolterà | Lean V009; verifica sui dati in corso (pilota 7/10/15% a K=8) | forma p*(K) non trovata; algebra elementare |
| 4 | **Tetto del guadagno di più passaggi per le immagini**: con aggancio separato il guadagno di K passaggi è limitato (V009d) e, con V014, solo logaritmico; serve aggancio congiunto per sfruttare i passaggi | spiega perché accumulare passaggi rende meno del previsto | catena V009d + V014 + V015 già in Lean (da enunciare come teorema unico) | probabilmente nuovo come enunciato di sistema |
| 5 | **Soglia certificata del "segno di vita"**: dalla catena V011–V012 una soglia C/N0 con probabilità d'errore garantita ≤ ε per un beacon con J messaggi | margini certificati per le modalità sicure | ingredienti in Lean (V011, V012, V010d); beacon misurato (6 bit a −35,5 dB al 50%, K=1) | il valore è la certificazione, non la matematica |
| 6 | **Bit nella firma**: ogni bit costa log 2 nell'esponente (V010d); firme casuali già al limite di Welch | beacon con stato invece dei toni | Lean V010d; Welch: noto | basso (Welch noto), utile come regola di progetto |
| 7 | **Dicotomia anche per la velocità del Doppler**: se la velocità del Doppler è privata per passaggio il prezzo della sua ricerca si paga per passaggio; comune (effemeridi) si paga una volta | eventi critici con dinamica | solo idea | da esplorare |
| 8 | H13: stima MMSE degli strati falliti non peggiora mai l'MSE atteso | qualità sotto soglia | idea | matematica nota; formalizzazione nuova |
| 9 | H14: trasmissione senza tasso fisso con arresto al CRC: energia attesa contro tasso fisso con SNR incerto | collegamenti senza bilancio noto | idea | in gran parte nota (codici rateless) |

## Lezioni finora
- Restringere la ricerca (tempi noti) vale poco: 0,5–0,8 dB (V013). Il guadagno grande viene dal **sommare prima di
  massimizzare** (C1).
- Per le immagini con pochi passaggi il limite è il codice dei dati (C2 sui numeri reali); il prezzo della ricerca domina
  nei messaggi brevi.
- Due risultati negativi registrati: H21 (ricerca del Doppler separabile, nessun guadagno di calcolo) e H26 (firme progettate:
  le casuali sono già al limite di Welch).

## T4 — lunghezza di pareggio dei messaggi brevi (dai dati del beacon, 4/12 sera)
**Congettura**: con M celle di ricerca e probabilità d'errore ε, l'energia totale per consegnare B bit nella firma è
E(B) ≈ E₁·(B + B_be), con **B_be = log₂(M/ε)** (≈ 25 bit con tempi noti, ≈ 32 senza). "Farsi trovare costa quanto
trasmettere B_be bit." Conseguenze: sotto ~25 bit il messaggio paga soprattutto la ricerca; un beacon a 2 bit (toni)
potrebbe portare 32 bit per soli +3,2 dB di energia totale ((32+25,4)/(2+25,4)).
**Evidenze**: Monte Carlo del modello B (`014_search_price/t4_lunghezza.py`, soglia 90%, K=1): da 1 a 12 bit E_b/N0 scende di
9,67 dB contro 9,27 previsti da 10·log10(1+B_be/B); scarto residuo ≤ 0,4 dB. Nel regime a pochi blocchi il limite d'unione
(V012d/V013) dà λ* ≈ 4L/n, quindi energia n·λ* ≈ 4·ln2·(B + log₂(2M/ε)): la legge è lineare esattamente lì.
**Da fare**: Lean (V019), misura con il beacon a B = 1, 2, 6, 12 bit, controllo di letteratura (overhead di sincronismo
"equivalente in bit" nei pacchetti corti).
**Controllo di priorità T4 (4/12 sera): GIÀ NOTO nella sostanza.** Chandar, Tchamkerten, Tse, *Asynchronous Capacity per
Unit Cost*, IEEE Trans. IT 2013 (https://ar5iv.arxiv.org/html/1007.4872): l'asincronismo moltiplica il costo per bit per
(1+β), β = log A / B; cioè energia ∝ B + log₂ A. Nostro resta solo: termine log(1/ε) a blocco finito con M celle
tempo×frequenza non coerenti, calibrazione (25–32 bit), applicazione al beacon delle sonde (DS1 a 2 bit → 32 bit per ~3 dB).
T3: perdita di granularità della modulazione adattiva nota (Goldsmith–Chua; Gjendemsjø et al.,
https://ar5iv.arxiv.org/html/0707.2527); η(D) elementare; nuovo solo l'accoppiamento con il prezzo di ricerca ∝ log J.

## C1g — le registrazioni pagano solo l'incertezza privata (modello, `014_search_price/c1g.py`)
Con incertezza comune Mc (cercata sulla somma) e privata Mp (massimo per registrazione prima di sommare), pilota 100%,
soglia 50%: guadagno da K=1 a K=64 = 8,1 dB (Mp=2), 4,5 dB (Mp=100), 3,1 dB (Mp=2·10⁴), quasi indipendente da Mc
(1e3 contro 1e6: ≤ 0,1 dB). **Congettura**: il guadagno di K registrazioni è fissato dalla parte privata dell'incertezza;
la parte comune costa una volta sola (log Mc) e non limita la crescita. Generalizza C1 (A: tutto privato; B: tutto comune).
Regola di progetto: per sfruttare più passaggi o stazioni bisogna rendere comune (o nota) l'incertezza che varia fra le
registrazioni, non ridurre quella comune. Da fare: forma chiusa del guadagno in funzione di log Mp, Lean, controllo di priorità.

## CORREZIONE a C1/C1g (4/12 sera): il regime "log K" è transitorio, non asintotico
Obiezione dell'agente di controllo (analogia con la *small-signal suppression* / *collapsing loss* radar), verificata con un
calcolo semi-analitico (`014_search_price/asintoto.py`: momenti per registrazione da 2·10⁵ campioni, somma normale, J=18):
pendenza della soglia per raddoppio di K del ricevitore separato:
| Mp | K ≤ 4096 | K = 4^8 (65 536) |
|---|---|---|
| 1 | 1,5 dB (√K) | — |
| 10 | 1,0 → 1,5 dB | ~2 (instabile) |
| 10³ | ~0,5 dB | ~1,6 |
| 10⁶ | ~0,33 dB | ~1,0 |
(l'ultimo punto, K=4^10, è numericamente instabile e non va letto). **Enunciato corretto**: per K ≪ K_c(Mp) il separato
guadagna ~logaritmicamente; oltre K_c torna √K con una perdita costante che cresce con Mp. Per i valori del progetto
(Mp ~ 10⁴–10⁶, K ≤ migliaia) il regime logaritmico copre tutto l'intervallo pratico. Il limite inferiore Lean V014/V020b
(−log K) resta vero ma non è stretto asintoticamente. Prossimo: stimare K_c(Mp) in forma chiusa.
**Controllo di priorità C1g**: PARZIALMENTE NOTO (ricerche semi-coerenti a parametri comuni, Prix & Shaltev
arXiv:1201.4321; SUM-CUSUM contro GLR congiunto, arXiv:1410.3815; collapsing loss radar). Nuova la regola unificata
comune/privato con le cifre.
**V021 (crossover)**: regime a piccolo segnale del separato: vantaggio per registrazione ≥ δ/Mp (spostamento di una cella,
P(cella = massimo) = 1/Mp, verificato 0,0994/0,1 e 0,0014/0,001) ⇒ legge √K con perdita ∝ Mp; punto di passaggio
**K_c ∝ Mp²** (finestra [(A/λ₁)², (2A/λ₁)²]). Numeri: Mp=10 → K_c ∈ [104, 417], dove la pendenza osservata passa da ~1,0 a
1,5 dB per raddoppio; Mp=10³ → ~10⁵–10⁶; Mp=10⁶ → ~10¹¹ (fuori da ogni uso pratico). Avvertenza: con le costanti stimate
la condizione di validità della finestra non è soddisfatta; il teorema è una guida d'ordine di grandezza confermata dai numeri.
**Enunciato C1 finale**: il ricevitore separato guadagna ~0,3–0,5 dB per raddoppio di K finché K ≲ Mp², poi 1,5 dB con una
perdita ∝ Mp; quello congiunto 1,5 dB da subito.
