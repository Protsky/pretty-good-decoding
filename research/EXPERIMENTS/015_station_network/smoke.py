import os,sys; os.environ['PGD_GPU']='1'
here=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x',os.path.abspath(os.path.join(here,'..','..','PRODUCT','pgd_next')),'x']; import run_net as R
for arm in ('com_joint','priv_sep'):
    os.environ['ARM']=arm; j=[x for x in R.jobs() if x['id']=='N2_o0_0'][0]; print(arm,R.job(j),flush=True)
