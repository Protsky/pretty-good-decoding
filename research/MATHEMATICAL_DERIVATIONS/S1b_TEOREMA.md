# S1b — Stato del candidato teorema (separato dalle dimostrazioni algebriche V025)

Documento di lavoro: distingue ciò che è **dimostrato**, ciò che è **verificato numericamente** e ciò che è **congetturato**.
Le dimostrazioni algebriche (V025-ALG) non dipendono dalla catena probabilistica (V025-PROB): una correzione a quest'ultima
non le tocca.

## 1. Modello
- Parametri: M ≥ 2 celle per blocco, K blocchi, ampiezza μ > 0. Regime asintotico: M → ∞, K = ⌊M^α⌋, α ∈ (0, 2) fisso,
  μ = √(2ρ ln M) con ρ fisso.
- H0: X_{k,c} iid N(0,1), k = 1..K, c = 1..M.
- H1: per ogni blocco k una posizione C_k uniforme su {1..M}, indipendente fra blocchi e dal rumore;
  X_{k,c} = μ·1{c = C_k} + Z_{k,c}, Z iid N(0,1).
- Statistica in esame: T_SM = Σ_k max_c X_{k,c} (somma dei massimi per blocco; coincide con il *maximum test* di
  Addario-Berry, Broutin, Devroye, Lugosi 2010 sulla classe dei trasversali).
- Criterio: P_H0(errore) + P_H1(errore) → 0 (rivelazione riuscita) oppure → 1 (fallita), con soglia scelta al meglio.

## 2. Enunciati
**(A) Soglia del test somma-dei-massimi — CONGETTURA (V025-PROB in corso, non dimostrata).**
Per 0 < α < 2: il test riesce se ρ > ρ_SM(α) := (1 − √(α/2))² e fallisce se ρ < ρ_SM(α).

**(B) Confine ottimo — da verificare in letteratura.** Ipotesi di lavoro: coincide con il confine della *sparse mixture*
(Ingster 1997; Donoho–Jin 2004) con n = KM osservazioni e frazione ε = 1/M, cioè β = 1/(1+α); in unità di 2 ln M:
ρ_opt(α) = (√(1+α) − √α)² per α ≤ 1/3; (1−α)/2 per 1/3 ≤ α ≤ 1; 0 (scala polinomiale) per α > 1.
Punto aperto: l'equivalenza fra il modello a blocchi (esattamente un segnale per blocco) e la mistura di Bernoulli.

**(C) Confronto — algebra, V025-ALG.**
(C1) per 1/3 ≤ α ≤ 1: ρ_SM(α) − (1−α)/2 = (√α − 1/√2)² ≥ 0, uguaglianza sse α = 1/2;
(C2) tangenza in α = 1/2 (stesso valore 1/4 e stessa derivata −1/2);
(C3) per 0 < α ≤ 1/3: ρ_SM(α) > (√(1+α) − √α)²;
(C4) per 1 < α < 2: ρ_SM(α) > 0 = ρ_opt(α).

## 3. Evidenza numerica (non è una dimostrazione del limite)
`EXPERIMENTS/014_search_price/s1b_fase.py`: momenti esatti per blocco, somma su K con approssimazione normale. Rapporto
μ/√(2 ln M) alla soglia del 75%: α = 0,5 → 0,541 / 0,528 / 0,522 per M = 10³ / 10⁵ / 10⁷ (previsto 0,500); α = 1 →
0,328 / 0,316 / 0,311 (previsto 0,293). Convergenza lenta, compatibile con correzioni O(ln ln M / ln M).

## 4. Perché massimo e somma sono ottimi in un solo punto (spiegazione euristica, da rendere rigorosa)
Nel regime centrale (1/2 < β < 3/4 nella notazione di Donoho–Jin) il test ottimo (Higher Criticism / rapporto di
verosimiglianza) trae informazione dalle osservazioni vicine al livello **2μ**: sotto H1 il secondo momento del rapporto
di verosimiglianza è dominato dalle celle col segnale che superano ~2μ (spostamento esponenziale della media gaussiana).
La somma dei massimi invece "guarda" ogni blocco solo al livello del suo massimo tipico, **√(2 ln M)**. I due livelli
coincidono quando 2μ = √(2 ln M), cioè ρ = 1/4, e sul confine ottimo ρ_opt = (1−α)/2 = 1/4 ⇔ **α = 1/2**.
Altrove il massimo legge il blocco al livello sbagliato: troppo alto (α < 1/2, butta via eccedenze utili) o troppo basso
(α > 1/2, il massimo del rumore copre il segnale). La perdita (√α − 1/√2)² misura lo scarto fra i due livelli.
Se questa lettura regge, il risultato ha una forma generale: *un test che legge ogni blocco a un livello fisso è ottimo
esattamente dove quel livello coincide con il livello informativo del rapporto di verosimiglianza*.

