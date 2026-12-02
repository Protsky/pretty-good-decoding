import numpy as np
from modem import FS
def awgn(x,snr,rng,bw=2500):
    """SNR in 2500 Hz (convenzione radioamatoriale)"""
    p=np.mean(x**2); s=np.sqrt(p/10**(snr/10)*(FS/2)/bw); return s
def analytic(x):
    n=len(x); X=np.fft.fft(x); X[n//2+1:]=0; X[1:n//2]*=2; return np.fft.ifft(X)
def apply(x,snr,seed=0,df=0,ppm=0,fade=None,delay=None,pad=True):
    rng=np.random.default_rng(seed); p=np.mean(x**2); z=analytic(x)
    if fade:   # Watterson: 2 percorsi Rayleigh, (ritardo_s, doppler_Hz)
        dl,dp=fade; n=len(z); k=int(dl*FS); out=0
        for j in range(2):
            g=np.fft.fft(rng.standard_normal(n)+1j*rng.standard_normal(n)); f=np.fft.fftfreq(n,1/FS)
            g=np.fft.ifft(g*np.exp(-.5*(f/(dp/2))**2)); g/=np.sqrt(np.mean(abs(g)**2))
            out=out+np.roll(z,j*k)*g/np.sqrt(2)
        z=out
    if pad: z=np.concatenate([np.zeros(int(rng.uniform(.5,4)*FS)),z,np.zeros(FS)])
    if ppm:
        from scipy.ndimage import map_coordinates
        t=np.arange(int(len(z)/(1+ppm*1e-6)))*(1+ppm*1e-6); z=map_coordinates(z.real,[t],order=5)+1j*map_coordinates(z.imag,[t],order=5)
    y=np.real(z*np.exp(2j*np.pi*df*np.arange(len(z))/FS))
    s=np.sqrt(p/10**(snr/10)*(FS/2)/2500); return y+s*rng.standard_normal(len(y))
