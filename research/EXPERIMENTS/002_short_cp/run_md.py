import sys, os
sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2]]
code=os.path.abspath(sys.argv[1]); sys.path.insert(0,code); os.chdir(code)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','BENCHMARKS'))
from bench import images, run
def jobs():
    N=images.names(); return [dict(id=f'fadmd_strati0_{s}',tag='fadmd_strati0',img=N[s%len(N)],seed=1000+s,target=0,snr=3.,kind='f1487_md') for s in range(int(os.environ.get("NSEED","12")))]
if __name__=='__main__': run.run(jobs(),sys.argv[2],procs=int(os.environ.get('PROCS','3')))
