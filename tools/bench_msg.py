#!/usr/bin/env python3
"""Test bench for short messages / authenticated commands (16 bytes in one 60 s frame).
  python tools/bench_msg.py AUTH SNR1,SNR2,.. CHANNELS [fade]
AUTH=1: HMAC command (profile 15); 0: CRC message (profile 14). SNR in 2500 Hz.
PGD_LISTEN=1: receiver that only searches the message profiles (--listen).
Prints the fraction of messages received, false accepts (wrong content accepted) and Eb/N0 per useful bit (128 bits)."""
import sys, os, time
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pgd'))
os.environ.setdefault('CIRRUS_TH', '1')
import modem as Mo, modem2 as M2, channel as C, gaps
if os.environ.get('PGD_LISTEN') == '1': M2.PROFS[:] = list(M2.MSGP)   # probe side: only message profiles
from multiprocessing import Pool
KEY = bytes(range(32))
def one(a):
    auth, snr, seed, fade = a
    Mo.KEY = KEY; rg = np.random.default_rng(seed + 100)
    cmd = bytes(rg.integers(65, 91, M2.CMD_MAX if auth else 15).astype(np.uint8)); ctr = int(rg.integers(1, 1 << 31)) if auth else None
    x = M2.transmit_msg(cmd, ctr, 5.)
    w = C.apply(x, snr, seed, df=np.random.default_rng(seed).uniform(-40, 40), ppm=np.random.default_rng(seed + 9).uniform(-40, 40),
                fade=(.001, .5) if fade else None)
    w = w / np.sqrt(np.mean(w ** 2)); t = time.time()
    try: gaps.receive_auto([w]); m = Mo.RX_MSG
    except Exception as e: m = None; print('ERR', repr(e)[:200], flush=True)
    ok = m is not None and M2.msg_parse(m[1], m[0] == 15) == (ctr, cmd)
    return snr, ok, (m is not None and not ok), time.time() - t
if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    auth = sys.argv[1] == '1'; snrs = [float(s) for s in sys.argv[2].split(',')]; seeds = int(sys.argv[3]); fade = 'fade' in sys.argv
    with Pool(int(os.environ.get('NP', os.cpu_count() or 4))) as p:
        res = p.map(one, [(auth, s, k, fade) for s in snrs for k in range(seeds)])
    T = Mo.NS * Mo.L / Mo.FB
    for s in snrs:
        R = [r for r in res if r[0] == s]; ebn0 = 10 * np.log10(10 ** (s / 10) * 2500 * T / 128)
        print(f'auth {int(auth)} SNR {s:+.1f}  received {np.mean([r[1] for r in R]):.2f}  false {sum(r[2] for r in R)}'
              f'  Eb/N0 {ebn0:+.2f} dB  {np.mean([r[3] for r in R]):.0f} s', flush=True)
