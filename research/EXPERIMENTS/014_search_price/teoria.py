"""T1 'prezzo della ricerca': previsione teorica della soglia d'aggancio dei profili profondi e confronto con le misure (iter. 7).
Modello: statistica a blocchi non coerente; nb blocchi per passaggio, K passaggi, M celle di ricerca (frequenza x ppm x ritardo)
per profilo, J profili. Unita': rumore di ogni blocco = esponenziale di media 1; il segnale aggiunge E_blk/N0 per blocco.
E_pil/N0 per passaggio = p * S * 2500 * T  (S definito in 2500 Hz come in bench/channels.py, p = frazione di potenza del pilota).
Due ricevitori:
 A 'somma dei massimi' (come eqlong.vote oggi): per ogni passaggio e profilo il massimo sulle M celle, poi somma sui passaggi.
 B 'congiunto ideale': incognite comuni ai passaggi (una sola ricerca su M celle della somma dei K passaggi).
Perdita di griglia: passo 0,06 Hz su blocchi da T/nb s -> scarto <= 0,03 Hz (media su scarto uniforme)."""
import numpy as np
from scipy import stats
T=59.7; NB=6; J=18; rng=np.random.default_rng(1)
def grid_loss(nb=NB,step=.06):
    d=rng.uniform(-step/2,step/2,20000); x=d*T/nb; return float(np.mean(np.sinc(x)**2))
def p_success(snr_db,p,K,M,model,trials=4000,nb=NB):
    lam=p*10**(snr_db/10)*2500*T*grid_loss(nb)/nb     # E_blk/N0 per blocco
    G=stats.gamma(nb)                                  # somma di nb esponenziali (rumore in una cella, un passaggio)
    def noise_max(m,size): return G.ppf(rng.uniform(size=size)**(1/m))
    if model=='A':
        sig=stats.ncx2(2*nb,2*nb*lam).rvs((trials,K),random_state=rng)/2      # cella giusta
        own=np.maximum(sig,noise_max(M-1,(trials,K))).sum(1)                  # massimo del profilo giusto in ogni passaggio
        oth=noise_max(M,(trials,K,J-1)).sum(1).max(1)                         # profili sbagliati
        return float(np.mean(own>oth))
    sig=stats.ncx2(2*nb*K,2*nb*K*lam).rvs(trials,random_state=rng)/2
    oth=stats.gamma(nb*K).ppf(rng.uniform(size=trials)**(1/(M*J)))
    return float(np.mean(sig>oth))
if __name__=='__main__':
    print('perdita di griglia (nb=6, 0,06 Hz): %.2f dB'%(10*np.log10(grid_loss())))
    meas={(.15,-27):11/12,(.15,-28):2/12,(.30,-28):12/12,(.30,-27):12/12,(.30,-26):12/12,(.15,-26):12/12}
    for M in (1e6,1e8,1e10):
        print(f'--- M={M:.0e}')
        for (p,s),m in sorted(meas.items()):
            print(f'p={p} {s} dB K=8: misura {m:.2f} | A {p_success(s,p,8,M,"A"):.2f} | B {p_success(s,p,8,M,"B"):.2f}')
    # soglia (50%) del modello A e B a p=0,15 K=8
    for mod in 'AB':
        for M in (1e8,1e10):
            ss=np.arange(-36,-24,.25); ps=[p_success(s,.15,8,M,mod,1500) for s in ss]; i=int(np.argmax(np.array(ps)>=.5))
            print(f'soglia 50% modello {mod} M={M:.0e}: {ss[i]:.2f} dB (misura ~ -27,6 dB)')

def p_success_C(snr_db,p,K,Md,Mc,trials=3000,nb=NB):
    """C 'congiunto realistico': frequenza, ppm e profilo comuni ai passaggi (Mc celle x J profili), ritardo proprio
    per passaggio (Md celle). Per ogni cella comune: somma sui passaggi del massimo sui ritardi."""
    lam=p*10**(snr_db/10)*2500*T*grid_loss(nb)/nb; G=stats.gamma(nb)
    u=rng.uniform(size=200000)**(1/Md); mx=G.ppf(u); mu,sd=mx.mean(),mx.std()       # massimo di Md celle di rumore
    sig=stats.ncx2(2*nb,2*nb*lam).rvs((trials,K),random_state=rng)/2
    own=np.maximum(sig,G.ppf(rng.uniform(size=(trials,K))**(1/(Md-1)))).sum(1)
    N=Mc*J-1; oth=K*mu+np.sqrt(K)*sd*stats.norm.ppf(rng.uniform(size=trials)**(1/N))  # max di N somme ~ normali
    return float(np.mean(own>oth))
if __name__=='__main__':
    for K in (2,4,8,16):
        out=[]
        for name,f in (('A',lambda s:p_success(s,.15,K,2e4*2.2e4,'A',1500)),('C',lambda s:p_success_C(s,.15,K,2e4,2.2e4)),('B',lambda s:p_success(s,.15,K,2e4*2.2e4,'B',1500))):
            ss=np.arange(-40,-18,.25); i=next(i for i,s in enumerate(ss) if f(s)>=.5); out.append(f'{name} {ss[i]:.2f}')
        print(f'p=0,15 K={K}: soglia 50% ->',' | '.join(out),flush=True)
