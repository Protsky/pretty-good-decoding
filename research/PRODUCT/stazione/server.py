"""PGD Ground Station — stazione di ricezione con interfaccia web locale.
Avvio:  .venv\\Scripts\\python.exe research\\PRODUCT\\stazione\\server.py [--wav dati\\passaggio_marte.wav] [--porta 8765]
poi aprire http://localhost:8765 . Solo libreria standard + numpy/scipy + il decoder PGD (pgd/): nessun download.

Sorgenti: "simulazione" (WAV riprodotto come se arrivasse da un SDR, velocita' regolabile) e "RTL-SDR" (rilevata se e' installato
pyrtlsdr e c'e' un dongle; oggi non disponibile). Il ricevitore NON usa il manifesto della simulazione: trova le trasmissioni da solo
(rivelatore di potenza in banda + decoder PGD con CRC); il manifesto serve solo alla pagina "verifica"."""
import os, sys, json, time, queue, threading, argparse, io, ctypes
import numpy as np
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(os.path.join(H,'..','..','..'))
UI=os.path.join(H,'ui'); OUT=os.path.join(H,'dati','ricevute'); os.makedirs(OUT,exist_ok=True)
FS=12000; BAND=(375.,2625.); REF=(3300.,5600.)        # banda PGD (FC 1500 +-1125 Hz) e banda di riferimento del solo rumore

# ---------------------------------------------------------------- decodifica (processi separati, 1 thread, priorita' bassa)
def _init_worker():
    for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'): os.environ[k]='1'
    os.environ.setdefault('CIRRUS_TH','2')
    try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)   # BELOW_NORMAL
    except Exception: pass
    sys.path.insert(0,os.path.join(R,'pgd'))
def _decode(job):
    import gaps, modem as Mo, modem2 as M2
    t=time.time(); w=job['audio']; w=w/(np.sqrt(np.mean(w**2))+1e-12)
    try: o,n,al,rx,log,gi=gaps.receive_auto([w])
    except Exception as e: return dict(id=job['id'],ok=False,errore=str(e)[:200],sec=round(time.time()-t,1))
    r=dict(id=job['id'],ok=o is not None and n>0,sec=round(time.time()-t,1),t0=job['t0'],t1=job['t1'])
    if r['ok']:
        from PIL import Image
        img=np.clip(np.round(o),0,255).astype(np.uint8); nome=f"img_{job['id']:03d}.png"; Image.fromarray(img).save(os.path.join(OUT,nome))
        x=rx[0] if rx else None; j=getattr(x,'j',None)
        prof=('profondo' if j in(6,7) else f"{M2.TARGETS[j%8]:+g} dB"+(' mono' if j>=8 else '')) if j is not None else '?'
        r.update(file=nome,byte=int(n),byte_tot=int(sum(Mo.SIZES)),profilo=prof,offset_hz=round(float(x.sync[0]),2) if x is not None else None,
                 snr_db=round(float(10*np.log10(x.snr)),1) if (x is not None and hasattr(x,'snr')) else None,strati=len(Mo.SIZES),
                 hash=int(np.int64(img[::8,::8].astype(np.int64).sum())))
    return r

# ---------------------------------------------------------------- stato condiviso e diffusione eventi (SSE)
class Hub:
    def __init__(s): s.clients=set(); s.lock=threading.Lock(); s.last={}
    def add(s):
        q=queue.Queue(maxsize=400)
        with s.lock: s.clients.add(q)
        for ev in s.last.values(): q.put(ev)
        return q
    def drop(s,q):
        with s.lock: s.clients.discard(q)
    def send(s,typ,data,keep=False):
        ev=f"event: {typ}\ndata: {json.dumps(data,separators=(',',':'))}\n\n".encode()
        if keep: s.last[typ]=ev
        with s.lock:
            for q in list(s.clients):
                try: q.put_nowait(ev)
                except queue.Full: pass
hub=Hub()
def log(msg,liv='info'): hub.send('log',dict(t=time.time(),msg=msg,liv=liv))

