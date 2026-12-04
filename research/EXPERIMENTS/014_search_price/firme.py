"""H26: progetto delle firme del beacon. Il ricevitore somma i blocchi in modo non coerente (nb=6 blocchi da 10 periodi):
conta la somiglianza per blocco fra firme, max_k |<c_i,c_j>_k|/10, non quella su 60 chip.
Confronto: 64 firme casuali (beacon.py, rng 4242) contro un insieme scelto per ricerca locale che minimizza la somma su
coppie e blocchi di (correlazione)^2 (energia che una firma sbagliata 'raccoglie' dal segnale)."""
import numpy as np
J,C,nb=64,60,6; L=C//nb
def stats(X):
    B=X.reshape(J,nb,L); G=np.einsum('ikl,jkl->ijk',B,B)/L; iu=np.triu_indices(J,1); g=np.abs(G[iu])   # (coppie,nb)
    leak=(G[iu]**2).mean(1)            # frazione media di energia raccolta da una firma sbagliata
    return g.max(), leak.mean(), leak.max()
rng=np.random.default_rng(4242); R=rng.choice([-1.,1.],(J,C))
print('casuali : max|corr| per blocco %.2f, energia raccolta media %.3f, peggiore %.3f'%stats(R))
X=R.copy(); B=X.reshape(J,nb,L)
def cost(X):
    B=X.reshape(J,nb,L); G=np.einsum('ikl,jkl->ijk',B,B); return (G**2).sum()-J*nb*L*L
c=cost(X); r2=np.random.default_rng(1)
for it in range(60000):
    i,t=r2.integers(J),r2.integers(C); X[i,t]*=-1; c2=cost(X) if it%1==0 else 0
    if c2<=c: c=c2
    else: X[i,t]*=-1
print('progettate: max|corr| per blocco %.2f, energia raccolta media %.3f, peggiore %.3f'%stats(X))
np.save('firme64.npy',X)
