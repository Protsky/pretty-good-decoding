"""Esecuzione di griglie con risultati grezzi JSONL. Ogni lavoro: dict con sistema, immagine, snr, seme, canale..."""
import json, os, time, numpy as np, traceback, warnings
from multiprocessing import Pool
warnings.filterwarnings('ignore')
def _psnr(a,b): return float(10*np.log10(255**2/np.mean((a.astype(float)-np.clip(np.round(b),0,255))**2)))
def ssim(a,b):
    from skimage.metrics import structural_similarity as s
    return float(s(a,np.clip(np.round(b),0,255).astype(np.uint8),channel_axis=2,data_range=255))
def job(j):
    from bench import images, channels
    import modem2 as M2, gaps as G
    if os.environ.get('PGD_GPU')=='1':      # aggancio su GPU (validato identico alla CPU: confronta_gpu.py)
        from bench import gacq_gpu; gacq_gpu.install()
    t=time.time(); r=dict(j)
    try:
        im=images.load(j['img']) if j.get('img') else None
        if j.get('noise_only'):
            w=np.random.default_rng(j['seed']).standard_normal(12000*64); ws=[w]*1
        else:
            x=M2.transmit(im,j['target'],5,j.get('mono',False)) if not j.get('deep') else M2.transmit_deep(im)
            ws=[channels.apply(x,j['snr'],j['seed']*100+k,j.get('kind','awgn'),cfo=j.get('cfo',14.)-1.3*k,ppm=j.get('ppm',20.),impulsive=j.get('imp',0.),lose=j.get('lose',0),drate=j.get('drate',0.),phn=j.get('phn',0.),qbits=j.get('qbits',0)) for k in range(j.get('passes',1))]
        o,n,al,rx,log,gi=G.receive_auto(ws)
        r.update(bytes=int(n),alive=bool(al),ok=bool(n>0),psnr=None if o is None else _psnr(im,o) if im is not None else None,ssim=None if (o is None or im is None) else ssim(im,o))
    except Exception: r.update(err=traceback.format_exc()[-300:])
    r['sec']=round(time.time()-t,1); return r
def run(jobs,out,procs=7):
    done=set()
    if os.path.exists(out):
        for l in open(out): done.add(json.loads(l)['id'])
    todo=[j for j in jobs if j['id'] not in done]
    with Pool(procs) as p, open(out,'a') as f:
        for r in p.imap_unordered(job,todo,chunksize=1): f.write(json.dumps(r)+'\n'); f.flush()
def load(out): return [json.loads(l) for l in open(out)]
