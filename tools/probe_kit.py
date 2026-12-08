#!/usr/bin/env python3
"""Probe pass test kit: turns real space pictures into the audio a probe would send, with telemetry,
so a phone can play the "probe" and a laptop can be the ground station.

  python tools/probe_kit.py OUTDIR [picture ...] [--target 0] [--mono] [--gap 8] [--key key.bin]
  python tools/probe_kit.py --check OUTDIR RECEIVED_PREFIX      compare what was decoded with what was sent

Without pictures it uses real space pictures that ship with scikit-image (no download):
two crops of the Hubble Deep Field (NASA/ESA), the lunar surface, and a NASA astronaut portrait.
Any other picture works too (e.g. from images.nasa.gov, which are public domain).

OUTDIR gets:
  pass.wav            every picture back to back with silent gaps: play this one on the phone
  NN_name.wav         the same transmissions one by one
  sent/NN_name.png    exactly what the probe sent (for comparison)
  manifest.json       the truth: picture, telemetry, start time in pass.wav (never used by the receiver)
With --key, the telemetry is authenticated (HMAC) and an uplink command is added (uplink_cmd.wav)."""
import sys, os, json, time
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pgd'))
import modem as Mo, modem2 as M2, source as S
from scipy.io import wavfile
from PIL import Image


def builtin():
    """real space pictures available offline: (name, RGB array)"""
    try: import skimage.data as d
    except ImportError: sys.exit('the built-in space pictures need scikit-image (pip install scikit-image), or pass your own pictures')
    h = d.hubble_deep_field()                                   # 872 x 1000, NASA/ESA
    moon = np.repeat(d.moon()[:, :, None], 3, 2)                # lunar surface
    return [('hubble_deep_field_a', h[:600, :600]), ('lunar_surface', moon),
            ('hubble_deep_field_b', h[272:, 400:]), ('nasa_astronaut', d.astronaut())]


def square(a):
    im = Image.fromarray(np.asarray(a, np.uint8)).convert('RGB'); w, h = im.size; m = min(w, h)
    return np.asarray(im.crop(((w - m) // 2, (h - m) // 2, (w + m) // 2, (h + m) // 2)).resize((S.SZ, S.SZ), Image.LANCZOS))


def opt(a, k, d):
    if k in a:
        i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    return d


def make(a):
    target = int(opt(a, '--target', '0')); gap = float(opt(a, '--gap', '8')); keyf = opt(a, '--key', None)
    mono = '--mono' in a; a = [x for x in a if x != '--mono']
    if not a or target not in M2.TARGETS[:6]: sys.exit(__doc__)
    out = a[0]; pics = [(os.path.splitext(os.path.basename(p))[0], np.asarray(Image.open(p).convert('RGB'))) for p in a[1:]] or builtin()
    os.makedirs(os.path.join(out, 'sent'), exist_ok=True)
    if keyf:
        import pgd as Ci
        Mo.KEY = Ci._load_key(keyf)
    room = None; rng = np.random.default_rng(int(time.time())); bat = 7.95; z = np.zeros(int(gap * Mo.FS)); parts = [z]
    man = dict(target=target, mono=mono, authenticated=bool(keyf), sample_rate=Mo.FS, frames=[]); t0 = time.time()
    for k, (name, arr) in enumerate(pics, 1):
        im = square(arr); tag = f'{k:02d}_{name}'
        Image.fromarray(im).save(os.path.join(out, 'sent', tag + '.png'))
        bat -= rng.uniform(.01, .04)
        tlm = f'PGD-1 IMG={k:02d} T+{int(t0) % 100000 + 70 * k} BAT={bat:.2f}V TEMP={rng.uniform(-31, -18):.0f}C'
        Mo.TLM = tlm.encode(); Mo.TLM_AUTH = bool(keyf)
        try: x = M2.transmit(im, target, 5., mono)
        except ValueError:                                       # telemetry longer than this profile's room: shorten it
            Mo.TLM = f'IMG={k:02d} BAT={bat:.2f}'.encode(); tlm = Mo.TLM.decode(); x = M2.transmit(im, target, 5., mono)
        start = sum(len(p) for p in parts) / Mo.FS
        w = np.r_[np.zeros(Mo.FS // 2), x, np.zeros(Mo.FS // 2)]; wr(os.path.join(out, tag + '.wav'), w)
        parts += [x, z]
        man['frames'].append(dict(n=k, picture=name, file=tag + '.wav', telemetry=tlm, start_s=round(start, 1), seconds=round(len(x) / Mo.FS, 1)))
        print(f'{tag:28s} telemetry "{tlm}"  {len(x) / Mo.FS:.0f} s')
    Mo.TLM = b''; Mo.TLM_AUTH = False
    p = np.concatenate(parts); wr(os.path.join(out, 'pass.wav'), p)
    if keyf:
        ctr = int(time.time()) % 1000000
        wr(os.path.join(out, 'uplink_cmd.wav'), np.r_[np.zeros(Mo.FS // 2), M2.transmit_msg(b'CAM ON', ctr, 5., 'cmd'), np.zeros(Mo.FS // 2)])
        man['uplink'] = dict(file='uplink_cmd.wav', command='CAM ON', counter=ctr)
        print(f'uplink_cmd.wav               authenticated command "CAM ON", counter {ctr}')
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
    print(f'pass.wav: {len(pics)} pictures, {len(p) / Mo.FS / 60:.1f} minutes -> play it on the phone')


def wr(p, w): wavfile.write(p, Mo.FS, (w / np.abs(w).max() * .9 * 32767).astype(np.int16))


def check(a):
    """compare decoded pictures (scan output PREFIX_N.png) with what was sent"""
    import glob
    out, pre = a[0], a[1]; man = json.load(open(os.path.join(out, 'manifest.json')))
    sent = {f['n']: np.asarray(Image.open(os.path.join(out, 'sent', f['file'][:-4] + '.png')), float) for f in man['frames']}
    got = sorted(glob.glob(pre + '_*.png'), key=lambda s: int(s.rsplit('_', 1)[1][:-4]) if s.rsplit('_', 1)[1][:-4].isdigit() else 0)
    if not got: sys.exit(f'no picture matches {pre}_*.png')
    used = set()
    for g in got:
        r = np.asarray(Image.open(g).convert('RGB'), float)
        best = max(sent, key=lambda n: S.psnr(r, sent[n]) if r.shape == sent[n].shape else -1)
        ps = S.psnr(r, sent[best]); used.add(best)
        print(f'{os.path.basename(g):24s} = frame {best} ({man["frames"][best - 1]["picture"]}), PSNR {ps:.1f} dB, sent telemetry "{man["frames"][best - 1]["telemetry"]}"')
    miss = [f['picture'] for f in man['frames'] if f['n'] not in used]
    print(f'{len(used)}/{len(sent)} pictures received' + (f'; missing: {", ".join(miss)}' if miss else ''))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--check'] and len(a) == 3: check(a[1:])
    elif a and not a[0].startswith('-'): make(a)
    else: sys.exit(__doc__)
