"""Confronto appaiato aggancio congiunto (tempi noti) contro voto per registrazione: per tag successi e McNemar esatto;
soglia stimata (50%) per (p,K) e confronto con le previsioni dei modelli A e B di T1."""
import json, collections, numpy as np
from scipy.stats import binomtest
def load(f):
    d={}
    for l in open(f):
        r=json.loads(l); d[r['id']]=r
    return d
J,V=load('res_joint.jsonl'),load('res_vote.jsonl')
tags=sorted({r['tag'] for r in J.values()}|{r['tag'] for r in V.values()})
print('tag              n  voto congiunto  (solo voto / solo congiunto)  p McNemar')
for t in tags:
    ids=[i for i in J if J[i]['tag']==t and i in V]
    if not ids: continue
    a=sum(bool(V[i].get('ok')) for i in ids); b=sum(bool(J[i].get('ok')) for i in ids)
    x=sum(bool(V[i].get('ok')) and not J[i].get('ok') for i in ids); y=sum(bool(J[i].get('ok')) and not V[i].get('ok') for i in ids)
    p=binomtest(min(x,y),x+y,.5).pvalue if x+y else 1.
    print(f'{t:16s} {len(ids):2d}  {a:3d}  {b:3d}        ({x}/{y})                   {p:.3f}')
