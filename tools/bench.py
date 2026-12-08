#!/usr/bin/env python3
"""Banco di prova del sistema completo (trasmettitore -> canale simulato -> ricevitore).
  python tools/bench.py TARGET MONO SNR1,SNR2,.. CANALI immagine.png [fade]
Per ogni SNR (in 2500 Hz): frazione di immagini complete, byte verificati, PSNR, Eb/N0 sull'energia totale.
Ogni canale ha offset di frequenza (+-40 Hz), deriva di clock (+-40 ppm) e inizio casuali.
PGD_TLM="testo": accoda la telemetria e conta i fotogrammi in cui arriva intatta.
Confronto con la codifica precedente: PGD_CODE=turbo PGD_FOLD=off python tools/bench.py ..."""
import sys, os, time
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')   # processi paralleli: niente BLAS multi-thread
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pgd'))
os.environ.setdefault('CIRRUS_TH', '1')
TLM = os.environ.get('PGD_TLM', '').encode()   # telemetria da accodare (PGD_TLM="T=21.4 V=7.9")
import source as S, modem as Mo, modem2 as M2, channel as C, gaps
from multiprocessing import Pool
def one(a):
    tg, mono, snr, seed, img, fade = a
    im = S.load(img); Mo.TLM = TLM
    x = M2.transmit(im, tg, 5., mono) if tg != -25 else M2.transmit_deep(im, 5.)
    tot = sum(Mo.SIZES)
    w = C.apply(x, snr, seed, df=np.random.default_rng(seed).uniform(-40, 40), ppm=np.random.default_rng(seed + 9).uniform(-40, 40),
                fade=(.001, .5) if fade else None)
    w = w / np.sqrt(np.mean(w ** 2)); t = time.time()
    try:
        r = gaps.receive_auto([w]); n, al = r[1], r[2]; ps = S.psnr(r[0], im) if r[0] is not None else 0
    except Exception as e:
        n, al, ps = 0, False, 0; print('ERR', repr(e)[:200], flush=True)
    return snr, seed, n, tot, al, ps, time.time() - t, bool(TLM) and Mo.RX_TLM_DATA == TLM
if __name__ == '__main__':
    if len(sys.argv) < 6: sys.exit(__doc__)
    tg = int(sys.argv[1]); mono = sys.argv[2] == '1'; snrs = [float(s) for s in sys.argv[3].split(',')]; seeds = int(sys.argv[4])
    img = sys.argv[5]; fade = 'fade' in sys.argv
    with Pool(int(os.environ.get('NP', os.cpu_count() or 4))) as p:
        res = p.map(one, [(tg, mono, s, k, img, fade) for s in snrs for k in range(seeds)])
    T = Mo.NS * Mo.L / Mo.FB
    for s in snrs:
        R = [r for r in res if r[0] == s]; tot = R[0][3]
        ebn0 = 10 * np.log10(10 ** (s / 10) * 2500 * T / (tot * 8))
        print(f'target {tg} mono {int(mono)} SNR {s:+.1f}  complete {np.mean([r[4] for r in R]):.2f}  bytes {np.mean([r[2] for r in R]):.0f}/{tot}'
              f'  PSNR {np.mean([r[5] for r in R]):.1f}  Eb/N0 {ebn0:+.2f} dB  {np.mean([r[6] for r in R]):.0f} s' + (f'  telemetria {np.mean([r[7] for r in R]):.2f}' if TLM else ''), flush=True)
