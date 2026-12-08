"""V018: soglia certificata del beacon (Lean: Pgdproofs/BeaconCert.lean), numeri del progetto.
M = 2001 freq x 11 ppm x 200 ritardi (tempi noti), J = 2^B, eps = 1e-3, nb = 6 blocchi per registrazione, T = 59,7 s,
K registrazioni a incognite comuni: n = nb*K. lam_cert = max(lam*(n, log(2MJ/eps)), lam_G(n, log(2/eps), c=2)) (E_blk/N0),
C/N0* = lam_cert*nb/T (Hz) -> dB-Hz. Confronto: Monte Carlo del modello (h26.py, K=1, J=64, 90%: -0,85 dB-Hz) e misura
(beacon J=64 K=1, 50% a ~-35,5 dB in 2500 Hz = ~-1,5 dB-Hz)."""
import numpy as np
def lstar(n,L): return (2*L+np.sqrt(4*L**2+8*n*L))/n
def lamG(n,L,c): return (4*c*L+np.sqrt(16*c**2*L**2+8*n*L))/n
M=2001*11*200; eps=1e-3; nb=6; T=59.7; l2=np.log(2/eps)
print(' B   K   L      lam*     lamG     lam_cert  C/N0* (dB-Hz)')
cert={}
for B in (1,6,12):
    for K in (1,4,16,64):
        n=nb*K; L=np.log(2*M*2**B/eps); a,g=lstar(n,L),lamG(n,l2,2); lc=max(a,g); c=10*np.log10(lc*nb/T); cert[(B,K)]=c
        print(f'{B:2d} {K:3d}  {L:5.2f}  {a:7.3f}  {g:7.3f}  {lc:7.3f}   {c:6.2f}')
print(f'B=6, K=1: certificato {cert[(6,1)]:.2f} dB-Hz; Monte Carlo del modello (90%) -0,85 -> prudenza {cert[(6,1)]+0.85:.2f} dB; '
      f'misura (50%) ~-1,5 -> prudenza {cert[(6,1)]+1.5:.2f} dB')
print('costo marginale dei bit (V018d): per bit <= 10 log10(1 + log 2/L0), L0 = log(2M/eps) =',round(np.log(2*M/eps),2),
      '->',round(10*np.log10(1+np.log(2)/np.log(2*M/eps)),3),'dB per bit')
for K in (1,4,16,64): print(f'  K={K:2d}: da 1 a 12 bit la soglia certificata sale di {cert[(12,K)]-cert[(1,K)]:.2f} dB (limite V018d: {10*np.log10(1+11*np.log(2)/np.log(2*M*2/eps)):.2f} dB)')
