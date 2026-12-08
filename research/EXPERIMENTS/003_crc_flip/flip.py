"""Iter. 3: post-elaborazione dei frame turbo che falliscono il CRC: inversione dei t bit meno affidabili, verifica CRC lineare."""
import sys, os, json, zlib, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','pgd'))
import turbo as Tb
def crc_bits(bits):
    by=np.packbits(bits.astype(np.uint8)).tobytes(); return zlib.crc32(by[:-4]).to_bytes(4,'big')==by[-4:]
def syn(bits):
    """sindrome affine: crc(dati) xor coda (32 bit) -> intero; zero = CRC valido"""
    by=np.packbits(bits.astype(np.uint8)).tobytes(); return zlib.crc32(by[:-4])^int.from_bytes(by[-4:],'big')
def flip_search(h,L,t=12):
    """h bit decisi (CRC fallito), L LLR finali. Cerca e tra i t meno affidabili con syn(h^e)==0 sfruttando la linearita'."""
    s0=syn(h); z=np.zeros_like(h); c0=syn(z)
    idx=np.argsort(np.abs(L))[:t]; cols=[]
    for i in idx:
        e=z.copy(); e[i]=1; cols.append(syn(e)^c0)                 # contributo lineare del bit i
    cols=np.array(cols,np.int64); best=None
    # tutte le combinazioni: sindrome = s0 xor (xor delle colonne scelte)
    n=1<<t; S=np.zeros(n,np.int64)
    for j in range(t): S[1<<j:1<<(j+1)]=S[:1<<j]^cols[j]
    hit=np.nonzero(S==s0)[0]
    if len(hit)==0: return None,0
    # piu' combinazioni valide: scegli la piu' probabile (somma |L| dei bit invertiti minima)
    w=[sum(abs(L[idx[j]]) for j in range(t) if (m>>j)&1) for m in hit]; m=int(hit[int(np.argmin(w))])
    g=h.copy()
    for j in range(t):
        if (m>>j)&1: g[idx[j]]^=1
    return g,len(hit)
def job(a):
    K,db,seed0,nt,t=a; R=1/30; nd=int(K/R); s2=1/(2*R*10**(db/10)); out=dict(K=K,ebn0=db,n=nt,ok_turbo=0,ok_flip=0,wrong_flip=0,cand=[])
    for k in range(nt):
        r=np.random.default_rng(seed0+k); d=r.integers(0,2,K-32); by=np.packbits(d.astype(np.uint8)).tobytes(); u=np.unpackbits(np.frombuffer(by+zlib.crc32(by).to_bytes(4,'big'),np.uint8)).astype(np.int64)
        c=Tb.encode(u); x=np.resize(1-2.*c,nd); y=x+np.sqrt(s2)*r.standard_normal(nd); l=np.bincount(np.arange(nd)%len(c),2*y/s2,len(c))
        # decodifica turbo con LLR finali (riusa il decoder; serve la LLR totale -> ricalcolo con check None)
        h,_=Tb.decode(l,K,24,check=crc_bits)
        if crc_bits(h):
            out['ok_turbo']+=1; out['ok_flip']+=1; continue
        Lfin=_last_llr(l,K)
        g,nc=flip_search(h,Lfin,t); out['cand'].append(nc)
        if g is not None:
            if np.array_equal(g,u): out['ok_flip']+=1
            else: out['wrong_flip']+=1
    return out
def _last_llr(l,K,it=24):
    """LLR totali a fine decodifica (copia del ciclo di turbo.decode, senza arresto)"""
    n=K+4; q=l[:6*n].reshape(n,6); pi=Tb.inter(K); ls=q[:,0]; p1=q[:,1:4].copy(); p2=np.zeros((n,3)); p2[:,0]=q[:,4]; p2[:,2]=q[:,5]
    ls2=np.zeros(n); ls2[:K]=ls[:K][pi]; ls2[K:]=l[6*n:6*n+4]; e2=np.zeros(K)
    for i in range(it):
        L1=Tb.bcjr(ls,p1,e2,Tb.NX,Tb.OUT,n,K); e1=L1[:K]-ls[:K]-e2; L2=Tb.bcjr(ls2,p2,e1[pi],Tb.NX,Tb.OUT,n,K); e=L2[:K]-ls2[:K]-e1[pi]; e2=np.empty(K); e2[pi]=e
    T=np.empty(K); T[pi]=L2[:K]; return T
if __name__=='__main__':
    from multiprocessing import Pool
    J=[(K,db,1000*i,40,12) for i,(K,db) in enumerate([(K,db) for K in(1096,8136) for db in(-.6,-.4,-.2,0.)])]
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 2) as p, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'res.jsonl'),'w') as f:
        for r in p.imap_unordered(job,J):
            r['cand_mean']=float(np.mean(r['cand'])) if r['cand'] else 0; del r['cand']; print(r,flush=True); f.write(json.dumps(r)+'\n'); f.flush()
