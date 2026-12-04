"""Tabelle con intervalli di Wilson e confronti appaiati."""
import json, sys, collections, numpy as np
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from bench import stats
def load(p):
    seen={}; 
    for l in open(p):
        r=json.loads(l); seen[r['id']]=r
    return list(seen.values())
def table(p):
    R=load(p); g=collections.defaultdict(list)
    for r in R: g[r['tag']].append(r)
    print(f'{"gruppo":18s} {"n":>3s} {"successo":>9s} {"IC95":>15s} {"PSNR medio":>10s} {"SSIM":>6s} {"s mediani":>9s} errori')
    for t in sorted(g):
        v=g[t]; k=sum(r.get('ok',False) for r in v); lo,hi=stats.wilson(k,len(v)); ps=[r['psnr'] for r in v if r.get('psnr') is not None]; ss=[r['ssim'] for r in v if r.get('ssim') is not None]
        print(f'{t:18s} {len(v):3d} {k/len(v):9.2f} [{lo:.2f},{hi:.2f}]   {np.mean(ps) if ps else float("nan"):10.2f} {np.mean(ss) if ss else float("nan"):6.3f} {np.median([r["sec"] for r in v]):9.0f} {sum("err" in r for r in v)}')
def compare(pa,pb,key='rel'):
    A={r['id']:r for r in load(pa)}; B={r['id']:r for r in load(pb)}; ids=sorted(set(A)&set(B)); g=collections.defaultdict(list)
    for i in ids: g[(A[i]['tag'],A[i].get(key))].append(i)
    D0=None
    for (t,k),v in sorted(g.items(),key=lambda a:(a[0][0],a[0][1] or 0)):
        a=[A[i].get('ok',False) for i in v]; b=[B[i].get('ok',False) for i in v]; n01,n10,p=stats.mcnemar(a,b)
        def ps(r): return r['psnr'] if r.get('psnr') is not None else 10*np.log10(255**2/r.get('d0',6000.))
        pa_=[ps(A[i]) for i in v]; pb_=[ps(B[i]) for i in v]; d,pw=stats.paired(pa_,pb_)
        mse=lambda L:10*np.log10(255**2/np.mean([255**2/10**(x/10) for x in L]))
        print(f'{t:8s} {k!s:>4s} n={len(v):3d} successi {sum(a):3d}->{sum(b):3d} (McNemar p={p:.3f}) | PSNR medio {np.mean(pa_):6.2f}->{np.mean(pb_):6.2f} (Wilcoxon p={pw:.3f}) | PSNR da E[MSE] {mse(pa_):6.2f}->{mse(pb_):6.2f}')
def compare_tags(pa,pb):
    A={r['id']:r for r in load(pa)}; B={r['id']:r for r in load(pb)}; ids=sorted(set(A)&set(B)); g=collections.defaultdict(list)
    for i in ids: g[A[i]['tag']].append(i)
    for t,v in sorted(g.items()):
        a=[A[i].get('ok',False) for i in v]; b=[B[i].get('ok',False) for i in v]; n01,n10,p=stats.mcnemar(a,b)
        pa_=[A[i]['psnr'] for i in v if A[i].get('psnr') is not None and B[i].get('psnr') is not None]; pb_=[B[i]['psnr'] for i in v if A[i].get('psnr') is not None and B[i].get('psnr') is not None]
        d,pw=stats.paired(pa_,pb_) if pa_ else (float('nan'),1.)
        ta=np.median([A[i]['sec'] for i in v]); tb=np.median([B[i]['sec'] for i in v])
        print(f'{t:15s} n={len(v):3d} successi {sum(a):3d}->{sum(b):3d} (solo A {n10}, solo B {n01}, McNemar p={p:.3f}) | dPSNR appaiato {d:+.3f} dB (Wilcoxon p={pw:.3f}) | tempo mediano {ta:.0f}->{tb:.0f} s')

if __name__=='__main__':
    if len(sys.argv)==2: table(sys.argv[1])
    elif len(sys.argv)==4: compare_tags(sys.argv[1],sys.argv[2])
    else: compare(sys.argv[1],sys.argv[2])
