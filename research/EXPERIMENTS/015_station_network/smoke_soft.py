import os,sys; os.environ['PGD_GPU']='1'; os.environ['ARM']='priv_soft'
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here); sys.argv=['x',os.path.abspath(os.path.join(here,'..','..','PRODUCT','pgd_next')),'x']; import run_net as R
for jid in ('N2_o-4_0','N2_o-4_1'):
    j=[x for x in R.jobs() if x['id']==jid][0]; print(R.job(j),flush=True)
