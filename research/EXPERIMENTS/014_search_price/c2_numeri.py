"""C2 applicata ai numeri misurati/modellati (stima, da confermare):
 a (aggancio congiunto, modello B): soglia p*S*sqrt(K) costante; dal modello B a p=0,15, K=8: S=-34,4 dB.
 a (aggancio separato, modello A): non segue sqrt(K); uso la soglia del modello A a ogni K.
 b (dati): (1-p)*S*K costante; dall'iter. 7: p=0,15, K=8, soglia ~ -27,6 dB (se il limite e' la decodifica)."""
import numpy as np
db=lambda x:10*np.log10(x); li=lambda d:10**(d/10)
a=.15*li(-34.4)*np.sqrt(8); b=.85*li(-27.6)*8
print(f'a={a:.3e}  b={b:.3e}')
A={1:-28.2,2:-28.79,4:-29.16,8:-29.56,16:-29.89,32:-30.19,64:-30.5}     # modello A, p=0,15
for K in (1,2,4,8,16,32,64):
    pB=a*np.sqrt(K)/(a*np.sqrt(K)+b); SB=(a*np.sqrt(K)+b)/K
    aA=.15*li(A[K])                                                     # p*S alla soglia del modello A
    ps=np.linspace(.005,.6,2000); SA=np.maximum(aA/ps,b/((1-ps)*K)); i=SA.argmin()
    print(f'K={K:2d}  congiunto: p*={pB:.3f} S*={db(SB):6.2f} dB | separato: p*={ps[i]:.3f} S*={db(SA[i]):6.2f} dB | guadagno {db(SA[i])-db(SB):.2f} dB')
