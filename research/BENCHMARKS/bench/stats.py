import numpy as np
from scipy.stats import norm, binomtest, wilcoxon
def wilson(k,n,a=.05):
    if n==0: return (np.nan,np.nan)
    z=norm.isf(a/2); p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (c-h,c+h)
def mcnemar(a,b):
    """a,b: liste booleane appaiate. p esatto sulle discordanze"""
    a=np.asarray(a,bool); b=np.asarray(b,bool); n01=int((~a&b).sum()); n10=int((a&~b).sum())
    return n01,n10,(binomtest(n01,n01+n10,.5).pvalue if n01+n10 else 1.)
def paired(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); d=y-x; d=d[np.isfinite(d)]
    if len(d)<5 or np.all(d==0): return float(np.mean(d)) if len(d) else np.nan,1.
    return float(np.mean(d)),float(wilcoxon(d).pvalue)
