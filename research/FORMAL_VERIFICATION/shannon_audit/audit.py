"""Controllo Shannon di TUTTI i risultati misurati di PGD.

Per ogni prova riuscita (ok=true) confronta i bit consegnati con:
  (a)  capacita' AWGN  C*T = W*T*log2(1 + K*P/(N0*W))  [W = 2250 Hz nominale e W = 2385 Hz occupata (RRC, roll-off 6%)]
  (b)  limite in banda infinita  bit <= K*P*T/(N0*ln2)   (Eb/N0 >= -1.59 dB)   -- l'unico indipendente da W: RIGOROSO
  (c)  lunghezza finita, approssimazione normale (PPV 2010), eps=1e-2:
         (c-bin)  BI-AWGN, come research/MATHEMATICAL_DERIVATIONS/limits.py (vale per un solo codice binario)
         (c-gau)  ingresso gaussiano (dispersione AWGN), piu' adatto agli schemi a strati sovrapposti
       NON rigorosi (approssimazioni; il termine log n /2n non e' un limite).
Margine in dB = SNR (o Eb/N0) effettivo - SNR (o Eb/N0) minimo che il limite richiede per quei bit. Negativo = violazione apparente.

Convenzioni verificate nel codice (vedi RAPPORTO.md):
  * SNR: research/BENCHMARKS/bench/channels.py -> rumore reale con varianza p/snr*(FS/2)/2500, p = potenza media del segnale
    trasmesso x (dopo il clipping PAPR, zeri di bordo compresi). Quindi P/N0 = snr*2500 Hz esattamente (N0 monolatero).
  * Energia: E = p*len(x)/FS = P*T_x, con T_x = n0/2250, n0 = NS*(N+CP)+128 (+arrotondamento a multiplo di 3): dipende dal CP!
    Pilota, prefisso ciclico, strato analogico e zeri di bordo sono dentro E (energia spesa).
  * bytes = len(got) in pgd/modem.py: solo byte utili degli strati con CRC corretto; i 4 byte di CRC per strato NON inclusi.
    Variante "con CRC": +32 bit per strato decodificato (strati ricostruiti da modem2.setp, verificati contro i byte osservati).
  * passes: K registrazioni della stessa trasmissione con rumori indipendenti -> energia K*E con lo stesso N0.
Uso:  .venv\\Scripts\\python.exe -I research/FORMAL_VERIFICATION/shannon_audit/audit.py
"""
import json, glob, os, sys, math
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LN2 = math.log(2)
FB = 2250.0; RO = .06; W_OCC = FB * (1 + RO); SNR_REF_BW = 2500.0
N = 256; NS = 480; M = 2 * N * NS; FS = 12000
EPS = 1e-2

