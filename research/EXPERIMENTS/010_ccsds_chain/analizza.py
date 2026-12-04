"""Iter. 10: confronto PGD contro catena standard (JPEG 2000 + turbo CCSDS). Per ogni target t e SNR (t, t-0,5):
standard = configurazione (K, F) scelta A POSTERIORI come la migliore per PSNR media a SNR = t (favorevole allo standard);
PSNR dello standard = JPEG 2000 codificato da zero ai byte consegnati (favorevole); nulla consegnato -> immagine assente.
Uso: python analizza.py <cartella pgd>"""
import sys, os, json, collections, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.abspath(sys.argv[1])); sys.path.insert(0,H)
sys.path.append(os.path.join(H,'..','..','BENCHMARKS'))
from bench import images
import j2k
N=images.names(); IM={}; cache={}
def img(s):
    n=N[s%len(N)]
    if n not in IM: IM[n]=images.load(n)
    return n,IM[n]
def psnr_std(s,nb):
    n,im=img(s); k=(n,nb)
    if k not in cache:
        d=j2k.encode(im,nb) if nb>0 else None; r=j2k.decode(d,im.shape) if d else None
        cache[k]=None if r is None else float(10*np.log10(255**2/np.mean((im.astype(float)-r)**2)))
    return cache[k]
R=[json.loads(l) for l in open(os.path.join(H,'res_std.jsonl'))]
g=collections.defaultdict(list)
for r in R: g[(r['t'],r['K'],r['F'],r['snr'])].append(r)
P=[json.loads(l) for l in open(os.path.join(H,'..','..','BENCHMARKS','baseline','e1_v4.jsonl'))]
if os.path.exists(os.path.join(H,'res_pgd.jsonl')): P+=[json.loads(l) for l in open(os.path.join(H,'res_pgd.jsonl'))]
print(f'{"target":>6s} {"SNR":>6s} | {"standard (K,F)":>16s} {"ok":>6s} {"byte":>6s} {"PSNR":>6s} | {"PGD ok":>7s} {"byte":>6s} {"PSNR":>6s}')
for t in(-20,-15,-10,-5):
    cand=[(k[1],k[2]) for k in g if k[0]==t and k[3]==t]
    def score(KF,snr):
        v=g.get((t,KF[0],KF[1],snr),[]); ps=[psnr_std(r['seed']-5000,r['nbytes']) for r in v]
        return v,ps
    best=max(cand,key=lambda KF:np.mean([p if p is not None else 0. for p in score(KF,t)[1]])) if cand else None
    for snr in(t,t-.5):
        v,ps=score(best,snr) if best else ([],[])
        ok=sum(p is not None for p in ps); nb=np.mean([r['nbytes'] for r in v]) if v else 0
        pp=[r for r in P if r.get('tag') in (f'mono{t}_at' if snr==t else f'mono{t}_m05',) and r['seed']-1000<12]
        po=sum(r.get('ok',False) for r in pp)
        pv=[r['psnr'] for r in pp if r.get('psnr') is not None]
        sv=[p for p in ps if p is not None]
        print(f'{t:6d} {snr:6.1f} | {str(best):>16s} {ok:3d}/{len(v):<2d} {nb:6.0f} {np.mean(sv) if sv else float("nan"):6.2f} | {po:3d}/{len(pp):<3d} {np.mean([r["bytes"] for r in pp]) if pp else 0:6.0f} {np.mean(pv) if pv else float("nan"):6.2f}')
# confronto appaiato per immagine (stesse 12 immagini): PSNR PGD - PSNR standard, a SNR = target
from scipy.stats import wilcoxon
print('\nappaiato per immagine, SNR = target (immagine assente = esclusa; conteggio dei casi senza immagine a parte)')
for t in(-20,-15,-10,-5):
    cand=[(k[1],k[2]) for k in g if k[0]==t and k[3]==t]
    best=max(cand,key=lambda KF:np.mean([p if p is not None else 0. for p in [psnr_std(r['seed']-5000,r['nbytes']) for r in g[(t,KF[0],KF[1],t)]]]))
    S={r['seed']-5000:psnr_std(r['seed']-5000,r['nbytes']) for r in g[(t,best[0],best[1],t)]}
    Pp={r['seed']-1000:r.get('psnr') for r in P if r.get('tag')==f'mono{t}_at' and r['seed']-1000<12}
    d=[Pp[s]-S[s] for s in range(12) if S.get(s) is not None and Pp.get(s) is not None]
    only_p=sum(1 for s in range(12) if S.get(s) is None and Pp.get(s) is not None); only_s=sum(1 for s in range(12) if S.get(s) is not None and Pp.get(s) is None)
    w=wilcoxon(d).pvalue if len(d)>=6 and any(d) else float('nan')
    print(f'{t:4d} dB: coppie {len(d):2d}, dPSNR medio {np.mean(d) if d else float("nan"):+.2f} dB (min {min(d) if d else float("nan"):+.2f}, max {max(d) if d else float("nan"):+.2f}), Wilcoxon p={w:.4f} | solo PGD {only_p}, solo standard {only_s}')
