"""Validazione end-to-end: stessi lavori del banco con aggancio su CPU e su GPU; i risultati devono coincidere.
Uso: python confronta_job.py <cartella-codice>"""
import sys, os, time
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bench import run, gacq_gpu
J=[dict(id='a',tag='t',img='astronaut',seed=1000,target=-20,mono=True,snr=-20.5),
   dict(id='b',tag='t',img='camera',seed=1002,target=-10,mono=True,snr=-10),
   dict(id='c',tag='t',img='chelsea',seed=2001,deep=True,passes=2,snr=-22.,target=-25),
   dict(id='d',tag='t',noise_only=True,seed=3000,target=0)]
A=[run.job(j) for j in J]; gacq_gpu.install(); B=[run.job(j) for j in J]
k=('bytes','alive','ok','psnr','ssim','err')
for a,b in zip(A,B):
    same=all(a.get(x)==b.get(x) for x in k); print(a['id'],'uguale' if same else 'DIVERSO',{x:a.get(x) for x in k[:4]},'| tempo CPU',a['sec'],'GPU',b['sec'])
