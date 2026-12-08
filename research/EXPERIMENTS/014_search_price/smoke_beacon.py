import os,sys; os.environ['PGD_GPU']='1'
here=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x',os.path.abspath(os.path.join(here,'..','..','PRODUCT','pgd_next')),'x']; import run_beacon as R
for arm in ('joint','sep'):
    os.environ['ARM']=arm; j=[x for x in R.jobs() if x['id']=='b64_K1_-33.0_0'][0]; print(arm,R.job(j),flush=True)