## 5. Criteri per dichiararlo una scoperta (concordati con l'utente)
Teorema con modello esplicito, ipotesi di indipendenza e distribuzione, regime asintotico dichiarato, dimostrazione
della soglia (A) in entrambe le direzioni, confronto con il confine minimax (B) nello stesso modello, dimostrazione
rigorosa dei regimi subottimali, nessuna ipotesi nascosta nella notazione asintotica. Più il controllo bibliografico
(Jin 2004 in particolare).

## 6. Controllo di priorità mirato (4/12 notte)
- (1) Confine ottimo del modello a blocchi: PARZIALMENTE NOTO, molto probabile. Jin 2004 ("multiple looks") ha esattamente
  questo modello (un pixel attivo per fotogramma, posizione casuale) e dà la frontiera esplicita, raggiunta da HC; tre lavori
  lo citano come derivazione indipendente della frontiera di Ingster (Walther arXiv:1111.0328; Donoho–Jin arXiv:1410.4743;
  arXiv:2104.02507). Testo completo di Jin 2004 NON letto (Project Euclid chiede una verifica anti-robot).
- (2) Frontiera esatta della somma dei massimi di blocco: NON TROVATA. Nota invece quella del massimo globale (Tippett):
  ρ_Max = (1 − √(1−β))², ottima per β ≥ 3/4 (Donoho–Jin arXiv:math/0410072; Li–Fithian arXiv:2006.12489).
- (3) Ottimalità in un solo punto per tangenza: NON TROVATA.
- **Precisazione da riportare**: il massimo globale sulle KM coordinate ha frontiera (√(1+α) − √α)², ottima per α ≤ 1/3;
  lì batte la somma dei massimi. I due test si scambiano fra α ≈ 0,4 (globale 0,303 contro somma 0,306) e α = 0,5
  (globale 0,268 contro somma 0,250 = ottimo). La somma dei massimi NON è un miglioramento uniforme.
- Rischio principale: che Jin 2004 contenga già una statistica fotogramma per fotogramma. Va letto (Project Euclid, accesso
  libero, da browser con verifica umana; oppure tesi di dottorato di Jin, Stanford 2003).

## 7. S1c — famiglia a temperatura e collegamento con il Random Energy Model (congettura, 4/12 notte)
Statistica per blocco S_θ = (1/θ)·log Σ_j e^{θX_j}. Per M gaussiane iid, log Σ_j e^{θX_j} è l'energia libera del
**Random Energy Model** di Derrida, con transizione di "congelamento" a θ_c = √(2 ln M): per θ > θ_c S_θ ≈ max (fase
congelata, test S1b); la statistica di Jin 2004 è θ = μ = √(2ρ ln M) < θ_c (fase ad alta temperatura). Nel regime critico
la correzione LogSumExp − max vale ~ (ln M)/θ, dello stesso ordine di max ≈ √(2 ln M): massimo e verosimiglianza sono
statistiche asintoticamente diverse. **Congettura S1c**: la frontiera di rivelazione ρ(α; c), c = θ/√(2 ln M), è costante
per c ≥ 1 (uguale a ρ_SM) e il gap (√α − 1/√2)² è il prezzo della fase congelata rispetto alla temperatura θ = μ.
Numeri (M = 1e4, `014_search_price/s1c_temperatura.py`, 3000 blocchi per momento): α=0,75: massimo 0,197, migliore 0,169
(c=0,5) → gap 0,028 contro 0,025 previsto; α=0,5: massimo 0,292, θ=μ 0,270 → scarto 0,022 dove la teoria prevede 0
(effetto di dimensione finita); temperature troppo alte (c=0,25) peggiorano molto (0,418 a α=0,5).
Da fare: derivazione analitica di ρ(α; c) usando i risultati sulle fluttuazioni dell'energia libera del REM (es. Bovier,
Kurkova, Löwe 2002), verifica con M più grande, confronto con il testo di Jin 2004.

