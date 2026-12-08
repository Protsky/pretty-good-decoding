"""Iter. 16 (congettura G1, esponente di degrado graduale): curva distorsione-tasso del codificatore di sorgente di PGD
per ciascuna delle 24 immagini del banco (solo CPU, nessun canale). PSNR(byte) a budget logaritmici 64..65536 B.
Fit PSNR = a + g*10*log10(byte) per immagine e sull'insieme. Uso: python curva_sorgente.py <cartella pgd_next> <out.jsonl>"""
import sys, os, json, numpy as np
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images
import source as S, alf
BUD=[int(x) for x in np.unique(np.round(np.logspace(np.log10(64),np.log10(65536),31)))]
def one(name):
    im=images.load(name); c=S.analyze(im); out=[]
    for b in BUD:
        buf,_=S.encode(c,b); st=S.decode(buf); r,v=S.recon(st); r=alf.coef(r,st); rec=S.synth(r)
        out.append((b,float(S.psnr(im,rec))))
    return name,out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(int(os.environ.get('PROCS','4'))) as ex, open(sys.argv[2],'w') as f:
        for name,out in ex.map(one,images.names()):
            f.write(json.dumps(dict(img=name,curve=out))+'\n'); f.flush(); print(name,flush=True)
