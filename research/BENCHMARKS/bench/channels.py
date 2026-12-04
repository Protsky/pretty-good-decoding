"""Canali deterministici dal seme. SNR in 2500 Hz sulla potenza media."""
import numpy as np, channel as C
FS=12000
def watterson(z,paths,rng):
    """paths: lista (ritardo_s, guadagno_dB, doppler_spread_Hz) ; tap Rayleigh con spettro gaussiano (F.1487)"""
    n=len(z); out=np.zeros(n,complex); f=np.fft.fftfreq(n,1/FS); g0=sum(10**(g/10) for _,g,_ in paths)
    for d,g,ds in paths:
        gg=np.fft.ifft(np.fft.fft(rng.standard_normal(n)+1j*rng.standard_normal(n))*np.exp(-.5*(f/(ds/2))**2)); gg/=np.sqrt(np.mean(abs(gg)**2))
        out+=np.roll(z,int(round(d*FS)))*gg*np.sqrt(10**(g/10)/g0)
    return out
PRESETS={'awgn':None,'f1487_mq':[(0,0,.5),(.001,0,.5)],'f1487_mp':[(0,0,1.),(.002,0,1.)],'f1487_md':[(0,0,2.),(.004,0,2.)]}   # "moderate quiet/poor/disturbed" simili a CCIR
def apply(x,snr,seed,kind='awgn',cfo=0.,ppm=0.,pad=True,impulsive=0.,lose=0,drate=0.):
    """drate: velocita' del Doppler in Hz/s (frequenza istantanea cfo + drate*t, t dall'inizio della registrazione). Default 0 = come prima."""
    r=np.random.default_rng(seed); p=np.mean(x**2); z=C.analytic(x)
    if PRESETS.get(kind): z=watterson(z,PRESETS[kind],r)
    if pad: z=np.concatenate([np.zeros(int(r.uniform(.5,4)*FS)),z,np.zeros(FS)])
    if ppm:
        from scipy.ndimage import map_coordinates
        t=np.arange(int(len(z)/(1+ppm*1e-6)))*(1+ppm*1e-6); z=map_coordinates(z.real,[t],order=5)+1j*map_coordinates(z.imag,[t],order=5)
    if drate: tt=np.arange(len(z))/FS; y=np.real(z*np.exp(2j*np.pi*(cfo*tt+.5*drate*tt**2)))
    else: y=np.real(z*np.exp(2j*np.pi*cfo*np.arange(len(z))/FS))       # formula originale (risultati gia' registrati bit-identici)
    s=np.sqrt(p/10**(snr/10)*(FS/2)/2500); nz=s*r.standard_normal(len(y))
    if impulsive:   # Middleton classe A semplificato: frazione 'impulsive' di campioni con varianza x100
        m=r.random(len(y))<impulsive; nz[m]*=10.
    y=y+nz
    if lose:   # Gilbert-Elliott semplificato: 'lose' perdite di 5-60 ms
        k=np.ones(len(y),bool)
        for q in r.uniform(3,len(y)/FS-3,lose): L=int(r.uniform(.005,.06)*FS); k[int(q*FS):int(q*FS)+L]=0
        y=y[k]
    return y
