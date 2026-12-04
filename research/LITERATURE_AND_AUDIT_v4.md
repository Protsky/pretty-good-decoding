# CIRRUS v4 — Audit, letteratura, roadmap e architettura

*Documento di ricerca. Nessuna modifica alla v3 è stata fatta per produrlo. I calcoli citati sono riproducibili con `v4_research/limits.py`.*

**Legenda delle fonti delle affermazioni**
- **[M]** misurato su CIRRUS (simulazione, salvo dove detto), con il numero di prove indicato.
- **[P]** risultato pubblicato e verificato (riferimento in §B).
- **[S]** standard o rapporto tecnico.
- **[D]** mia deduzione teorica o stima, da verificare sperimentalmente.

**Convenzioni**
- **SNR** = potenza media del segnale / potenza del rumore in **2500 Hz**, come in v3 e SSTVAE.
- **Eb/N0** = energia per **bit utile di payload** (CRC escluso, salvo dove detto) / densità di rumore. Vale Eb/N0 = SNR·2500·T/k, con T = 59,7 s e k = bit utili.
- **dof** = gradi di libertà reali: M = 2·256·480 = 245 760 per trama.

---

## 0. Sintesi in una pagina

**Dove siamo [M+D].** In modalità mono, a soglia misurata, la v3 sta tra **1,6 e 2,6 dB** sopra il limite a lunghezza finita per canale binario (approssimazione normale di Polyanskiy–Poor–Verdú).

| Profilo mono | Byte utili | Eb/N0 utile | Limite a lunghezza finita (BI-AWGN, ε=1e-2) | Divario |
|---|---|---|---|---|
| −20 dB | 133 | +1,47 dB | −1,09 dB | 2,56 dB |
| −10 dB | 1524 | +0,88 dB | −1,30 dB | 2,18 dB |
| −5 dB | 4509 | +1,17 dB | −1,09 dB | 2,26 dB |
| 0 dB | 11 940 | +1,94 dB | −0,36 dB | 2,30 dB |
| +5 dB | 26 172 | +3,53 dB | +1,90 dB | 1,63 dB |

