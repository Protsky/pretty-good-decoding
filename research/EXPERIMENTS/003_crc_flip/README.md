# 003 — Inversione dei bit meno affidabili + CRC sui frame turbo falliti

**Ipotesi:** vicino alla soglia i frame che falliscono il CRC hanno pochi bit errati; provando le 2^t combinazioni dei t=12 bit meno affidabili (controllo lineare del CRC32) se ne recupera una frazione utile.
**Matematica:** il CRC è affine nei bit, quindi syn(h⊕e)=syn(h)⊕syn_lin(e): le 4096 combinazioni si valutano con XOR. Rischio di accettazione errata ≈ (combinazioni valide casuali) ≤ 2^12/2^32 ≈ 1e-6 per frame.
**Esperimento:** turbo PGD, tasso complessivo 1/30, K=1096 e 8136 bit (con CRC), Eb/N0 −0,6…0 dB, 40 frame per punto (`flip.py`, `res.jsonl`).
**Risultato:** su 162 frame falliti ne è stato recuperato **1** (K=8136, −0,4 dB); 0 accettazioni errate.
**Interpretazione:** i fallimenti del turbo vicino alla soglia sono "a valanga" (molti errori), non a pochi bit.
**Decisione:** RESPINTA (guadagno trascurabile). Classe A.
