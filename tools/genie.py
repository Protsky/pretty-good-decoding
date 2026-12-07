#!/usr/bin/env python3
"""Soglia del solo codice di canale (sincronismo e canale noti, rumore gaussiano), per profilo e strato.
  python tools/genie.py PROFILO STRATO EbN0_1,EbN0_2,.. PROVE
Eb/N0 riferito all'energia totale trasmessa (pilota e prefisso inclusi), come in bench.py.
PGD_CODE=turbo per il codice precedente."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pgd'))
import modem as Mo, modem2 as M2
from multiprocessing import Pool
def run(a):
    prof, l, ebn0, seed = a
    M2.setp(prof); b = Mo.SIZES[l]; k = (b + 4) * 8; rng = np.random.default_rng(seed)
    raw = rng.integers(0, 256, b).astype(np.uint8).tobytes(); bits = np.unpackbits(Mo.pack(raw)); X = Mo.layer_syms(bits, l)
    n0 = Mo.NS * Mo.L / (10 ** (ebn0 / 10) * sum(Mo.SIZES) * 8)
    Y = np.sqrt(Mo.A_L[l]) * X + np.sqrt(n0 / 2) * (rng.standard_normal(X.shape) + 1j * rng.standard_normal(X.shape))
    oth = sum(Mo.A_L[l + 1:]) + Mo.A_AN
    q = np.empty(Mo.M); q[::2] = Y.real.ravel(); q[1::2] = Y.imag.ravel(); D = q * 2 * np.sqrt(Mo.A_L[l] / 2) / ((n0 + oth) / 2)
    pi, pm, sg = Mo.perms(l, k); h, ok = Mo.fec_dec((D * sg)[pm], l, b)
    return ebn0, int(ok and np.array_equal(h ^ Mo.scr(l, k), bits))
if __name__ == '__main__':
    if len(sys.argv) < 5: sys.exit(__doc__)
    prof = int(sys.argv[1]); l = int(sys.argv[2]); es = [float(x) for x in sys.argv[3].split(',')]; ns = int(sys.argv[4])
    M2.setp(prof); print('code', Mo.CODE, 'sizes', Mo.SIZES, 'layer', l)
    with Pool(os.cpu_count() or 4) as p: R = p.map(run, [(prof, l, e, s) for e in es for s in range(ns)])
    for e in es: print(f'Eb/N0 {e:+.2f}  ok {np.mean([r[1] for r in R if r[0] == e]):.2f}')
