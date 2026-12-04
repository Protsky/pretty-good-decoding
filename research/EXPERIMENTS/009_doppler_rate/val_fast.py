"""Confronto stima v1 (lenta) e v2 (veloce) della velocita' del Doppler sugli stessi segnali di run_rate (semi 4000+s).
Uso: python val_fast.py <target> <drate> <seme> [v1]"""
import sys,os,time,numpy as np
code=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'code')); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(code,'..','..','..','BENCHMARKS'))
from bench import images, channels, gacq_gpu; gacq_gpu.install()
import modem2 as M2, rate
t_,dr,s=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
im=images.load(images.names()[s%len(images.names())]); x=M2.transmit(im,t_,5,True)
w=channels.apply(x,t_+3.,(4000+s)*100,'awgn',cfo=14.,ppm=20.,drate=dr)
t=time.time(); a2,d2=rate.estimate2(w); t2=time.time()-t
out=dict(target=t_,drate=dr,seed=s,a2=a2,f2=round(d2['f'],3),q2=round(d2['coarse_q'],2),sec2=round(t2,1))
if len(sys.argv)>4:
    t=time.time(); a1,d1=rate.estimate(w); out.update(a1=a1,q1=round(d1['coarse_q'],2),sec1=round(time.time()-t,1))
print(out,flush=True)
