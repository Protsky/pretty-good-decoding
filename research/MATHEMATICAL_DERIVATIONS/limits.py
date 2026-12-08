"""Calcoli di riferimento per l'audit CIRRUS v3 -> v4 (analitici, nessun modem eseguito tranne la misura di clipping)."""
import numpy as np, sys
from scipy.stats import norm
from scipy.special import erfcinv
# --- BI-AWGN: capacita' e dispersione (Polyanskiy-Poor-Verdu 2010), per uso reale (1 dof)
gx,gw=np.polynomial.hermite_e.hermegauss(200); gw=gw/gw.sum()
def biawgn(s):   # s = Es/N0 per dof reale (simbolo +-1, rumore var 1/(2s)?) -> usiamo SNR reale = 1/sigma^2
    sig=1/np.sqrt(s); y=1+sig*gx; i=1-np.log2(1+np.exp(-2*y/sig**2)); C=(gw*i).sum(); V=(gw*(i-C)**2).sum(); return C,V
def na_rate(n,s,eps):
    C,V=biawgn(s); return C-np.sqrt(V/n)*norm.isf(eps)+np.log2(n)/(2*n)
def ebn0_needed(k,n,eps):
    lo,hi=-6.,6.
    for _ in range(60):
        m=(lo+hi)/2; s=10**(m/10)*k/n      # Eb/N0 -> Es/N0 per dof reale: Es/N0 = R*Eb/N0 ; SNR reale = 2Es/N0
        if na_rate(n,2*s,eps)*n>=k: hi=m
        else: lo=m
    return hi
M=2*256*480
print('== Lunghezza finita (approssimazione normale BI-AWGN, PPV 2010), eps=1e-2 ==')
for k in(896,1784,3568,8920,32000):
    for n in(6*(k+4),M):
        print(f'k={k:6d} n={n:7d} R={k/n:.4f}  Eb/N0 necessario = {ebn0_needed(k,n,1e-2):+.2f} dB   (limite asintotico BI-AWGN a quel tasso: {ebn0_needed(10**7,int(10**7*n/k),0.5):+.2f} dB)')
print('turbo misurato (tt.py, FER<=3%, tasso 1/30): k=896 ~ +0.2 dB; k=3232 ~ -0.2 dB; k=8920 ~ -0.2 dB  [misura v3, pochi frame]')
# --- bilancio delle perdite per profilo
print('\n== Bilancio perdite (dB) dalla configurazione v3 ==')
cp=10*np.log10(280/256); rr=10*np.log10(1.06)
for nm,ap in(('profilo 0 dB (pilota 6%)',.06),('profilo -20 (10%)',.10),('profondo (30%)',.30)):
    print(f'{nm:28s} prefisso ciclico {cp:.2f} | pilota {10*np.log10(1/(1-ap)):.2f} | roll-off RRC (banda occupata vs 2250) {rr:.2f} (non e potenza persa)')
# --- capacita' vs banda a potenza fissata (SNR definito in 2500 Hz)
print('\n== Capacita AWGN a potenza fissa, banda 2250 vs 1200 Hz (SNR riferito a 2500 Hz) ==')
for snr in(-30,-20,-10,0,10):
    P_N0=10**(snr/10)*2500
    c1=2250*np.log2(1+P_N0/2250); c2=1200*np.log2(1+P_N0/1200)
    print(f'SNR {snr:+3d} dB  C(2250)={c1:8.1f} b/s  C(1200)={c2:8.1f} b/s  perdita {100*(1-c2/c1):5.1f}%   bit in 60 s (2250): {c1*60:9.0f}')
# --- CRB frequenza/fase/tempo per pilota coerente di durata T
print('\n== Limiti di Cramer-Rao (pilota coerente su T=59.7 s), stimatore congiunto frequenza ==')
T=480*280/2250
for snr,a in((-20,.10),(-27,.30),(-29,.30),(-10,.10),(0,.06)):
    EpN0=a*10**(snr/10)*2500*T                      # energia del pilota / N0
    sf=np.sqrt(6/((2*np.pi)**2*EpN0*T**2))          # Rife-Boorstyn (N grande): var(f)=6/((2pi)^2 * Ep/N0 * T^2)
    Brms=2250/np.sqrt(12)                            # banda rms ~ spettro piatto
    st=np.sqrt(1/(8*np.pi**2*Brms**2*EpN0))
    print(f'SNR {snr:+3d} dB, pilota {a:.0%}: Ep/N0={10*np.log10(EpN0):5.1f} dB  sigma_f >= {sf*1e3:.3f} mHz  sigma_tempo >= {st*1e6:.1f} us')
# --- acquisizione: celle di ricerca e soglia
print('\n== Ricerca globale (gacq_fast): ipotesi ==')
df=1/(480*280/2250/6); nf=int(120/(.06)); nt=int(5*2250*2); npp=11; nprof=13
Mc=nf*nt*npp*nprof; print(f'frequenze ~{nf}, ritardi ~{nt}, ppm {npp}, profili {nprof} -> ~{Mc:.2e} ipotesi')
# soglia: somma di 6 blocchi non coerenti (chi2 con 12 gdl); P_fa totale 1e-3
from scipy.stats import chi2, ncx2
thr=chi2.isf(1e-3/Mc,12)
for snr,a in((-27,.30),(-28,.30),(-29,.30),(-30,.30),(-31,.30),(-26,.10),(-24,.10)):
    EpN0=a*10**(snr/10)*2500*T; lam=2*EpN0          # energia totale distribuita sui 6 blocchi coerenti
    pd=ncx2.sf(thr,12,lam); print(f'SNR {snr:+3d}, pilota {a:.0%}: Ep/N0={10*np.log10(EpN0):5.1f} dB  P(rivelazione) ~ {pd:.2f}')
for K in(1,4,8,16):   # stesso, ma ricerca congiunta su K passaggi con frequenza/deriva comuni e calendario noto
    Mk=Mc; thrK=chi2.isf(1e-3/Mk,12*K)
    print(' passaggi congiunti K=%d (stesse incognite):'%K,[f'{s}:{ncx2.sf(thrK,12*K,2*K*.3*10**(s/10)*2500*T):.2f}' for s in(-29,-30,-31,-32,-33)])

print('\n== Divario end-to-end per profilo mono (soglia misurata, payload utile) ==')
T=480*280/2250; nd=int(2*2250*T)
for snr,B in((-20,133),(-10,1524),(-5,4509),(0,11940),(5,26172)):
    PN0=10**(snr/10)*2500; bits=B*8; ebn0=10*np.log10(PN0*T/bits); R=bits/nd
    lim=ebn0_needed(bits,nd,1e-2)
    # limite gaussiano (non binario) a quell'efficienza spettrale: Eb/N0 >= (2^(2R)-1)/(2R)
    gl=10*np.log10((2**(2*R)-1)/(2*R))
    print(f'SNR {snr:+3d} dB, {B:6d} B: Eb/N0 utile {ebn0:+.2f} dB | limite BI-AWGN a lunghezza finita {lim:+.2f} | limite Shannon gaussiano {gl:+.2f} | divario {ebn0-lim:.2f} dB')
