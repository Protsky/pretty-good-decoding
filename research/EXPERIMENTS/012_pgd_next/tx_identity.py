"""Iter. 12: i profili esistenti di pgd_next trasmettono la stessa forma d'onda della baseline (bit per bit).
Uso: python tx_identity.py <cartella-codice>  -> stampa un'impronta SHA-256 per profilo (confrontare le due uscite)."""
import sys, os, hashlib, numpy as np
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images
import modem2 as M2
im=images.load(images.names()[3])
for mono in (False,True):
    for t in M2.TARGETS[:6]:
        x=M2.transmit(im,t,5,mono); print('mono' if mono else 'strati',t,hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()[:16],flush=True)
x=M2.transmit_deep(im); print('deep30',hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()[:16])
