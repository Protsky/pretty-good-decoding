# PGD Ground Station

Stazione di ricezione con interfaccia web locale per Pretty Good Decoding: waterfall e spettro in diretta, rivelatore di segnale,
catena di ricezione a stati, decodifica in background, immagine che appare a righe, archivio del passaggio e registro.
Funziona interamente sul PC (Python standard + numpy/scipy + il decoder `pgd/`), senza download.

## Avvio rapido

1. Crea la passata simulata (orbiter marziano fittizio "ARES-PGD", 6 immagini in ~9 minuti, SNR da −12 a −6 dB, deriva Doppler lenta):
   ```
   .venv\Scripts\python.exe research\PRODUCT\stazione\simula_marte.py
   ```
   Opzioni: `--immagini 8 --intervallo 90 --seme 7`.
2. Avvia la stazione e apri `http://localhost:8765`:
   ```
   .venv\Scripts\python.exe research\PRODUCT\stazione\server.py
   ```
   Opzioni: `--wav <file a 12 kHz>`, `--porta`, `--decoder 2` (processi di decodifica), `--avvia` (parte subito).
3. Premi **Avvia**; ×1…×10 per la velocità di riproduzione.

## Come funziona
- **Sorgente:** oggi "SDR simulato" (il WAV viene letto in tempo reale, accelerabile). RTL-SDR: la pagina mostra se la libreria e un
  dongle sono disponibili; il percorso IQ esiste già nel decoder (`pgd/iq.py`) e verrà collegato quando ci sarà l'hardware.
- **Rivelatore:** potenza nella banda PGD (375–2625 Hz) rispetto a una banda di solo rumore (3,3–5,6 kHz), pavimento = 20° percentile
  degli ultimi 150 s, isteresi in entrata/uscita. Quando una trasmissione finisce, la finestra va al decoder.
- **Ricerca cieca:** se il rivelatore non vede nulla per 75 s, una finestra viene comunque decodificata: PGD lavora anche sotto la soglia
  del rivelatore.
- **Decoder:** il ricevitore PGD completo (aggancio di tempo/frequenza/deriva, profilo dalla firma del pilota, turbo con CRC per strato).
  Mostra solo ciò che il CRC ha verificato: nessuna immagine inventata. Le immagini doppie (finestre sovrapposte) vengono scartate.
- Il ricevitore **non** usa il manifesto della simulazione (`dati/passaggio_marte.json`); serve solo a verificare a posteriori.

## Prova del 4 dicembre 2026
Passata simulata di 9,3 minuti a ×10: **6 immagini su 6**, tutte complete (459 o 1524 B verificati), profilo riconosciuto da solo,
offset di frequenza entro 0,05 Hz dal vero, SNR stimato entro ~0,6 dB, 11–15 s di decodifica per immagine, nessun falso allarme.