# ---------------- modello del trasmettitore (copia pura numpy di pgd/modem2.setp, nessun import di pgd/) ----------------
OFF = np.array([-12., -8., -4., 0., 6.]); SHARE = np.array([.06, .10, .16, .66, .02]); MONO = np.array([0, 0, 0, 1., 0])
def setp(i, targets=(-20, -15, -10, -5, 0, 5, 10, 15), deep_pil=.30):
    """restituisce (SIZES, A_PIL, A_AN) del profilo i, come modem2.setp"""
    deep = i in (6, 7); share = MONO if (i >= 8 or deep) else SHARE; tg = -20 if deep else targets[i % 8]
    A_PIL = (deep_pil if i == 6 else .10) if deep else (.10 if tg <= -15 else .06)
    A_AN = (.02 if tg >= 0 else .006) if i < 6 else 0.
    a = share / share.sum() * (1 - A_PIL - A_AN); thr = tg + OFF + 10 * np.log10(2500 / FB); s = 10 ** (thr / 10)
    sz = []; acc = A_AN + a.sum()
    for l in range(len(a)):
        if a[l] <= 0: continue
        acc -= a[l]; sinr = a[l] * s[l] / (1 + acc * s[l]); gap = 1.7; B = 0
        for _ in range(4):
            R = .5 * np.log2(1 + sinr * 10 ** (-gap / 10)); B = int(R * M / 8) - 4
            gap = 2.9 if B < 40 else 2.3 if B < 90 else 2.05 if B < 250 else 1.75 if B < 900 else 1.65
        if B < 14:
            if l + 1 < len(a): a[l + 1] += a[l]
            continue
        n = int(np.ceil(B / 4900))
        for j in range(n): sz.append(B // n)
    return sz, A_PIL, A_AN
def duration(cp):
    n0 = NS * (N + cp) + 128; n0 += (3 - n0 % 3) % 3
    return n0 / FB, 16 * n0 // 3      # secondi, campioni a 12 kHz

# ---------------- limiti ----------------
gx, gw = np.polynomial.hermite_e.hermegauss(200); gw = gw / gw.sum()
def biawgn(s):           # s = SNR reale per dimensione (1/sigma^2 con simboli +-1), identico a limits.py
    sig = 1 / np.sqrt(s); y = 1 + sig * gx; i = 1 - np.log2(1 + np.exp(-2 * y / sig ** 2)); C = (gw * i).sum(); V = (gw * (i - C) ** 2).sum(); return C, V
def gauss(s):            # AWGN reale, ingresso gaussiano: C=1/2 log2(1+s), V = s(s+2)/(2(s+1)^2) log2(e)^2
    return .5 * np.log2(1 + s), s * (s + 2) / (2 * (s + 1) ** 2) * np.log2(np.e) ** 2
def na_bits(n, s, eps, f): C, V = f(s); return n * C - np.sqrt(n * V) * norm.isf(eps) + .5 * np.log2(n)
def snr_dim_needed(k, n, eps, f):
    """SNR reale per dimensione minimo perche' l'approssimazione normale consenta k bit in n dimensioni"""
    g = lambda ldb: na_bits(n, 10 ** (ldb / 10), eps, f) - k
    lo, hi = -60., 60.
    if g(lo) >= 0: return 10 ** (lo / 10)
    return 10 ** (brentq(g, lo, hi, xtol=1e-6) / 10)

def margins(bits, snr_db, passes, T, pil=0., an=0., cp=24):
    """margini (dB) di una prova: bits consegnati, snr in 2500 Hz, K registrazioni, durata T"""
    K = passes; PN0 = 10 ** (snr_db / 10) * SNR_REF_BW            # P/N0 in Hz
    EN0 = K * PN0 * T                                              # energia totale / N0 (tutte le registrazioni)
    out = {}
    for nm, W in (('a2250', FB), ('a2385', W_OCC)):
        PN0_req = W * (2 ** (bits / (W * T)) - 1)                  # K*P/N0 minimo con W*T*log2(1+KP/(N0 W)) >= bits
        out[nm] = 10 * np.log10(K * PN0 / PN0_req)
    ebn0 = EN0 / bits; out['ebn0'] = 10 * np.log10(ebn0); out['b'] = 10 * np.log10(ebn0 / LN2)
    # energia dei soli simboli dati digitali (senza pilota, analogico, CP): informativo, NON e' un limite rigoroso
    ed = EN0 * (1 - pil - an) * N / (N + cp); out['b_dati'] = 10 * np.log10(ed / bits / LN2)
    n = int(2 * FB * T)                                            # dimensioni reali (come limits.py)
    s = 2 * EN0 / n                                                # SNR reale per dimensione = 2 Es/N0
    for nm, f in (('c_bin', biawgn), ('c_gau', gauss)):
        out[nm] = 10 * np.log10(s / snr_dim_needed(bits, n, EPS, f))
    return out

# ---------------- file -> parametri del codice usato ----------------
def params_for(path):
    p = path.replace('\\', '/')
    if '002_short_cp/res_cp8' in p: return dict(cp=8, deep_pil=.30, targets=None, code='code_cp8 (CP=8)')
    if '007_deep_pilot15/res_p15' in p: return dict(cp=24, deep_pil=.15, targets=None, code='code_p15 (pilota profondo 15%)')
    if '008_dense_ladder' in p: return dict(cp=24, deep_pil=.30, targets=(-17.5, -12.5, -7.5, -2.5, 2.5, 5, 10, 15), code='code_mid')
    return dict(cp=24, deep_pil=.30, targets=None, code='pgd/ (CP=24)')

def profile_of(r, targets):
    tl = list(targets or (-20, -15, -10, -5, 0, 5, 10, 15))
    if r.get('deep'): return 6
    return tl.index(r['target']) + (8 if r.get('mono') else 0)

def layers_for(nbytes, sizes):
    """numero di strati decodificati: prefisso di sizes con somma nbytes (None se incoerente)"""
    c = 0
    for i, b in enumerate(sizes):
        if c == nbytes: return i
        c += b
    return len(sizes) if c == nbytes else None

# ---------------- canale con fading: potenza ricevuta / trasmessa per la realizzazione del seme ----------------
PRESETS = {'f1487_mq': [(0, 0, .5), (.001, 0, .5)], 'f1487_mp': [(0, 0, 1.), (.002, 0, 1.)], 'f1487_md': [(0, 0, 2.), (.004, 0, 2.)]}
_fcache = {}
def fading_gain_db(kind, seed, n):
    """riproduce ESATTAMENTE i guadagni Watterson di channels.apply (stesso generatore, stessa sequenza) e li applica
    a un segnale surrogato a banda 2385 Hz e inviluppo costante in media (il segnale vero non e' rigenerato).
    Restituisce 10log10(potenza ricevuta / trasmessa)."""
    key = (kind, seed, n)
    if key in _fcache: return _fcache[key]
    r = np.random.default_rng(seed); paths = PRESETS[kind]; f = np.fft.fftfreq(n, 1 / FS); g0 = sum(10 ** (g / 10) for _, g, _ in paths)
    rs = np.random.default_rng(12345); Z = np.fft.fft(rs.standard_normal(n) + 1j * rs.standard_normal(n))
    Z[np.abs(f - 1500) > W_OCC / 2] = 0; z = np.fft.ifft(Z); z /= np.sqrt(np.mean(abs(z) ** 2))
    out = np.zeros(n, complex)
    for d, g, ds in paths:
        gg = np.fft.ifft(np.fft.fft(r.standard_normal(n) + 1j * r.standard_normal(n)) * np.exp(-.5 * (f / (ds / 2)) ** 2)); gg /= np.sqrt(np.mean(abs(gg) ** 2))
        out += np.roll(z, int(round(d * FS))) * gg * np.sqrt(10 ** (g / 10) / g0)
    v = 10 * np.log10(np.mean(abs(out) ** 2)); _fcache[key] = v; return v

# ---------------- prove a livello di codice (Eb/N0 data direttamente, BPSK reale, tasso nominale 1/30) ----------------
def code_level(rows, src, k_info_crc=32):
    """turbo_mc / crc_flip: Eb definito su K bit (CRC incluso), n = 30K simboli reali. Si controlla ogni punto con almeno
    un frame decodificato contro (b) -1.59 dB, (a) limite di Shannon a quel tasso R=1/30 (ingresso gaussiano)
    e (c-bin) BI-AWGN a lunghezza finita con eps = max(FER osservato, 1e-2)."""
    out = []
    for r in rows:
        K = r['K']; ebn0 = r['ebn0']
        succ = (1 - r['fer']) if 'fer' in r else r['ok_turbo'] / r['n']
        if succ <= 0: continue
        n = 30 * K
        for lab, k in (('K (con CRC)', K), ('K-32 (utili)', K - k_info_crc)):
            e = ebn0 + 10 * np.log10(K / k)                        # Eb/N0 per bit contato
            R = k / n; a_lim = 10 * np.log10((2 ** (2 * R) - 1) / (2 * R))
            eps = max(1 - succ, EPS)
            s = 2 * 10 ** (e / 10) * k / n
            cb = 10 * np.log10(s / snr_dim_needed(k, n, min(eps, .999), biawgn))
            out.append(dict(src=src, kind=r.get('kind', 'flip'), K=K, bits=lab, ebn0=e, succ=succ, a=e - a_lim, b=e - 10 * np.log10(LN2), c_bin=cb))
    return out

def main():
    files = sorted(glob.glob(os.path.join(ROOT, 'research/BENCHMARKS/baseline/*.jsonl'))) + \
            sorted(glob.glob(os.path.join(ROOT, 'research/EXPERIMENTS/*/res*.jsonl'))) + \
            sorted(glob.glob(os.path.join(ROOT, 'research/EXPERIMENTS/*/A_*.jsonl')))
    trials = []; code_rows = []; anomalies = []; noise = []; inconsist = []; nlines = 0
    for fp in files:
        rel = os.path.relpath(fp, ROOT).replace('\\', '/')
        rows = []
        for ln, l in enumerate(open(fp, encoding='utf-8'), 1):
            l = l.strip()
            if not l: continue
            try: rows.append((ln, json.loads(l)))
            except Exception as e: anomalies.append(f'{rel}:{ln} riga non JSON: {e}')
        nlines += len(rows)
        if rows and 'K' in rows[0][1]:
            code_rows += code_level([r for _, r in rows], rel); continue
        par = params_for(fp); T, U = duration(par['cp'])
        for ln, r in rows:
            if 'err' in r: anomalies.append(f"{rel}:{ln} {r.get('id')} eccezione nel banco (riga senza esito)"); continue
            if r.get('noise_only'):
                noise.append((rel, r.get('id'), r.get('ok'), r.get('bytes')))
                if r.get('ok') or r.get('bytes', 0) > 0: anomalies.append(f"{rel}:{ln} {r['id']} SOLO RUMORE con ok/bytes>0: falso positivo")
                continue
            if not r.get('ok'): continue
            prof = profile_of(r, par['targets'])
            sizes, pil, an = setp(prof, par['targets'] or (-20, -15, -10, -5, 0, 5, 10, 15), par['deep_pil'])
            nl = layers_for(r['bytes'], sizes)
            if nl is None: inconsist.append(f"{rel}:{ln} {r['id']} bytes={r['bytes']} non e' somma di strati di {sizes}")
            bits = 8 * r['bytes']; bits_crc = bits + 32 * (nl if nl is not None else len(sizes))
            K = r.get('passes', 1)
            m = margins(bits, r['snr'], K, T, pil, an, par['cp']); mc = margins(bits_crc, r['snr'], K, T, pil, an, par['cp'])
            fg = 0.
            if r.get('kind', 'awgn') in PRESETS:
                fg = max(fading_gain_db(r['kind'], r['seed'] * 100 + k, U) for k in range(K))
            trials.append(dict(src=rel, id=r['id'], tag=r['tag'], snr=r['snr'], K=K, bytes=r['bytes'], layers=nl, sizes=sizes,
                               pil=pil, cp=par['cp'], T=T, kind=r.get('kind', 'awgn'), fade_db=fg, m=m, mc=mc))
    # ---------------- stampa ----------------
    print(f'Righe lette: {nlines} da {len(files)} file; prove riuscite controllate: {len(trials)}; righe solo-rumore: {len(noise)}\n')
    groups = {}
    for t in trials: groups.setdefault((t['src'], t['tag']), []).append(t)
    keys = ['a2250', 'a2385', 'b', 'b_dati', 'c_bin', 'c_gau']
    hdr = f"{'file':44s} {'gruppo':15s} {'n':>3s} {'SNR':>6s} {'K':>2s} {'CP':>2s} {'bit max':>7s} {'Eb/N0':>6s} | " + ' '.join(f'{k:>7s}' for k in keys) + f" | {'(b)+CRC':>7s} {'fading':>6s}"
    print('Margine MINIMO (dB) per gruppo, sui bit utili (senza CRC); negativo = violazione apparente'); print(hdr); print('-' * len(hdr))
    summary = []
    for (src, tag), ts in groups.items():
        mm = {k: min(t['m'][k] for t in ts) for k in keys}; mb = min(t['mc']['b'] for t in ts)
        ebmin = min(t['m']['ebn0'] for t in ts); fd = max(t['fade_db'] for t in ts)
        print(f"{src[-44:]:44s} {tag:15s} {len(ts):3d} {ts[0]['snr']:6.1f} {ts[0]['K']:2d} {ts[0]['cp']:2d} {max(8*t['bytes'] for t in ts):7d} {ebmin:+6.2f} | "
              + ' '.join(f'{mm[k]:+7.2f}' for k in keys) + f" | {mb:+7.2f} {fd:+6.2f}")
        summary.append(dict(src=src, tag=tag, n=len(ts), snr=ts[0]['snr'], K=ts[0]['K'], cp=ts[0]['cp'], bits=max(8 * t['bytes'] for t in ts),
                            ebn0_min=ebmin, fade_db=fd, b_crc=mb, **mm))
    glob_min = {k: min(s[k] for s in summary) for k in keys}
    print('\nMinimo globale:', ', '.join(f'{k} {v:+.2f} dB' for k, v in glob_min.items()))
    print(f"Minimo globale (b) con CRC contato come informazione: {min(s['b_crc'] for s in summary):+.2f} dB")
    fmax = max([t['fade_db'] for t in trials] + [0.])
    print(f'Massimo guadagno di potenza del fading (realizzazioni dei semi, segnale surrogato): {fmax:+.2f} dB')
    print('\nProve a livello di codice (Eb/N0 data, BPSK, R=1/30) - punti con almeno un frame decodificato:')
    print(f"{'file':38s} {'tipo':5s} {'K':>5s} {'bit contati':12s} {'Eb/N0':>6s} {'succ':>5s} | {'(a)R=1/30':>9s} {'(b)':>6s} {'(c-bin)':>7s}")
    cmin = {}
    for c in code_rows:
        print(f"{c['src'][-38:]:38s} {c['kind']:5s} {c['K']:5d} {c['bits']:12s} {c['ebn0']:+6.2f} {c['succ']:5.2f} | {c['a']:+9.2f} {c['b']:+6.2f} {c['c_bin']:+7.2f}")
        for k in ('a', 'b', 'c_bin'): cmin[k] = min(cmin.get(k, 99), c[k])
    print('Minimo livello codice:', ', '.join(f'{k} {v:+.2f} dB' for k, v in cmin.items()))
    print('\nCoerenza byte/strati (setp ricostruito):', 'tutti coerenti' if not inconsist else '')
    for s in inconsist: print('  ', s)
    print('Anomalie:', 'nessuna' if not anomalies else '')
    for s in anomalies: print('  ', s)
    viol = [t for t in trials if min(t['m'][k] for k in ('a2250', 'a2385', 'b')) < 0]
    print(f'\nViolazioni apparenti dei limiti (a)/(b): {len(viol)}')
    for t in viol: print('  ', t['src'], t['id'], {k: round(v, 3) for k, v in t['m'].items()})
    vc = [t for t in trials if min(t['m']['c_bin'], t['m']['c_gau']) < 0]
    print(f'Prove sotto l\'approssimazione normale (c) (non rigorosa): {len(vc)}')
    for t in vc[:20]: print('  ', t['src'], t['id'], {k: round(t['m'][k], 3) for k in ('c_bin', 'c_gau')})
    with open(os.path.join(HERE, 'audit_result.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(groups=summary, global_min=glob_min, code_level=code_rows, code_min=cmin, anomalies=anomalies,
                       inconsistencies=inconsist, noise_rows=len(noise), fading_max_db=fmax, n_trials=len(trials), n_lines=nlines), f, indent=1, default=float)
    # controllo dei parametri del modello: T e strati
    print('\nParametri: T(CP=24) = %.4f s (480*280/2250 = %.4f), T(CP=8) = %.4f s' % (duration(24)[0], 480 * 280 / 2250, duration(8)[0]))
    for i, nm in ((8, 'mono-20'), (10, 'mono-10'), (12, 'mono0'), (4, 'strati0'), (6, 'deep 30%')):
        print(f'   profilo {i:2d} {nm:9s} strati {setp(i)[0]}')
    print('   deep 15%       strati', setp(6, deep_pil=.15)[0])

if __name__ == '__main__':
    main()