**Scomposizione del divario [D, da costanti del codice + misure turbo]:**
- **Prefisso ciclico:** 0,39 dB (24/280 dell'energia).
- **Pilota:** 0,27 dB (6%) o 0,46 dB (10%); 1,55 dB nel profilo profondo (30%).
- **Codice:** circa 1,0–1,3 dB. Turbo misurato con k=896 e tasso 1/30 a circa +0,2 dB contro −1,05 dB del limite. Una parte viene dalla ripetizione di un codice 1/6, che non può scendere sotto il proprio limite di −1,08 dB.
- **Costellazione binaria:** a +5 dB il limite BI-AWGN (+1,90 dB) è 0,94 dB sopra quello gaussiano (+0,96 dB).

**Conseguenza [D].** Il guadagno ottenibile senza cambiare il problema è circa **1,5–2 dB**: circa **+40–60% di byte** a basso SNR (regime limitato in potenza, byte ∝ Eb/N0 lineare) e **+20–35%** ad alto SNR. Non esistono guadagni di 10 volte sul canale. Guadagni grandi restano solo fuori dal canale: tempo, potenza, antenna, oppure informazione già presente al ricevitore. Questa ultima strada è già stata provata e **scartata**, se la sonda non conserva il riferimento.

**Risposte alle cinque domande prioritarie**

| # | Domanda | Risposta breve | Base |
|---|---|---|---|
| 1 | Soglia di aggancio senza alzare il pilota? | **Sì**, se i passaggi condividono incognite (stesso oscillatore, calendario noto). Il modello prevede rivelazione certa a −33 dB con 4 passaggi congiunti, contro 0,38 a −31 dB per passaggio singolo. Da un singolo passaggio: solo 0,5–1 dB, con priori di frequenza/tempo. | [D] modello χ² validato da [M] |
| 2 | Combinare in modo morbido invece di votare? | **Già fatto in v3**: le LLR dei passaggi si sommano prima del turbo. Il "voto" riguarda solo il profilo. Margini residui: pesi per passaggio più accurati; ridondanza incrementale invece della ripetizione, ≤ 0,5 dB [D]. | [M] codice |
| 3 | Da 2250 a 1200 Hz senza perdere a basso SNR? | **Sì a basso SNR, no ad alto.** A potenza fissa la capacità cala dello 0,5% a −20 dB, del 4% a −10, del 20% a 0 e del 34% a +10. Proposta: larghezza di banda per profilo. | [D] Shannon |
| 4 | Codifica progressiva e UEP migliorano la qualità a pari energia? | **Parzialmente già presente** (strati + SIC = UEP). Il guadagno atteso è nel **riparto ottimo** delle potenze per una distribuzione di SNR (Tian et al. 2008), oggi euristico. Effetto quantitativo ignoto: va misurato. | [P]+[D] |
| 5 | Si arriva ai limiti a lunghezza finita? | **Non del tutto.** Divario realistico recuperabile: ~1 dB (codice + prefisso + costellazione). Il resto (pilota, acquisizione, CRC, fading) è costo strutturale. | [D] |

---

## A. Audit tecnico della v3 reale

Ispezione del codice in `cirrus/v3/` (2705 righe Python). I numeri di riga sono quelli attuali.

### A.1 Architettura effettiva (diversa in alcuni punti dalla specifica)

| Componente | File | Fatto verificato |
|---|---|---|
| Parametri fisici | `modem.py:5` | FS 12 kHz; banda base FB=2250 Hz; N=256, CP=24, NS=480 simboli (59,7 s); roll-off RRC 6%; M=245 760 dof reali |
| Modulazione | `modem.py` `daft/idaft` | DAFT con c1=1/(2N): ogni "sottoportante" è un chirp che percorre tutta la banda (caso particolare AFDM) |
| Pilota | `modem2.py:11` | Sovrapposto: 6% (profili ≥ −10), 10% (−15, −20), 30% (profondo). Periodo 8 simboli, firma di 60 segni che codifica il profilo |
| Strati | `modem2.py:6` | Soglie relative OFF=(−12,−8,−4,0,+6) dB, quote SHARE=(.06,.10,.16,.66,.02): **euristiche**, non ottimizzate |
| Codice | `turbo.py` | Turbo PCCC 16 stati, polinomi CCSDS (fb 10011; 11011, 10101, 11111), tasso 1/6 + 4 bit di coda; interleaver S-random (CCSDS no); log-MAP esatto, ≤24 iterazioni, arresto su CRC |
| Adattamento di tasso | `modem.py:64` | `np.resize(c,M)`: **ripetizione ciclica** del codice 1/6 fino a M dof (nessuna ridondanza nuova) |
| Mappatura | `modem.py:64` | BPSK indipendente su I e Q (= QPSK Gray), interleaving casuale su tutta la trama |
| LLR | `modem.py:224` | Gaussiana: interferenza degli strati non decodificati trattata come rumore |
| Passaggi multipli | `modem.py:221-224`, `eqlong.py:88-91` | **Somma delle LLR** di tutti i passaggi prima del decoder, pesate con la varianza stimata per passaggio. È combinazione a massimo rapporto, non un voto |
| Voto | `eqlong.py` `vote` | Solo per scegliere il **profilo** comune (somma delle metriche di aggancio) |
| Aggancio | `modem.py:113`, `eqlong.py:coherent`, `gacq.py` | Grezzo (1 s coerente + piegatura), poi ML coerente su 60 s, poi lista con CRC, poi globale a 6 blocchi coerenti × 11 ppm × 13 profili |
| Canale | `modem.py:chan` | Stima a finestra gaussiana scelta per validazione incrociata; equalizzatore lungo fino a 576 tap (256 ms) |
| Buchi | `gaps.py` | Viterbi sul percorso temporale del pilota + cancellature + raffinamento guidato dagli strati |
| Sorgente | `source.py`, `alf.py` | Wavelet 9/7 su 256×256 4:4:4, bitplane con miscela logistica di 4 contesti, centroidi, filtro finale per classi |
| Video | `vid3.py` | DCT temporale su 32 fotogrammi; 16 componenti a 64×64 su una tela 256×256 |

### A.2 Debolezze matematiche

1. **Ripetizione al posto della codifica a basso tasso** (`modem.py:64`). Un codice 1/6 ripetuto ha soglia ≥ del suo limite a tasso 1/6 (−1,08 dB BI-AWGN), mentre a tasso 1/30–1/270 il limite è −1,45/−1,58 dB [D].
   *Perdita strutturale stimata: 0,4–0,5 dB nei profili a basso SNR.*
2. **Quote degli strati euristiche** (`OFF`, `SHARE`). Nessuna ottimizzazione rispetto a una distribuzione di SNR. Nessuna garanzia di ottimalità neppure locale [D].
3. **LLR con interferenza gaussiana.** Corretto in media; per strati BPSK sovrapposti la distribuzione reale non è gaussiana. Effetto probabilmente piccolo a basso SNR [D].
4. **Costellazione solo binaria per dof.** Ad alto SNR spreca circa 0,9 dB a +5 dB [D, calcolo].
5. **Prefisso ciclico fisso di 24 campioni (10,7 ms)**, dimensionato per HF con eco multipla. Su AWGN, o con l'equalizzatore lungo attivo, gran parte è energia sprecata: 0,39 dB [D].
6. **Pilota costante nel tempo.** Il costo è pagato anche dopo l'aggancio [D]. Il riuso decisionale (strati noti come riferimento) c'è già per il canale, ma non riduce la potenza trasmessa.
7. **Soglia di falso aggancio non controllata analiticamente.** La protezione finale è il CRC: 32 bit per strato, quindi accettazione errata ≈ 2⁻³² per tentativo. Con molte ipotesi in lista il rischio cresce linearmente: **va contato** [D].
8. **Fading:** nessuna diversità esplicita oltre all'interleaving su 60 s. Margine misurato necessario: circa 2 dB [M, 10 prove].

### A.3 Colli di bottiglia ingegneristici

- **Decodifica profonda:** 144–168 s per 8 passaggi [M].
  - Ricerca globale: circa 5,5 s per passaggio con 8 thread.
  - Stima del canale: convoluzioni, già portate in frequenza.
  - Tentativi in lista multipli.
- **IQ con perdite USB:** circa 4 minuti [M]. **Bug aperto:** il rivelatore rapido di salti scatta anche senza perdite, per la deriva di clock. La soglia va portata a salti ≥ 5 ms (proposta non ancora implementata).
- **Python + numba:** adeguato. Il collo è algoritmico (numero di ipotesi), non il linguaggio.

### A.4 Assunzioni discutibili

- **Simulazioni di HF** basate solo su modelli Watterson e su un canale vero a percorso singolo (portante a 6,07 MHz) [M].
- **Prove reali in aria** solo con la v2. La v3 non è stata provata in aria.
- **Addestramento sorgente** (contesti, ALF) su ~25 immagini. Sahara e Australia del confronto avevano immagini della stessa zona in addestramento: **possibile fuga di dati** [M].
- **Confronto con SSTVAE:** risoluzioni native diverse; banda diversa (1200 contro 2250 Hz); un solo seme; 4 immagini; il fading solo a +5 e +10 dB.

### A.5 Misure mancanti

- **Statistica:** probabilità di aggancio e di falso aggancio con intervalli di confidenza (finora 5–12 prove per punto).
- **Curve di errore:** FER per strato in funzione di Eb/N0 con ≥ 1000 trame.
- **Stimatori:** errore effettivo di frequenza e tempo contro i limiti di Cramér–Rao (§5.2). Una lettura indiretta (errore residuo ≈ 1e−3 Hz a −20 dB, contro il limite di 0,53 mHz) suggerisce di essere entro un fattore ~2, ma **non è misurato**.
- **Distorsione di clipping** in funzione del PAPR scelto (oggi 5 dB fisso).
- **Metriche percettive** (SSIM, MS-SSIM): mai calcolate.
- **Prestazioni a 1200 Hz:** mai provate.

---

## B. Bibliografia verificata

Ogni voce è stata cercata in questa sessione; "verificato" significa che il titolo, gli autori e il DOI (o URL ufficiale) coincidono con almeno un indice bibliografico. **Non ho letto i testi integrali**: le affermazioni sui contenuti vengono da abstract e indici, salvo i risultati classici che uso solo nella forma standard.

| # | Riferimento | Tipo | Risultato rilevante | Applicazione a CIRRUS | Limiti delle ipotesi |
|---|---|---|---|---|---|
| B1 | Y. Polyanskiy, H. V. Poor, S. Verdú, "Channel coding rate in the finite blocklength regime", *IEEE Trans. IT* 56(5):2307–2359, 2010. DOI 10.1109/TIT.2010.2043769 (DOI non stampato negli indici trovati: [PDF](https://www.math.chalmers.se/~hegarty/finite_block.pdf)) | [P] | R*(n,ε) ≈ C − √(V/n)·Q⁻¹(ε) + log₂n/(2n) | Limite di riferimento per ogni strato (§0, §5.1) | Canale stazionario noto; senza acquisizione né fading |
| B2 | D. C. Rife, R. R. Boorstyn, "Single-tone parameter estimation from discrete-time observations", *IEEE Trans. IT* 20(5):591–598, 1974. DOI [10.1109/TIT.1974.1055282](https://doi.org/10.1109/tit.1974.1055282) | [P] | Limite di Cramér–Rao per frequenza e fase di un tono; stimatore ML via DFT | Limite per la stima di frequenza da pilota coerente (§5.2) | Tono puro in AWGN; il pilota CIRRUS è una sequenza nota a banda larga (stessa forma con l'energia del pilota) |
| B3 | C. Herzet, N. Noels, V. Lottici, H. Wymeersch, M. Luise, M. Moeneclaey, L. Vandendorpe, "Code-aided turbo synchronization", *Proc. IEEE* 95(6):1255–1271, 2007. DOI [10.1109/JPROC.2007.896518](https://doi.org/10.1109/JPROC.2007.896518) | [P] | Sincronizzazione che usa le informazioni morbide del decoder | Base per raffinare l'aggancio con gli strati (già in parte presente) | Presuppone una stima iniziale nel bacino di convergenza |
| B4 | S. ten Brink, "Convergence behavior of iteratively decoded parallel concatenated codes", *IEEE Trans. Commun.* 49:1727–1737, 2001. DOI 10.1109/26.957394 | [P] | Carte EXIT per prevedere la soglia dei turbo | Progetto di codici a basso tasso e ridondanza incrementale | Accurato per interleaver lunghi |
| B5 | C. Berrou, A. Glavieux, P. Thitimajshima, "Near Shannon limit error-correcting coding and decoding: Turbo-codes", ICC '93, vol. 2, p. 1064. DOI 10.1109/ICC.1993.397441 | [P] | Codici turbo | Base del codice attuale | — |
| B6 | J. Hagenauer, "Rate-compatible punctured convolutional codes (RCPC codes) and their applications", *IEEE Trans. Commun.* 36(4):389–400, 1988. DOI [10.1109/26.2763](https://scilit.net/publications/16b488b852258ecb585db66023fd674e) | [P] | Famiglie di codici compatibili in tasso | Ridondanza incrementale tra passaggi | Codici convoluzionali; per turbo serve progettazione propria |
| B7 | D. Chase, "Code combining — A maximum-likelihood decoding approach for combining an arbitrary number of noisy packets", *IEEE Trans. Commun.* 33(5):385–393, 1985. DOI 10.1109/tcom.1985.1096314 | [P] | Combinazione ML di pacchetti ripetuti | Base teorica di ciò che CIRRUS fa già con le LLR | Pacchetti identici |
| B8 | D. G. Brennan, "Linear diversity combining techniques", *Proc. IRE* 47(6):1075–1102, 1959. DOI 10.1109/JRPROC.1959.287136 | [P] | Combinazione a massimo rapporto | Pesi ottimi per passaggio | Rami indipendenti, canale noto |
| B9 | C. Tian, A. Steiner, S. Shamai, S. N. Diggavi, "Successive refinement via broadcast: optimizing expected distortion of a Gaussian source over a Gaussian fading channel", *IEEE Trans. IT* 54(7):2903–2918, 2008. DOI 10.1109/TIT.2008.924696 | [P] | Allocazione ottima di potenza tra strati per minimizzare la distorsione attesa senza CSI al trasmettitore | Sostituire `OFF`/`SHARE` euristici (§5.5) | Sorgente gaussiana, codici ideali; per immagini reali la curva R(D) va misurata |
| B10 | A. A. Alatan, M. Zhao, A. N. Akansu, "Unequal error protection of SPIHT encoded image bit streams", *IEEE JSAC* 18(6):814–818, 2000. DOI 10.1109/49.848235 | [P] | Flusso SPIHT diviso in 3 classi con protezioni diverse (RCPC) | UEP per classi di bit | Canale BSC; SPIHT; non strati sovrapposti |
| B11 | Y. Xu, F. Li, C. He, "Study on robust progressive image transmission over noisy channels based on ISPIHT", CSSE 2008, vol. 6, pp. 157–161. DOI 10.1109/CSSE.2008.1329 | [P] (conferenza) | DPCM sulla parte importante, SPIHT sul resto, UEP | Riferimento secondario | Canale BSC; risultati limitati |
| B12 | P. G. Sherwood, K. Zeger, "Progressive image coding for noisy channels", *IEEE Signal Process. Lett.* 4(7):189–191, 1997. DOI 10.1109/97.596882 | [P] | Codice di rivelazione + RCPC concatenati a un codificatore progressivo | Architettura strati + CRC: CIRRUS è della stessa famiglia | BSC, codici convoluzionali |
| B13 | A. Said, W. A. Pearlman, SPIHT, *IEEE TCSVT* 1996 (DOI non verificato in questa sessione) | [P] | Codifica a zerotree | Termine di confronto del codec | — |
| B14 | D. Taubman, "High performance scalable image compression with EBCOT", *IEEE TIP* 9(7):1158–1170, 2000. DOI 10.1109/83.847830 | [P] | Codifica a blocchi con troncamento ottimo (base di JPEG 2000) | Ottimizzazione tasso-distorsione del codec | — |
| B15 | CCSDS 122.0-B-2, *Image Data Compression*, Blue Book, settembre 2017. [PDF ufficiale](https://public.ccsds.org/Pubs/122x0b2e1.pdf) | [S] | DWT 9/7 a 3 livelli + codificatore a piani di bit | Concorrente spaziale (non provato: scelta dell'utente) | — |
| B16 | C. C. Watterson, J. R. Juroshek, W. D. Bensema, "Experimental confirmation of an HF channel model", *IEEE Trans. Commun. Technol.* 18(6):792–803, 1970. DOI 10.1109/TCOM.1970.1090438. Predecessore: ESSA ERL 112-ITS 80, luglio 1969 ([DTIC](https://apps.dtic.mil/sti/pdfs/AD0699486.pdf)) | [P]+[S] | Modello a linee di ritardo con guadagni gaussiani complessi, spettro Doppler gaussiano | Modello di canale per i benchmark | Canale stazionario, banda limitata; HF reale non stazionario |
| B17 | ITU-R F.1487, *Testing of HF modems with bandwidths up to about 12 kHz using ionospheric channel simulators*, 2000. [PDF](https://www.itu.int/dms_pubrec/itu-r/rec/f/R-REC-F.1487-0-200005-I!!PDF-E.pdf) | [S] | Metodo standard di prova dei modem HF, preset Watterson | Preset di canale per il banco di prova (§E) | Valori dei preset da leggere nel testo |
| B18 | A. Bemani, N. Ksairi, M. Kountouris, "Affine Frequency Division Multiplexing for next generation wireless communications", *IEEE TWC* 22(11), 2023 (preprint [arXiv:2204.12798](https://arxiv.org/abs/2204.12798); DOI non verificato) | [P] | AFDM: diversità piena in canali doppiamente dispersivi | La DAFT di CIRRUS ne è un caso particolare | Mobilità elevata; in HF il Doppler (≤ 1–2 Hz) è piccolo rispetto alla spaziatura (8,8 Hz) |
| B19 | A. Shokrollahi, "Raptor codes", *IEEE Trans. IT* 52(6):2551–2567, 2006. DOI 10.1109/TIT.2006.874390 | [P] | Codici fontana a complessità lineare | Valutati e **sconsigliati** come codice esterno (§C) | Canale a cancellature; qui il canale è morbido |
| B20 | SSTVAE (A. Rodland), [GitHub](https://github.com/arodland/SSTVAE), modello v5 su [Hugging Face](https://huggingface.co/arodland/sstvae) | software | Autoencoder su OFDM, 1200 Hz | Concorrente diretto, provato in questa ricerca | Non pubblicato su rivista |

**Dalla specifica, non trovati o non verificabili:**
- Un "Watterson 1969, NTIA technical memorandum" come tale. Il lavoro del 1969 è il rapporto ESSA ERL 112-ITS 80; la conferma sperimentale è l'articolo IEEE del 1970.
- Lavori specifici sul confronto CRB con sequenze pilota sovrapposte in HF: non cercati a fondo.

---

## C. Roadmap ordinata (beneficio atteso / costo)

I benefici sono **ipotesi quantitative [D]** da confermare con gli esperimenti di §E.

| # | Sottosistema | Limite attuale | Metodo proposto | Base | Beneficio atteso | Compl. | Rischio | Sforzo | Validazione |
|---|---|---|---|---|---|---|---|---|---|
| 0 | Metodo | 5–12 prove per punto | **Banco di prova riproducibile** (§E): link-level veloce per FER (≥1000 trame) e catena completa per immagini (≥100 semi) | statistica | Prerequisito di tutto | M | B | 2–3 g | Intervalli di confidenza riportati |
| 1 | Buchi IQ | Falso allarme del rivelatore rapido | Soglia sui salti ≥ 5 ms (perdita USB ≈ 34 ms; deriva di clock ≤ 2 ms totali) | [M] | Tempo IQ senza perdite: 286 → ~105 s | B | B | 1 h | 100 IQ senza perdite + 100 con perdite |
| 2 | PHY | CP 24 campioni sempre | CP per profilo: 24 per HF, 8 per AWGN/profondo (l'equalizzatore lungo copre l'eco residua) | [D] | +0,26 dB nei profili senza multipath (~+6% byte) | B | B | 0,5 g | FER contro Eb/N0, AWGN e Watterson |
| 3 | Combinazione | Pesi per passaggio stimati, ma non validati | Pesi MRC con varianza stimata su dof nulli o residuo; per rumore correlato, sbiancamento | [P] B8 | Robustezza con passaggi di SNR diverso (oggi ignoto) | B | B | 1 g | Passaggi con SNR −3…+3 dB l'uno dall'altro |
| 4 | Aggancio | Ricerca indipendente per passaggio; limite ≈ −29/−30 dB | **Ricerca congiunta** se calendario e oscillatore sono comuni: somma delle metriche prima del massimo | [D] modello §5.3 | Modello: P_rivelazione da 0,38 a ≈1 a −31 dB con K=4. **Solo se le incognite sono davvero comuni** | M | M | 3–5 g | Passaggi con deriva comune e con deriva indipendente |
| 5 | Profondo | Pilota 30% (1,55 dB sui dati) | Con il punto 4: pilota 10–15% | [D] | +0,8–1,0 dB sui dati profondi | B | M | 1 g dopo il 4 | Profondo 8×−28/−30 dB |
| 6 | Codice | Ripetizione ciclica del codice 1/6 | **Ridondanza incrementale**: parità diverse per passaggio (interleaver diversi per componente) invece di copie identiche | [P] B6, B7; [D] | ≤ 0,5 dB nei profili ≤ −10 dB | M | M | 4–6 g | Carte EXIT + FER |
| 7 | Strati | `OFF`/`SHARE` euristici | **Riparto ottimo** per distribuzione di SNR (Tian et al.), con curva R(D) misurata del codec | [P] B9 | Distorsione attesa minore (ordine di grandezza ignoto) | M | B | 3–4 g | E[MSE] su SNR uniforme in [−15,+5] dB |
| 8 | Modulazione | Solo BPSK per dof | **16-QAM BICM** nei profili ≥ 0 dB | [D] calcolo BI-AWGN contro gaussiano | +0,5–0,9 dB a +5 dB (~+15–25% byte) | M | M | 3 g | FER, PAPR, sensibilità alla stima di canale |
| 9 | Banda | 2250 Hz fissi | **FB per profilo**: 1200 Hz per profili ≤ −10 dB | [D] Shannon §5.4 | Metà spettro occupato con −0,5…−4% di capacità | M | M | 3–5 g | Stesse prove dei profili; occupazione spettrale misurata |
| 10 | Sorgente | MSE puro; addestramento piccolo | RDO e metriche strutturali (MS-SSIM) per pesare le sottobande; addestramento su un insieme più ampio | [P] B14 | +0,2–0,5 dB (stima prudente: codec già ≈ AVIF) | M | B | 3 g | 24+ immagini, curve R-D |
| 11 | Fading | Serve 2 dB di margine | Stima di canale congiunta su più strati + LLR con incertezza di canale | [P] B3 | 0,3–1 dB in fading | M | M | 4 g | Preset F.1487 |
| 12 | Video | 16 componenti a metà risoluzione | Componenti scelte per energia, risoluzione adattiva | [D] | Tetto oltre 31 dB su video lenti | M | M | 3 g | 3+ clip diverse |

**Valutati e scartati (nessun beneficio credibile per questo canale):**
- **Passare a OFDM, OTFS o AFDM "pieno".** La DAFT è già un AFDM con c1=1/(2N). In HF il Doppler (≤ 1–2 Hz) è molto minore della spaziatura (8,8 Hz), quindi la dispersione doppia non è il limite [D, B18].
- **Sostituire il turbo con LDPC o polari "a priori".** Il divario del codice è circa 1 dB, e un buon LDPC non lo azzera. Da considerare solo dopo un banco di prova (punto 0) che misuri la soglia di un LDPC 5G a basso tasso.
- **Raptor o Reed–Solomon esterni.** Le perdite sono già gestite a livello di campione (cancellature) e di strato (CRC); un codice esterno aggiunge ridondanza senza vantaggio dimostrato con canali morbidi.
- **Filtri a particelle, ML per adattamento.** Nessuna evidenza di vantaggio sui metodi analitici per questi parametri.

---

## D. Architettura proposta per la v4

### D.1 Problema di ottimizzazione

Scegliere il vettore di progetto **θ** (banda B, prefisso, potenze pilota/strati {α_p, α_l}, tassi {R_l}, costellazioni, numero di passaggi K) per

  max_θ  E_{h,SNR}[ U(X̂_θ, X) ]

soggetto a:
- durata T·K;
- banda occupata ≤ B_max;
- potenza media P e PAPR ≤ PAPR_max;
- P_aggancio(θ, SNR) ≥ 1 − δ;
- complessità del decoder ≤ C_max.

**Utilità U: confronto**
- **−MSE (PSNR medio dei MSE):** additivo sugli strati, trattabile analiticamente (Tian et al.). È la mia **scelta primaria**: si ottimizza E[MSE], non E[PSNR], perché la media dei logaritmi penalizza poco le perdite totali.
- **MS-SSIM:** più vicino alla percezione, ma non additivo. **Metrica secondaria** di verifica.
- **LPIPS:** richiede reti neurali e torch. Solo diagnostico, se un giorno sarà consentito.
- **Utilità "a compito"** (per esempio la rilevabilità di un fronte nuvoloso): la più giusta per la meteorologia, ma richiede un compito definito. Da aggiungere se l'uso finale è noto.

Con strati annidati: E[U] = P_agg · Σ_l P(strati 1..l decodificati) · ΔU_l, dove ΔU_l è il miglioramento di utilità portato dallo strato l, misurato sul codec reale.

### D.2 Schema a blocchi

```
 TRASMETTITORE
 immagine/video -> codec embedded (DWT 9/7, contesti, RDO) -> stream progressivo
      -> taglio in strati {R_l} da ottimizzatore (§5.5, distribuzione SNR)
      -> CRC + turbo (parita' compatibili in tasso; parita' diverse per passaggio)
      -> mappatura BPSK/QPSK (profili bassi) o 16-QAM BICM (profili alti)
      -> somma pesata {alpha_l} + pilota alpha_p (firma = profilo + numero di passaggio)
      -> DAFT con banda B e CP per profilo -> clipping PAPR controllato -> audio

 RICEVITORE
 audio/IQ -> fronte (notch, ricerca frequenza/deriva, rivelazione buchi con soglia >=5 ms)
      -> aggancio: (a) singolo ML coerente  (b) congiunto su K passaggi se incognite comuni
      -> per strato l: stima canale (pilota + strati noti) -> LLR per passaggio
           -> combinazione MRC/IR -> turbo con arresto CRC -> SIC
      -> sorgente: decodifica embedded + centroidi + ALF -> immagine
```

### D.3 Componenti matematici

- **Combinazione dei passaggi:** per passaggi indipendenti, L = Σ_k 2·√a·y_k / σ_k². Con rumore correlato tra passaggi (stessa interferenza) la regola diventa L = 2·aᵀ Σ⁻¹ y (§5.3).
- **Ridondanza incrementale:** il passaggio k trasmette parità generate con interleaver π_k. Il decoder è un turbo con più componenti (codice "multiplo"), progettato con carte EXIT.
- **Riparto degli strati:** problema di Tian et al. con la curva D(R) del codec misurata, risolto numericamente (§5.5).

---

## 5. Matematica di supporto

### 5.1 Lunghezza finita

Per BI-AWGN con SNR reale s per dof:
- capacità C(s) = 1 − E[log₂(1+e^{−2Y/σ²})], con Y = 1 + σZ, σ² = 1/s;
- dispersione V(s) = Var[1 − log₂(1+e^{−2Y/σ²})];
- k bit in n dof con errore ε sono possibili solo se k ≲ n·C − √(nV)·Q⁻¹(ε) + ½log₂n.

`limits.py` risolve per Eb/N0 con questa approssimazione (B1).

**Perché Shannon da solo non basta:**
1. A n finito il termine √(V/n) pesa: per k=896, tra n=5400 e n=245 760 si passa da −0,54 a −1,05 dB.
2. **Aggancio:** il pilota toglie energia, e un aggancio fallito vale U=0 indipendentemente dal codice.
3. **Fading:** la capacità ergodica non è raggiungibile in 60 s con coerenza di secondi; conta la probabilità di interruzione.
4. **CRC, coda del turbo, prefisso:** costi fissi.

### 5.2 Limiti di Cramér–Rao

Il pilota ha energia E_p = α_p·P·T. Per un segnale noto in AWGN, con N0 densità di rumore:
- **frequenza:** var(f̂) ≥ 6 / ((2π)²·(E_p/N0)·T²) (forma di Rife–Boorstyn per N grande, B2);
- **ritardo:** var(τ̂) ≥ 1 / (8π²·B_rms²·E_p/N0), con B_rms ≈ 2250/√12 Hz per spettro piatto.

| Caso | E_p/N0 | σ_f minimo | σ_τ minimo |
|---|---|---|---|
| −20 dB, pilota 10% | 21,7 dB | 0,53 mHz | 14 µs |
| −29 dB, pilota 30% | 17,5 dB | 0,87 mHz | 23 µs |
| 0 dB, pilota 6% | 39,5 dB | 0,07 mHz | 1,8 µs |

**Conseguenza [D]:** il limite di frequenza è molto sotto ciò che serve (≈ 0,01 Hz in 60 s per meno di 1 rad di errore residuo). L'aggancio quindi **non** è limitato dalla precisione, ma dalla **rivelazione** (§5.3). Resta da misurare quanto lo stimatore attuale sia vicino al limite (§E3).

### 5.3 Rivelazione e passaggi congiunti

La ricerca globale valuta circa 6,4·10⁹ ipotesi (2000 frequenze × 22 500 ritardi × 11 ppm × 13 profili). La metrica è la somma non coerente di 6 blocchi coerenti, distribuita come χ² con 12 gradi di libertà (non centrale con λ = 2E_p/N0 in presenza di segnale).

Con P_FA totale = 10⁻³:

| SNR (pilota 30%) | Modello P_riv | Misura |
|---|---|---|
| −29 dB | 0,97 | 4/5 |
| −30 dB | 0,76 | 3/5 |
| −31 dB | 0,38 | 0/5 |

Il modello concorda con le misure entro l'incertezza statistica di 5 prove, quindi è un buon strumento di progetto.

**Passaggi congiunti:** se K passaggi condividono frequenza, deriva e calendario (ritardi relativi noti), la metrica somma 12K gradi di libertà con λ = 2K·E_p/N0. Il modello dà P_riv ≈ 1 fino a −33 dB per K ≥ 4.
**Condizione critica:** con oscillatori che derivano in modo indipendente tra passaggi il guadagno sparisce. Va verificato su hardware reale prima di contarci.

### 5.4 Banda a potenza fissa

C(B) = B·log₂(1 + P/(N0·B)). Nel regime limitato in potenza (P/(N0B) ≪ 1), C → P/(N0·ln2), indipendente da B. Valori (SNR in 2500 Hz):

| SNR | C(2250 Hz) | C(1200 Hz) | Perdita |
|---|---|---|---|
| −20 dB | 35,9 b/s | 35,7 b/s | 0,5% |
| −10 dB | 342 b/s | 328 b/s | 4,2% |
| 0 dB | 2426 b/s | 1949 b/s | 19,6% |
| +10 dB | 8096 b/s | 5338 b/s | 34,1% |

A basso SNR la banda stretta costa pochissimo in capacità. Ma a −20 dB il numero di dof per trama si dimezza, e questo cambia la lunghezza finita (n minore → √(V/n) maggiore, effetto piccolo a n ≈ 10⁵). Va verificato che l'aggancio non peggiori: con metà banda la risoluzione temporale del pilota raddoppia, il numero di ipotesi di ritardo si dimezza, l'energia del pilota resta uguale [D].

### 5.5 Riparto di potenza

Con L strati sovrapposti e SIC, la soglia dello strato l è il valore di s per cui ½log₂(1 + α_l·s / (1 + s·Σ_{j>l}α_j)) ≥ R_l·(margine). Con una densità p(s) dell'SNR e D(R) misurata dal codec, si minimizza

  E[D] = ∫ p(s) · D( Σ_{l: s ≥ s_l} R_l ) ds   con   Σα_l + α_p = 1,

sulle variabili (α_l, R_l). Tian et al. (B9) danno la soluzione per sorgente gaussiana; qui D(R) è empirica, quindi serve un'ottimizzazione numerica (programmazione dinamica sugli strati o gradiente sui parametri). La distinzione mono/strati diventa un caso particolare: p(s) concentrata dà mono, p(s) larga dà più strati.

### 5.6 Combinazione con rumore correlato

Per osservazioni y = √a·x·**1** + **n**, con **n** ~ N(0, Σ) (correlazione tra passaggi, ad esempio la stessa interferenza), la LLR ottima per x ∈ {±1} è L = 2√a·**1**ᵀΣ⁻¹**y**. Con Σ diagonale si ritrova MRC. Con correlazione ρ tra due passaggi di pari varianza, il guadagno della combinazione scende da 2 a 2/(1+ρ). In HF il rumore atmosferico e le interferenze si possono ripetere tra passaggi vicini nel tempo, quindi conviene stimare Σ dai dof nulli o dal residuo dopo SIC [D].

---

## E. Piano sperimentale

**Principi**
- Semi e realizzazioni di canale salvati e condivisi tra sistemi concorrenti.
- Risultati grezzi in file, mai solo riassunti.
- Ogni confronto dichiara tempo, banda, energia, risoluzione e conoscenza del ricevitore.

**Sul requisito di 1000 semi.** Con la catena completa a circa 10 s per decodifica servirebbero circa 28 ore per sistema e per 10 punti, su un core. È fattibile solo in parte. Propongo:
- **livello di collegamento** (LLR sintetiche, senza aggancio): ≥ 1000 trame per punto, per le curve FER;
- **catena completa:** 100–200 semi per punto. Con 200 prove, un tasso di successo del 95% ha un intervallo di Wilson al 95% di circa ±3 punti, sufficiente per distinguere 95% da 99%.

| Passo | Esperimento | Misure | Criterio di successo |
|---|---|---|---|
| E0 | Costruzione del banco (`bench/`), insieme di 24+ immagini con licenza chiara (skimage, NASA GIBS/Trek; altre solo con tuo permesso) | — | Riproduzione delle misure v3 note entro gli intervalli |
| E1 | Baseline v3 | FER per strato contro Eb/N0 (1000 trame); P_agg e P_falso (200 semi; 1000 file di solo rumore); PSNR/MS-SSIM (200 semi × 24 immagini a 3 SNR); tempo e memoria | Tabelle con intervalli di confidenza |
| E2 | Riferimento a sincronismo ideale | Stessa catena con sync vero | Perdita dovuta all'aggancio, per SNR |
| E3 | Stimatori contro limiti CR | Errore RMS di f, τ, ppm | Rapporto con §5.2 |
| E4 | Punti 1–3 (bug, CP, pesi) | Ablazione uno alla volta, confronto appaiato (McNemar per successi, Wilcoxon per PSNR) | Guadagno significativo a p < 0,01 |
| E5 | Punti 4–5 (aggancio congiunto, pilota) | P_riv contro SNR e K; con deriva comune e indipendente | Conferma del modello §5.3 |
| E6 | Punto 6 (ridondanza incrementale) | Carte EXIT, FER contro numero di passaggi | ≥ 0,3 dB a K = 4–8 |
| E7 | Punto 7 (riparto) | E[MSE] su SNR uniforme in [−15,+5] dB e in fading | Meglio dell'euristica attuale |
| E8 | Punti 8–9 (16-QAM, banda) | FER, PAPR, occupazione, P_agg | Come da ipotesi in §C |
| E9 | Confronti esterni | SSTVAE (4 condizioni: pari tempo, banda, energia, bitrate), JPEG 2000 + turbo, SPIHT + UEP; CCSDS 122 solo con tuo permesso | Tabelle appaiate sulle stesse realizzazioni |
| E10 | Canali reali | Rumore HF registrato (KiwiSDR, permesso già usato), poi prove in aria quando ci sarà hardware | Simulazione e realtà riportate separatamente |

**Canali del banco:**
- AWGN;
- Watterson con preset ITU-R F.1487 (B17);
- rumore impulsivo (modello Middleton classe A o a raffiche);
- interferenze a portante;
- perdite di campioni (modello a due stati di Gilbert–Elliott);
- errore di campionamento ±100 ppm, errore di frequenza ±5 kHz con deriva.

---

## F. Piano di implementazione

**Regola:** la v3 resta intatta. Tutto il nuovo va in `cirrus/v4/`, che importa da `v3` solo ciò che non cambia.

### F.1 Moduli nuovi

| File | Contenuto | API principale |
|---|---|---|
| `v4/bench/channels.py` | AWGN, Watterson F.1487, impulsivo, portanti, Gilbert–Elliott, ppm/CFO | `apply(x, cfg, seed) -> y` (deterministico) |
| `v4/bench/link.py` | Simulatore a livello di collegamento: LLR sintetiche per strato | `fer(code, ebn0, n_frames, seed)` |
| `v4/bench/run.py` | Esecuzione di griglie, salvataggio grezzo (JSON lines), riproduzione | `run(grid.yaml) -> results.jsonl` |
| `v4/bench/stats.py` | Wilson, McNemar, Wilcoxon, bootstrap | `ci(successi, n)` |
| `v4/alloc.py` | Ottimizzazione degli strati (§5.5) | `optimize(Dcurve, p_snr, L) -> (alpha, R)` |
| `v4/acq_joint.py` | Aggancio congiunto su K passaggi (§5.3) | `joint(ws, schedule, prior) -> syncs` |
| `v4/ir_turbo.py` | Parità diverse per passaggio, decoder a più componenti | `encode(u, k_pass)`, `decode(llr_list)` |
| `v4/bicm.py` | 16-QAM con LLR max-log e log-MAP | `map/demap` |
| `v4/phy.py` | Parametri per profilo (B, CP, α_p, costellazione) | `Profile` dataclass |

### F.2 Pseudocodice — aggancio congiunto

```
input: K registrazioni w_k, calendario Δt_k (ritardi relativi noti), priore su f e ppm
per ogni ipotesi (f, ppm, profilo) su griglia:
    per ogni k: C_k(τ) = sum_b |corr(w_k, pilota_b, f, ppm)|^2      # 6 blocchi coerenti
    S(τ) = sum_k C_k(τ + Δt_k)                                      # incognite comuni
tieni l'ipotesi con S massimo; soglia da chi2(12K) per P_FA fissata
raffina per ogni k con ML coerente (come v3), poi lista con CRC
```

### F.3 Pseudocodice — riparto degli strati

```
input: curva D(R) misurata sul codec (24 immagini), densita' p(s), L strati
variabili: soglie s_1 < ... < s_L, potenze alpha_l (sum + alpha_p = 1)
R_l = tasso massimo decodificabile a s_l con SIC (formula di 5.5, margine misurato)
E[D] = sum_l P(s_l <= s < s_{l+1}) * D(R_1 + ... + R_l)
minimizza E[D] con ottimizzazione vincolata (scipy.optimize, piu' avvii)
```

### F.4 Test unitari

- Le realizzazioni di canale sono identiche a parità di seme.
- La somma delle LLR con un solo passaggio coincide con la v3.
- La ridondanza incrementale con K=1 coincide con il turbo v3.
- La 16-QAM a SNR alto decodifica senza errori.
- Il riparto degli strati con p(s) concentrata restituisce il profilo mono.
- Le statistiche (Wilson) coincidono con i valori di riferimento.

### F.5 Dipendenze
Nessuna nuova obbligatoria (numpy, scipy, numba già presenti). Facoltative:
- `onnxruntime`, solo per il confronto con SSTVAE, già installato con permesso;
- `scikit-image`, già presente, per SSIM.

LPIPS (torch) escluso salvo tua richiesta esplicita.

### F.6 Ordine consigliato
1. Banco E0–E1 (senza questo ogni guadagno successivo non è dimostrabile).
2. Correzione del bug dei buchi (punto 1) e prefisso per profilo (punto 2): guadagni piccoli ma quasi certi.
3. Aggancio congiunto e pilota del profilo profondo (punti 4–5): la leva più grande, ma condizionata all'hardware.
4. Riparto ottimo degli strati (punto 7).
5. Ridondanza incrementale e 16-QAM (punti 6, 8).
6. Banda per profilo (punto 9).

---

## G. Conclusione onesta

- **CIRRUS v3 è già vicino ai limiti pratici**: circa 2 dB sopra il limite a lunghezza finita. Il recupero realistico è circa 1–1,5 dB in tutto, cioè +25–40% di informazione utile a basso SNR, sommando punti 2, 6 e 8 se le ipotesi reggono.
- **La leva più grande non è il codice ma l'aggancio congiunto** sui passaggi (punto 4): può spostare la soglia profonda di diversi dB e ridurre il pilota, ma solo se i passaggi condividono davvero le incognite. Si deve verificare su hardware.
- **Dove CIRRUS è già migliore di SSTVAE** (sotto 0 dB, quantità di informazione per secondo) il vantaggio è strutturale. **Dove SSTVAE è migliore** (degradazione senza conoscere l'SNR, metà banda) il riparto ottimo degli strati e i profili a 1200 Hz sono le risposte proposte, da misurare.
- **Nessuna di queste proposte è ancora dimostrata.** Il primo passo è il banco di prova.
