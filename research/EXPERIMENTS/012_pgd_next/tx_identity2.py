"""Iter. 12: le funzioni nuove di pgd_next trasmettono come le copie validate (code_p15, code_mid, code_mid2, code_cp8).
Uso: python tx_identity2.py <cartella-codice> <caso> ; casi: deep15 | mid:<target> | mono:<target>"""
import sys, os, hashlib, numpy as np
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images
import modem2 as M2
im=images.load(images.names()[3]); c=sys.argv[2]
if c=='deep15': x=M2.transmit_deep(im,pilot=.15) if 'pgd_next' in code else M2.transmit_deep(im)
else: x=M2.transmit(im,float(c.split(':')[1]),5,True)
print(c,hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()[:16])
