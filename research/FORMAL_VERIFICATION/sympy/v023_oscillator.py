"""V023 (O1): legge dell'oscillatore (Lean: Pgdproofs/OscillatorLaw.lean). Valori di sigma_y = PARAMETRI (le fonti sui
valori reali per USO/OCXO/TCXO sono in ricerca da un altro agente).
Comunanza (V023a/b): potenza coerente per blocco >= 1 - pi^2 (f_c sigma_y T_b)^2/3; perdita <= 1 dB se f_c sigma_y T_b <= c0,
c0 = sqrt(3(1-10^-0,1))/pi. Celle private (V023c): Mp >= 2 f_c sigma_y T_b."""
import numpy as np
fc=8.4e9; Tb=59.7/6; r=10**-.1
c0=np.sqrt(3*(1-r))/np.pi
print(f'c0 = {c0:.4f}  (perdita al confine: {-10*np.log10(1-np.pi**2*c0**2/3):.3f} dB)')
print(f'sigma_y massima per la comunanza con perdita <= 1 dB: {c0/(fc*Tb):.3e}  (deriva massima {c0/Tb*1e3:.2f} mHz)')
for sy in (1e-12,1e-10,1e-8):
    x=fc*sy*Tb; loss=1-np.pi**2*x**2/3
    print(f'sigma_y={sy:.0e}: deriva f_c*sigma_y = {fc*sy:.3g} Hz, f_c*sigma_y*T_b = {x:.3g} -> '
          + (f'comune, perdita {-10*np.log10(loss):.3f} dB' if x<=c0 else f'privata: Mp >= {int(np.ceil(2*x))} celle per passaggio'))
