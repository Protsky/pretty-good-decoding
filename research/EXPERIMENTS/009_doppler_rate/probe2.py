import sys,os,time,numpy as np
code=os.path.abspath('code'); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(code,'..','..','..','BENCHMARKS'))
from bench import images, channels, gacq_gpu; gacq_gpu.install()
import modem2 as M2, gacq, channel as C
t_,dr,sd=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
im=images.load(images.names()[0]); x=M2.transmit(im,t_,5,True)
w=channels.apply(x,t_+3.,sd,cfo=14.,ppm=20.,drate=dr)
def dechirp(w,a):
    z=C.analytic(w); tt=np.arange(len(z))/12000; return np.real(z*np.exp(-1j*np.pi*a*tt**2))
for nb in (int(sys.argv[4]),):
  for a in np.arange(dr-.04,dr+.041,.01):
    t=time.time(); g=gacq.gacq_fast(dechirp(w,a),tuple(M2.PROFS),nb=nb); j=max(g,key=lambda k:g[k][0]); s=sorted(v[0] for v in g.values())
    print(nb,round(a,4),'prof',j,np.round(g[j],2),'2nd %.1f'%s[-2],'sec %.1f'%(time.time()-t),flush=True)
