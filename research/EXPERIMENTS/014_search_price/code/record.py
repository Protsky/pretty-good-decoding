"""Uso: python record.py uscita.wav [secondi_max]\nRegistra in continuo su disco (RAW float32). Stop: Ctrl-C / SIGTERM / file <out>.stop: l'audio resta salvato."""
import sys,time,os,signal,numpy as np,sounddevice as sd
from scipy.io import wavfile
out=sys.argv[1]; mx=float(sys.argv[2]) if len(sys.argv)>2 else 300.; raw=out+'.raw'; fh=open(raw,'wb'); last=[np.zeros(0,np.float32)]; ov=[0]; stop=[False]
for s in(signal.SIGINT,signal.SIGTERM): signal.signal(s,lambda *a: stop.__setitem__(0,True))
def cb(d,n,t,s):
    if s: ov[0]+=1
    x=d[:,0].copy(); fh.write(x.tobytes()); last[0]=np.concatenate([last[0],x])[-48000:]
def lev(x): q=np.fft.rfftfreq(len(x),1/48000);A=abs(np.fft.rfft(x))**2/len(x)**2*2;return 10*np.log10(A[(q>375)&(q<2625)].sum()+1e-14)
i=None   # microfono predefinito del sistema
t0=time.time(); k=0
with sd.InputStream(device=i,channels=1,samplerate=48000,callback=cb,latency='high',blocksize=4096):
    print('IN ASCOLTO',flush=True)
    while time.time()-t0<mx and not stop[0] and not os.path.exists(out+'.stop'):
        time.sleep(1); k+=1
        if len(last[0])==48000: fh.flush(); print(k,'s livello in banda %.0f dBFS'%lev(last[0]),flush=True)
fh.close(); w=np.fromfile(raw,np.float32); wavfile.write(out,48000,w); os.remove(raw); print('SALVATO',round(len(w)/48000,1),'s overflow',ov[0],flush=True)
