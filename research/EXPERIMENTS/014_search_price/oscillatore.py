"""Congettura O1 (legge dell'oscillatore per l'accumulo di piu' passaggi): fra due passaggi la frequenza dell'oscillatore
di bordo deriva di circa f_c*sigma_y(tau) (deviazione di Allan sull'intervallo tau fra passaggi). Se la deriva e' minore
della risoluzione di un blocco (1/T_b), la frequenza e' COMUNE fra i passaggi; altrimenti diventa incertezza PRIVATA con
Mp ~ 2*f_c*sigma_y*T_b celle per passaggio, e per C1g il guadagno di K passaggi si riduce.
Valori di sigma_y: PARAMETRI ILLUSTRATIVI per classi di oscillatore (ordini di grandezza da verificare su fonti).
Guadagno 1->64 passaggi dal modello C (c1g.py): Mp=2: 8,1 dB; 100: 4,5 dB; 2e4: 3,1 dB (interpolato in log Mp)."""
import numpy as np
fc=8.4e9; Tb=59.7/6
G=np.array([[np.log10(2),8.1],[2,4.5],[np.log10(2e4),3.1]])
def gain(Mp): return float(np.interp(np.log10(max(Mp,2)),G[:,0],G[:,1]))
for nome,sy in (('oscillatore ultra-stabile (USO)',1e-12),('OCXO',1e-10),('TCXO (CubeSat)',1e-8),('XO non compensato',1e-6)):
    df=fc*sy; Mp=max(1.,2*df*Tb)
    print(f'{nome:32s} sigma_y {sy:.0e}: deriva fra passaggi {df:10.4f} Hz -> celle private Mp ~ {Mp:9.1f} -> guadagno 1->64 passaggi ~ {gain(Mp):.1f} dB',flush=True)
