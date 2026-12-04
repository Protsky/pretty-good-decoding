import os,sys; os.environ['PGD_GPU']='1'; os.environ['ARM']='joint'
sys.argv=['x',os.path.abspath('../../PRODUCT/pgd_next'),'x']; import run_joint as R
for jid in ('p0.15_K8_o-4_0','p0.15_K8_o-8_0','rumore_K2_0'):
    j=[x for x in R.jobs() if x['id']==jid][0]; print(R.job(j),flush=True)