class Station:
    """SDR simulato + spettro/waterfall + rivelatore + coda di decodifica."""
    def __init__(s,wav,workers=2):
        from scipy.io import wavfile
        fs,w=wavfile.read(wav); assert fs==FS, f'il WAV deve essere a {FS} Hz'
        s.wav=wav; s.x=w.astype(np.float32)/32768.; s.n=len(s.x); s.pos=0; s.speed=1.; s.play=False; s.lock=threading.Lock()
        s.pool=ProcessPoolExecutor(workers,initializer=_init_worker); s.jobs=0; s.pending=0; s.received=[]; s.hashes=set()
        s.det_state='ricerca'; s.sig_t0=None; s.ratio_hist=[]; s.on=s.off=0; s.cool=0.; s.win_end=0.; s.decoded_until=-1.; s.avgP=None
        s.seg_exc=[]; s.snr_rx={}
        s.nfft=2048; s.win=np.hanning(s.nfft).astype(np.float32); f=np.fft.rfftfreq(s.nfft,1/FS)
        s.ib=(f>=BAND[0])&(f<=BAND[1]); s.rb=(f>=REF[0])&(f<=REF[1]); s.vis=f<=3000.; s.nvis=int(s.vis.sum())
        man=os.path.splitext(wav)[0]+'.json'; s.man=json.load(open(man)) if os.path.exists(man) else None
        threading.Thread(target=s.run,daemon=True).start()
    def info(s): return dict(sorgente='simulazione',file=os.path.basename(s.wav),durata=s.n/FS,pos=s.pos/FS,velocita=s.speed,in_play=s.play,
                             stato=s.det_state,in_coda=s.pending,ricevute=len(s.received),rtlsdr=rtlsdr_status())
    def control(s,a):
        with s.lock:
            if a.get('azione')=='play': s.play=True; log('riproduzione avviata')
            elif a.get('azione')=='pausa': s.play=False; log('in pausa')
            elif a.get('azione')=='velocita': s.speed=float(min(max(float(a.get('valore',1)),.5),20)); log(f'velocita x{s.speed:g}')
            elif a.get('azione')=='riavvia':
                s.pos=0; s.det_state='ricerca'; s.sig_t0=None; s.ratio_hist=[]; s.on=s.off=0; s.cool=0.; s.win_end=0.; s.decoded_until=-1.; s.avgP=None
                log('ricevitore riavviato dall\'inizio del file')
        hub.send('stato',s.info(),keep=True)
    def submit(s,t0,t1,motivo,snr_rx=None):
        a=max(0,int(t0*FS)); b=min(s.n,int(t1*FS))
        if b-a<int(62*FS): return
        s.jobs+=1; s.pending+=1; jid=s.jobs; s.snr_rx[jid]=snr_rx
        log(f'decodifica #{jid}: finestra {t0:6.1f}–{t1:6.1f} s ({motivo})','dec')
        hub.send('decodifica',dict(id=jid,t0=t0,t1=t1,fase='avvio'))
        fut=s.pool.submit(_decode,dict(id=jid,audio=s.x[a:b].astype(np.float64),t0=t0,t1=t1)); fut.add_done_callback(s.done)
    def done(s,fut):
        s.pending-=1
        try: r=fut.result()
        except Exception as e: log(f'errore del decoder: {e}','err'); return
        if r.get('ok'):
            if r['hash'] in s.hashes:
                log(f"#{r['id']}: stessa immagine gia' ricevuta, scartata",'info'); hub.send('decodifica',dict(id=r['id'],fase='doppione')); return
            s.hashes.add(r['hash']); s.decoded_until=max(s.decoded_until,r['t1']-4)
            r['n']=len(s.received)+1; r['ora']=time.time(); r['snr_rx']=s.snr_rx.get(r['id']); s.received.append(r)
            log(f"#{r['id']}: IMMAGINE {r['n']} — {r['byte']}/{r['byte_tot']} byte verificati dal CRC, profilo {r['profilo']}, "
                f"offset {r['offset_hz']:+.2f} Hz, decodificata in {r['sec']} s",'ok')
            hub.send('immagine',r)
        else:
            log(f"#{r['id']}: nessuno strato verificato dal CRC ({r['sec']} s){' — '+r['errore'] if r.get('errore') else ''}",'warn')
            hub.send('decodifica',dict(id=r['id'],fase='fallita'))
        hub.send('stato',s.info(),keep=True)
    def run(s):
        hop=1200; last_ui=0.; acc=[]; tick=time.time(); sec_buf=[]; owed=0.
        while True:
            if not s.play or s.pos>=s.n:
                if s.play and s.pos>=s.n:
                    s.play=False; log('fine del file: passaggio terminato'); s.flush(); hub.send('stato',s.info(),keep=True)
                time.sleep(.05); tick=time.time(); owed=0.; continue
            now=time.time(); owed+=(now-tick)*FS*s.speed; tick=now
            if owed<hop: time.sleep(.02); continue
            owed=min(owed,FS*s.speed*2)                      # se la macchina e' lenta non accumula ritardo infinito
            while owed>=hop and s.pos+s.nfft<s.n:
                seg=s.x[s.pos:s.pos+s.nfft]*s.win; P=np.abs(np.fft.rfft(seg))**2
                acc.append(P); s.pos+=hop; owed-=hop
                sec_buf.append((P[s.ib].mean(),P[s.rb].mean()))
                if len(sec_buf)>=FS//hop: s.detect(sec_buf); sec_buf=[]
            if s.pos+s.nfft>=s.n: s.pos=s.n
            rows_per_s=25; group=max(1,int(round(FS*s.speed/hop/rows_per_s)))
            while len(acc)>=group:
                P=np.mean(acc[:group],0)[s.vis]; acc=acc[group:]
                al=1-np.exp(-group*hop/FS/2.)                 # integrazione ~2 s di audio: il segnale sotto il rumore diventa visibile
                s.avgP=P if s.avgP is None else (1-al)*s.avgP+al*P
                db=10*np.log10(s.avgP+1e-12); row=np.clip((db-np.median(db[:60]))*28+70,0,255).astype(np.uint8)
                hub.send('wf',dict(r=row.tolist(),t=round(s.pos/FS,2)))
            if now-last_ui>.5: last_ui=now; hub.send('stato',s.info(),keep=True)
    def floor(s,db):
        f=np.percentile(db,20); s._fl=f if not hasattr(s,'_fl') else .95*s._fl+.05*f; return s._fl
    def detect(s,sec):
        """rapporto potenza in banda PGD / banda di solo rumore, ogni secondo. Pavimento = 20o percentile degli ultimi 150 s
        (le trasmissioni occupano al piu' ~2/3 del tempo). Isteresi: 3 s sopra +2,5% per entrare, 4 s sotto +1,2% per uscire."""
        a=np.array(sec); r=a[:,0].mean()/(a[:,1].mean()+1e-20); s.ratio_hist.append(r); t=s.pos/FS
        h=s.ratio_hist[-150:]; floor=float(np.percentile(h,20)) if len(h)>=20 else float(np.min(h))
        sm=float(np.mean(s.ratio_hist[-6:])); exc=sm/floor-1; snr_est=10*np.log10(max(exc,1e-4)*2250/2500)
        hub.send('segnale',dict(t=round(t,1),eccesso=round(exc*100,2),snr=round(snr_est,1) if exc>.012 else None,stato=s.det_state))
        s.on=s.on+1 if exc>.025 else 0; s.off=s.off+1 if exc<.012 else 0
        if s.det_state=='segnale': s.seg_exc.append(r/floor-1)
        if s.det_state=='ricerca' and s.on>=3 and t>s.cool:
            s.det_state='segnale'; s.sig_t0=max(0.,t-10); s.seg_exc=list(np.array(s.ratio_hist[-10:])/floor-1); log(f'segnale rilevato a t={t:.0f} s: potenza in banda +{exc*100:.1f}% (SNR stimato {snr_est:+.1f} dB in 2500 Hz)','sig')
            hub.send('stato',s.info(),keep=True)
        elif s.det_state=='segnale' and (s.off>=4 or t-s.sig_t0>74):
            e=np.array(s.seg_exc[:-4] if len(s.seg_exc)>8 else s.seg_exc); e=e[e>np.percentile(e,25)] if len(e)>4 else e
            snr_m=10*np.log10(max(float(np.mean(e)),1e-4)*2250/2500)
            s.submit(s.sig_t0-4,t+2,f'segnale terminato, SNR medio stimato {snr_m:+.1f} dB',snr_rx=round(snr_m,1)); s.det_state='ricerca'; s.cool=t+3; s.win_end=t
            hub.send('stato',s.info(),keep=True)
        elif s.det_state=='ricerca' and t>70 and t-s.win_end>75 and t-70>s.decoded_until:
            s.win_end=t; s.submit(t-70,t,'ricerca cieca sotto la soglia del rivelatore')   # PGD funziona anche dove il rivelatore non vede nulla
    def flush(s):
        if s.det_state=='segnale': s.submit(s.sig_t0-5,s.n/FS,'fine file'); s.det_state='ricerca'

