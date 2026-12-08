"""H25/H26: beacon con messaggio nella firma. Tutta la potenza nel pilota periodico (PT), firma = una di J sequenze ±1
su 60 periodi (casuali, rng 4242, come le firme dei profili). Il messaggio (log2 J bit) e' l'indice della firma.
Trasmettitore come modem.transmit senza dati; ricevitore: aggancio per registrazione e somma (A, come eqlong.vote) oppure
congiunto con tempi noti (B, jacq.joint_known)."""
import numpy as np, modem as Mo, modem2 as M2
from modem import NS,N,CP,PER,PT,FB,FS,FC,RO
def covers(J): return np.random.default_rng(4242).choice([-1.,1.],(J,NS//PER))
def use(J):
    """sostituisce le firme note al ricevitore con le J firme del beacon"""
    M2.COVS=covers(J); M2.PROFS=list(range(J)); return M2.PROFS
def tx(m,J):
    c=covers(J)[m]; x=(np.tile(PT,(NS//PER,1)).reshape(NS//PER,PER,N)*c[:,None,None]).reshape(NS,N)
    bb=np.concatenate([x[:,-CP:],x],1).ravel()
    bb=np.concatenate([np.zeros(64),bb,np.zeros(64)]); n0=len(bb); n0+=(3-n0%3)%3; bb=np.resize(np.concatenate([bb,np.zeros(3)]),n0)
    U=16*n0//3; X=np.fft.fft(bb); f=np.fft.fftfreq(U,1/FS); k=np.round(f*n0/FB).astype(int)
    F=np.where(np.abs(f)<=FB/2*(1+RO),X[k%n0],0)*Mo.rrc(f); z=np.fft.ifft(F)*U/n0
    return np.real(z*np.exp(2j*np.pi*FC*np.arange(U)/FS))*np.sqrt(2)
