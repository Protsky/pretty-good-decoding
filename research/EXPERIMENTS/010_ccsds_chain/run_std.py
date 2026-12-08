"""Iter. 10 (H18): catena "standard" (JPEG 2000 progressivo + turbo CCSDS tasso 1/6 a blocchi + CRC) contro PGD, stessa energia,
stessa banda (2250 Hz) e stessa durata (T = 59,79 s di PGD con CP 24). Ipotesi tutte a FAVORE dello standard:
  - sincronizzazione perfetta (nessuna energia di pilota, nessun prefisso ciclico, nessun roll-off): M = 2*2250*T gradi di liberta' reali;
  - JPEG 2000 come sorgente (CCSDS 122 scambia compressione con complessita'); un prefisso di n byte vale come una codifica da zero a n byte;
  - per ogni target il numero di blocchi e la lunghezza CCSDS (1784 / 3568 / 7136 / 8920 bit) sono scelti a posteriori come i migliori.
Codice: il turbo di PGD (polinomi CCSDS, interleaver S-random al posto di quello CCSDS), ripetizione ciclica fino a riempire M.
Uso: python run_std.py <cartella pgd> <out.jsonl>   (PROCS processi)"""
import sys, os, json, numpy as np
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
T=(480*280+128)/2250; W=2250.; M=int(2*W*T); KS=(1784,3568,7136,8920)
def llr_frames(F,K,snr,rng):
    """F blocchi da K bit d'informazione su M dof; ritorna (bit veri, LLR per bit codificato) per blocco"""
    import turbo as Tb
    nc=Tb.ncoded(K); share=M//F; Ed=10**(snr/10)*2500*T/M   # energia per dof / N0
    out=[]
    for f in range(F):
        u=rng.integers(0,2,K).astype(np.int64); c=Tb.encode(u); x=1-2*np.resize(c,share).astype(float)
        y=np.sqrt(Ed)*x+rng.normal(0,np.sqrt(.5),share); l=4*np.sqrt(Ed)*y
        L=np.bincount(np.arange(share)%nc,weights=l,minlength=nc); out.append((u,L))
    return out
def frames_ok(F,K,snr,seed):
    import turbo as Tb
    rng=np.random.default_rng(seed); ok=[]
    for u,L in llr_frames(F,K,snr,rng):
        h,_=Tb.decode(L,K,24,None); ok.append(bool(np.array_equal(h[:K],u)))
    return ok
def job(j):
    r=dict(j); ok=frames_ok(j['F'],j['K'],j['snr'],j['seed'])
    n=0
    for o in ok:
        if not o: break
        n+=1
    r.update(frames=ok,nbytes=n*(j['K']-32)//8)            # 32 bit di CRC per blocco
    return r
def jobs():
    J=[]
    for t in(-20,-15,-10,-5):
        for K in KS:
            Fmax=max(1,int(np.floor(10**(t/10)*2500*T/K/10**(-.2/10))*1.6))   # oltre ~1,6x la stima a -0,2 dB e' inutile
            for F in sorted(set([1,2,3,4,6,8,12,16,24,32]+[Fmax])):
                if F*Tb_n(K)>8*M: continue
                for snr in(t,t-.5):
                    for s in range(12): J.append(dict(id=f't{t}_K{K}_F{F}_s{snr}_{s}',t=t,K=K,F=F,snr=snr,seed=5000+s))
    return J
def Tb_n(K): return 6*(K+4)+4
if __name__=='__main__':
    out=sys.argv[2]; done=set()
    if os.path.exists(out): done={json.loads(l)['id'] for l in open(out)}
    todo=[j for j in jobs() if j['id'] not in done]
    from multiprocessing import Pool
    with Pool(int(os.environ.get('PROCS','2'))) as p, open(out,'a') as f:
        for r in p.imap_unordered(job,todo,chunksize=4): f.write(json.dumps(r)+'\n'); f.flush()