def rtlsdr_status():
    try:
        import rtlsdr  # noqa: F401
        return 'libreria presente: collega un dongle'
    except Exception: return 'non disponibile (nessun dongle / pyrtlsdr non installato)'

# ---------------------------------------------------------------- HTTP
ST=None
class Handler(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def _send(s,code,body,ctype):
        s.send_response(code); s.send_header('Content-Type',ctype); s.send_header('Content-Length',str(len(body))); s.send_header('Cache-Control','no-store'); s.end_headers(); s.wfile.write(body)
    def do_GET(s):
        p=s.path.split('?')[0]
        if p in('/','/index.html'): return s._send(200,open(os.path.join(UI,'index.html'),'rb').read(),'text/html; charset=utf-8')
        if p=='/api/stato': return s._send(200,json.dumps(ST.info()).encode(),'application/json')
        if p=='/api/ricevute': return s._send(200,json.dumps(ST.received).encode(),'application/json')
        if p=='/api/verifica':
            return s._send(200,json.dumps(ST.man or {}).encode(),'application/json')
        if p.startswith('/ricevute/'):
            f=os.path.join(OUT,os.path.basename(p))
            if os.path.exists(f): return s._send(200,open(f,'rb').read(),'image/png')
            return s._send(404,b'','text/plain')
        if p=='/events':
            s.send_response(200); s.send_header('Content-Type','text/event-stream'); s.send_header('Cache-Control','no-cache'); s.end_headers()
            q=hub.add()
            try:
                s.wfile.write(b'event: stato\ndata: '+json.dumps(ST.info()).encode()+b'\n\n')
                for r in ST.received: s.wfile.write(f"event: immagine\ndata: {json.dumps(r)}\n\n".encode())
                s.wfile.flush()
                while True:
                    try: ev=q.get(timeout=10)
                    except queue.Empty: ev=b': ping\n\n'
                    s.wfile.write(ev); s.wfile.flush()
            except Exception: pass
            finally: hub.drop(q)
            return
        s._send(404,b'non trovato','text/plain')
    def do_POST(s):
        if s.path=='/api/controllo':
            n=int(s.headers.get('Content-Length',0)); a=json.loads(s.rfile.read(n) or b'{}'); ST.control(a)
            return s._send(200,json.dumps(ST.info()).encode(),'application/json')
        s._send(404,b'','text/plain')

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--wav',default=os.path.join(H,'dati','passaggio_marte.wav'))
    ap.add_argument('--porta',type=int,default=8765); ap.add_argument('--decoder',type=int,default=2); ap.add_argument('--avvia',action='store_true')
    a=ap.parse_args()
    if not os.path.exists(a.wav): sys.exit(f'manca {a.wav}: crealo con simula_marte.py')
    global ST; ST=Station(a.wav,a.decoder)
    if a.avvia: ST.control(dict(azione='play'))
    print(f'PGD Ground Station su http://localhost:{a.porta}  (Ctrl-C per uscire)',flush=True)
    ThreadingHTTPServer(('127.0.0.1',a.porta),Handler).serve_forever()
if __name__=='__main__': main()