### 7.1 Derivazione (euristica, negli esponenti di M) del ramo ad alta temperatura
Con θ = c·√(2 ln M), μ = √(2ρ ln M), K = M^α, c ≤ 1/√2 (fluttuazioni gaussiane della funzione di partizione):
- funzione di partizione del blocco Z_θ ≈ M·e^{θ²/2}; fluttuazione relativa di log Z: ≈ √((e^{θ²}−1)/M) ≈ M^{c² − 1/2};
- incremento medio dovuto al segnale: E[log(1 + e^{θ(μ+Z₀)}/Z_θ)] ≈ e^{θμ}/M = M^{2c√ρ − 1};
- rivelazione se K·incremento ≳ √K·fluttuazione ⇔ α + 2c√ρ − 1 ≥ α/2 + c² − 1/2 ⇔ **√ρ ≥ c/2 + (1−α)/(4c)**;
- minimo su c in **c* = √((1−α)/2)** ⇒ θ* = μ (la statistica di Jin) e ρ = (1−α)/2: il confine ottimo della fascia centrale.
Nella fase congelata (c ≥ 1) S_θ ≈ massimo e la frontiera è ρ_SM = (1−√(α/2))². **Lettura**: il gap del test somma-dei-
massimi è il prezzo di lavorare nella fase congelata del REM invece che alla temperatura θ = μ. (A M = 1e4 gli effetti di
dimensione finita sono dello stesso ordine dei gap: i numeri di §7 non bastano a verificare questi esponenti.)
Da fare: (i) ramo intermedio 1/√2 < c < 1 (fluttuazioni dominate dagli estremi); (ii) rigore; (iii) priorità del collegamento
REM ↔ frontiere di test.

## 8. Ridimensionamento (4/12 sera tardi): S1b è con buona probabilità un corollario dei test a soglia fissa
Test di superamento a soglia τ·√(2 ln M) sulle KM celle: conteggio del rumore ~ M^{1+α−τ²} (fluttuazione M^{(1+α−τ²)/2}),
conteggio del segnale ~ M^{α−(τ−√ρ)²}. Rivelazione se α − (τ−√ρ)² ≥ (1+α−τ²)/2, cioè
  **√ρ ≥ f(τ) := τ − √((α − 1 + τ²)/2)**   (valida per τ² ≤ 1+α).
- τ = 1 (livello del massimo di blocco): f(1) = 1 − √(α/2) ⇒ **ρ_SM esattamente**: la somma dei massimi di blocco si comporta
  come un test a soglia fissa al livello del massimo di blocco.
- min su τ: τ* = √(2(1−α)) = 2√ρ_opt (il livello 2μ) e ρ = (1−α)/2; valido se τ* ≤ √(1+α) ⇔ α ≥ 1/3 (confine fra i regimi).
- Gap e tangenza: f(1)² − f(τ*)² = (√α − 1/√2)², nullo dove τ* = 1 ⇔ α = 1/2.
**Lettura**: è il meccanismo classico di Donoho–Jin (un test a soglia fissa è ottimo solo dove la soglia ottima coincide con
la sua; da qui la Higher Criticism, che adatta la soglia). S1b ne è con buona probabilità un corollario, una volta
identificato "massimo per blocco ≈ soglia al livello √(2 ln M)" (in unità di Donoho–Jin s = 1/(1+α), che varia con α).
Nuovo resta solo: forma esplicita per il modello a blocchi, identità del gap, lettura come ricevitore. **Novità matematica
debole**; non va presentato come scoperta. Il collegamento con il REM (S1c) è in controllo di priorità.

## 9. Controllo di priorità S1c (REM): PARZIALMENTE NOTO
- Il dizionario "rapporto di verosimiglianza = funzione di partizione del REM, soglia di rivelazione = transizione di
  condensazione, troncamento di Ingster = troncamento di Bovier" è pubblicato: Narang, Perkins, Wee, *Optimal Detection of
  Planted Stars via a Random Energy Model*, arXiv:2602.15585 (2026) (grafi); paradigma analogo per tensori con spike:
  Chen, Handschy, Lerman, arXiv:1809.06790. Da citare come precedenti diretti.
- Non trovati: la famiglia di test S_θ indicizzata dalla temperatura nel modello a blocchi K = M^α; la frontiera
  √ρ ≥ c/2 + (1−α)/(4c) con ottimo in θ* = μ; la lettura del massimo come "prezzo della fase congelata".
- Con §8 (test a soglia fissa) il quadro è: il contenuto nuovo di S1/S1b/S1c è una formulazione unificata e alcune formule
  esplicite per il modello a blocchi, non un meccanismo nuovo. Valutazione: materiale per una nota tecnica onesta, non una
  scoperta matematica.
