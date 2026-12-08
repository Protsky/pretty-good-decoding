"""Tests: python -m pytest tests  (about 10 minutes; the end-to-end ones run the whole link)."""
import os, sys
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pgd'))
import numpy as np, pytest
import modem as Mo, modem2 as M2, polar as Pl, channel as C

KEY = bytes(range(32))

@pytest.fixture(autouse=True)
def clean_state():
    Mo.KEY = None; Mo.TLM = b''; Mo.TLM_AUTH = False; Mo.TX_DOM = 'cmd'; M2.setp(0); yield; Mo.KEY = None; Mo.TLM = b''; Mo.TLM_AUTH = False

def test_polar_clean_roundtrip():
    rg = np.random.default_rng(0)
    for k in (160, 1200):
        bits = rg.integers(0, 2, k); c = Mo.fec_enc(bits); h, _ = Mo.fec_dec(8. * c, 0, k // 8 - 4)
        assert np.array_equal(h, bits)

def test_crc_and_telemetry_flag():
    raw = bytes(range(28)); p = Mo.pack(raw, 0).tobytes()
    assert Mo.crc_chk(p, 28, 0) and not Mo.RX_TLM
    Mo.TLM = b'x'; p2 = Mo.pack(raw, 0).tobytes()
    assert p2 != p and Mo.crc_chk(p2, 28, 0) and Mo.RX_TLM
    assert not Mo.crc_chk(p2, 28, 1)                    # the telemetry seed is valid on layer 0 only
    bad = bytearray(p); bad[3] ^= 4; assert not Mo.crc_chk(bytes(bad), 28, 0)

def test_split():
    Mo.RX_TLM = True; assert Mo.split(b'\x03abcIMG') == (b'abc', b'IMG')
    assert Mo.split(b'\x09ab') == (None, b'')          # telemetry cut by a lost layer: nothing invented
    Mo.RX_TLM = False; assert Mo.split(b'\x03abcIMG') == (None, b'\x03abcIMG')

def test_authenticated_telemetry():
    Mo.KEY = KEY; Mo.TLM = b'V=7.9'; Mo.TLM_AUTH = True; pre = Mo.tlm_prefix(); assert len(pre) == 1 + 5 + 8
    p = Mo.pack(pre + b'IMAGE', 0).tobytes(); assert Mo.crc_chk(p, len(pre) + 5, 0) and Mo.RX_TLM == 2
    assert Mo.split(pre + b'IMAGE') == (b'V=7.9', b'IMAGE') and Mo.RX_TLM_OK is True
    forged = pre[:2] + b'X' + pre[3:]; Mo.split(forged + b'IMAGE'); assert Mo.RX_TLM_OK is False
    Mo.KEY = bytes(32); Mo.split(pre + b'IMAGE'); assert Mo.RX_TLM_OK is False
    Mo.KEY = None; assert Mo.split(pre + b'IMAGE') == (b'V=7.9', b'IMAGE') and Mo.RX_TLM_OK is None

def test_command_tag():
    Mo.KEY = KEY; M2.setp(15); raw = M2.msg_payload(b'PWR ON', 42); p = Mo.pack(raw, 0).tobytes()
    assert Mo.crc_chk(p, 16, 0) and M2.msg_parse(p[:16], True) == (42, b'PWR ON')
    for i in range(20):                                  # any flipped bit is rejected
        q = bytearray(p); q[i] ^= 1; assert not Mo.crc_chk(bytes(q), 16, 0)
    Mo.KEY = bytes(32); assert not Mo.crc_chk(p, 16, 0)   # wrong key
    Mo.KEY = None; assert not Mo.crc_chk(p, 16, 0)        # no key: nothing accepted
    M2.setp(14); Mo.KEY = KEY; assert not Mo.crc_chk(p, 16, 0)   # a command is not a plain message

def test_beacon_is_never_a_command():
    Mo.KEY = KEY; M2.setp(15); Mo.TX_DOM = 'bcn'
    b = Mo.pack(M2.msg_payload(b'V=7.9', 3, 'bcn'), 0).tobytes(); assert Mo.crc_chk(b, 16, 0) and Mo.RX_DOM == 'bcn'
    Mo.TX_DOM = 'cmd'; c = Mo.pack(M2.msg_payload(b'V=7.9', 3), 0).tobytes(); assert Mo.crc_chk(c, 16, 0) and Mo.RX_DOM == 'cmd'
    assert b != c
    Mo.RX_DOMS = ('cmd',)
    try: assert not Mo.crc_chk(b, 16, 0)
    finally: Mo.RX_DOMS = ('cmd', 'bcn')

def test_payload_limits():
    Mo.KEY = KEY
    with pytest.raises(ValueError): M2.msg_payload(b'x' * (M2.CMD_MAX + 1), 1)
    with pytest.raises(ValueError): M2.msg_payload(b'x', 0)
    with pytest.raises(ValueError): M2.msg_payload(b'x' * 16, None)
    Mo.KEY = None
    with pytest.raises(ValueError): M2.transmit_msg(b'x', 1)

def test_notch_filter():
    rg = np.random.default_rng(0); w = rg.normal(size=Mo.FS * 70); y, n = Mo.denotch(w)
    assert n == 0 and np.array_equal(y, w)                         # pure noise is left alone
    t = np.arange(len(w)) / Mo.FS; y, n = Mo.denotch(w + 3 * np.cos(2 * np.pi * 1720 * t))
    assert n > 0 and np.std(y - w) < .2 * np.std(w)                 # a tone 6.5 dB above the noise is removed

def test_impulse_blanker():
    rg = np.random.default_rng(1); w = rg.normal(size=Mo.FS * 70); y, n = Mo.blank(w)
    assert n == 0 and np.array_equal(y, w)
    c = w.copy(); c[[1000, 300000, 600000]] += 40.; y, n = Mo.blank(c)
    assert 0 < n < 400 and np.all(y[[1000, 300000, 600000]] == 0)

def _rx(x, snr, seed=1):
    import gaps
    w = C.apply(x, snr, seed, df=13., ppm=17.); w = w / np.sqrt(np.mean(w ** 2)); return gaps.receive_auto([w])

def test_command_end_to_end():
    Mo.KEY = KEY; x = M2.transmit_msg(b'ANT 2', 7); _rx(x, -20)
    assert Mo.RX_MSG is not None and Mo.RX_MSG[0] == 15 and Mo.RX_MSG[2] == 'cmd' and M2.msg_parse(Mo.RX_MSG[1], True) == (7, b'ANT 2')
    Mo.KEY = bytes(32); _rx(x, -20); assert Mo.RX_MSG is None   # wrong key: rejected

def test_telemetry_end_to_end():
    import source as S
    im = (np.indices((64, 64)).sum(0)[..., None] * np.array([2, 1, 3]) % 256).astype(float)
    Mo.TLM = b'T=21.4 V=7.92'; x = M2.transmit(im, -20, 5., True); Mo.TLM = b''
    r = _rx(x, -15); assert r[2] and Mo.RX_TLM_DATA == b'T=21.4 V=7.92'
    x = M2.transmit(im, -20, 5., True); r = _rx(x, -15); assert r[2] and Mo.RX_TLM_DATA is None

def test_noise_gives_nothing():
    w = np.random.default_rng(5).normal(size=Mo.FS * 70)
    import gaps; Mo.KEY = KEY; r = gaps.receive_auto([w]); assert r[0] is None and Mo.RX_MSG is None
