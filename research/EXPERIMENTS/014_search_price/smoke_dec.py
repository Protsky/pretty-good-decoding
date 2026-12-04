import os,sys,time; os.environ['PGD_GPU']='1'; os.environ['ARM']='noto'
here=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x',os.path.join(here,'code'),'x']; import run_dec as R
j=[x for x in R.jobs() if x['id']=='p0.15_-29.0_0'][0]; import eqlong
r=R.job3(j); print(r, getattr(eqlong,'_log',None),flush=True)
