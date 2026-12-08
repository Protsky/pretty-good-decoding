"""Aggancio globale su GPU (CuPy): stessi calcoli di gacq.gacq_fast / gacq.gacq_grid, a blocchi di frequenze.
Non modifica il codice di base: install() sostituisce le due funzioni nel modulo gacq gia' caricato
(quindi funziona con qualsiasi copia del codice, es. CP=8, perche' legge le costanti dal modulo modem caricato).
Differenze attese rispetto alla CPU: solo ordine delle somme in float32 (validare con confronta_gpu.py)."""
import os, numpy as np

def _setup(w, profs, fmax, fstep_hz, fc, grid):
    import cupy as cp, scipy.fft as sf, modem as Mo, modem2 as M2
    from modem import NS, L, CP, FB, PER, PT
    z = Mo.to_bb(w)[::2].astype(np.complex64); P = PER*L*2; nper = NS//PER; nd = max(len(z)-NS*L*2, 200)
    n = NS*L*2+nd+P; NF = sf.next_fast_len(n); df = 2*FB/NF
    z = np.concatenate([z, np.zeros(max(n-len(z), 0), np.complex64)])[:n]; Y = sf.fft(z, NF)
    ref = np.zeros(P, np.complex64); ref[::2] = np.concatenate([PT[:, -CP:], PT], 1).ravel()
    R = (np.conj(sf.fft(ref, NF))*Mo.rrc(np.fft.fftfreq(NF, 1/(2*FB)))).astype(np.complex64)
    sup = np.nonzero(np.abs(R) > 0)[0]; pps = np.arange(-60, 61, 12.); cov = M2.COVS[list(profs)].astype(np.float32)
    return cp, dict(P=P, nper=nper, nd=nd, NF=NF, df=df, Y=Y.astype(np.complex64), R=R, sup=sup, pps=pps, cov=cov)

def _scores(cp, S, ii, nb):
    """ii: indici di frequenza (bin) -> per ogni bin: s[f,j,ip,d] (float64 sul dispositivo) e m[f,j]"""
    P, nper, nd, NF = S['P'], S['nper'], S['nd'], S['NF']; pb = nper//nb
    sup = cp.asarray(S['sup']); Y = S['Yg']; Rs = S['Rg'][sup]
    F = len(ii); X = cp.zeros((F, NF), cp.complex64)
    X[:, sup] = Y[(sup[None, :]+cp.asarray(ii)[:, None]) % NF]*Rs[None, :]
    c = cp.fft.ifft(X, axis=1).astype(cp.complex64); del X
    idx = (cp.arange(nper)[:, None]*P+cp.arange(nd)[None, :])          # (nper, nd)
    G = c[:, idx].reshape(F, nb, pb, nd); del c                         # G[f,k,q,d] = c[f, q*P+d]
    cov = cp.asarray(S['cov']).reshape(-1, nb, pb).transpose(1, 0, 2).astype(cp.complex64)  # (nb,J,pb)
    A = cp.matmul(cov[None], G)                                         # (F,nb,J,nd)
    T = (A.real**2+A.imag**2).astype(cp.float32); del A, G
    m = T.astype(cp.float64).mean(axis=(1, 3))+1e-30                   # (F,J)
    pps = S['pps']; offs = [[int(round((k+.5)*pb*P*p*1e-6)) for k in range(nb)] for p in pps]
    mx = max(abs(o) for r in offs for o in r)
    Tp = cp.zeros((F, nb, T.shape[2], nd+2*mx), cp.float32); Tp[..., mx:mx+nd] = T; del T
    s = cp.zeros((F, T_J(Tp), len(pps), nd), cp.float64)
    for ip, r in enumerate(offs):
        for k, o in enumerate(r): s[:, :, ip, :] += Tp[:, k, :, mx+o:mx+o+nd]
    return s, m

def T_J(Tp): return Tp.shape[2]

def _tables(cp, S, ii, nb):
    """come _scores ma senza la tabella s[f,j,ip,d] in float64 (4/12/2026: con molti profili e ritardi lunghi una sola chiamata
    durava >10 min e bloccava la coda GPU). Restituisce Tp (F,nb,J,nd+2mx) float32, m (F,J), offs, mx."""
    P, nper, nd, NF = S['P'], S['nper'], S['nd'], S['NF']; pb = nper//nb
    sup = cp.asarray(S['sup']); Y = S['Yg']; Rs = S['Rg'][sup]
    F = len(ii); X = cp.zeros((F, NF), cp.complex64)
    X[:, sup] = Y[(sup[None, :]+cp.asarray(ii)[:, None]) % NF]*Rs[None, :]
    c = cp.fft.ifft(X, axis=1).astype(cp.complex64); del X
    idx = (cp.arange(nper)[:, None]*P+cp.arange(nd)[None, :])
    G = c[:, idx].reshape(F, nb, pb, nd); del c
    cov = cp.asarray(S['cov']).reshape(-1, nb, pb).transpose(1, 0, 2).astype(cp.complex64)
    A = cp.matmul(cov[None], G); del G
    T = (A.real**2+A.imag**2).astype(cp.float32); del A
    m = T.astype(cp.float64).mean(axis=(1, 3))+1e-30
    pps = S['pps']; offs = [[int(round((k+.5)*pb*P*p*1e-6)) for k in range(nb)] for p in pps]
    mx = max(abs(o) for r in offs for o in r)
    Tp = cp.zeros((F, nb, T.shape[2], nd+2*mx), cp.float32); Tp[..., mx:mx+nd] = T; del T
    return Tp, m, offs, mx

def _ppm(Tp, r, mx, nd):
    """somma sui blocchi con gli scostamenti di una deriva di clock: (F,J,nd) float32"""
    acc = Tp[:, 0, :, mx+r[0]:mx+r[0]+nd].copy()
    for k in range(1, len(r)): acc += Tp[:, k, :, mx+r[k]:mx+r[k]+nd]
    return acc

def gacq_fast(w, profs=None, fmax=60., nb=6, threads=1, fc=0., fstep=.06):
    import modem2 as M2
    profs = tuple(M2.PROFS) if profs is None else profs
    cp, S = _setup(w, profs, fmax, None, fc, False); df = S['df']
    _late_lock()
    S['Yg'] = cp.asarray(S['Y']); S['Rg'] = cp.asarray(S['R'])
    step = max(1, int(round(fstep/df))); ks = np.arange(int((fc-fmax)/df), int((fc+fmax)/df)+1, step)
    best = {j: (-1.,) for j in profs}; nd = S['nd']; pps = S['pps']; B = _batch(S, len(profs))
    for a in range(0, len(ks), B):
        ii = ks[a:a+B]; Tp, m, offs, mx = _tables(cp, S, ii, nb)
        bv = cp.full((len(ii), len(profs)), -cp.inf, cp.float32); bi = cp.zeros((len(ii), len(profs)), cp.int64)
        for ip, r in enumerate(offs):                     # stesso ordine dell'argmax piatto (ip, d): vince il primo massimo
            acc = _ppm(Tp, r, mx, nd); mv = acc.max(axis=2); ma = acc.argmax(axis=2); del acc
            up = mv > bv; bv = cp.where(up, mv, bv); bi = cp.where(up, ip*nd+ma, bi)
        del Tp
        v = cp.asnumpy(bv.astype(cp.float64)/m); am = cp.asnumpy(bi)
        for f in range(len(ii)):
            for jj, j in enumerate(profs):
                if v[f, jj] > best[j][0]: best[j] = (float(v[f, jj]), ii[f]*df, pps[am[f, jj]//nd], float(am[f, jj] % nd)/2.)
    return best

def gacq_grid(w, profs=None, fmax=60., nb=6, threads=1, fstep=.06):
    import modem2 as M2
    profs = tuple(M2.PROFS) if profs is None else profs
    cp, S = _setup(w, profs, fmax, fstep, 0., True); df = S['df']
    _late_lock()
    S['Yg'] = cp.asarray(S['Y']); S['Rg'] = cp.asarray(S['R'])
    fr = np.arange(-fmax, fmax+1e-9, fstep); ii_all = np.array([int(round(f/df)) for f in fr])
    V = np.zeros((len(fr), len(profs), len(S['pps'])), np.float32); Dl = np.zeros_like(V); B = _batch(S, len(profs)); nd = S['nd']
    for a in range(0, len(fr), B):
        ii = ii_all[a:a+B]; Tp, m, offs, mx = _tables(cp, S, ii, nb)
        for ip, r in enumerate(offs):
            acc = _ppm(Tp, r, mx, nd); am = acc.argmax(axis=2); mv = acc.max(axis=2); del acc
            V[a:a+len(ii), :, ip] = cp.asnumpy(mv.astype(cp.float64)/m); Dl[a:a+len(ii), :, ip] = cp.asnumpy(am)/2.
        del Tp
    return fr, S['pps'], V, Dl

def _batch(S, J):
    """frequenze per blocco: memoria ~ F*(nper*nd*8*2 + nb*J*nd*(8+4) + J*11*nd*8) byte, entro PGD_GPU_MB (default 1500)"""
    nd = S['nd']; per = S['nper']*nd*16+20*J*(nd+64)*8+J*nd*8+S['NF']*16      # G, T+Tp (nb<=20), acc, X
    return max(1, int(int(os.environ.get('PGD_GPU_MB', '1500'))*2**20//per))

def _slot():
    """posto libero sulla GPU fra PGD_GPU_SLOTS (default 2) condivisi da tutti i processi (lock su file); None se occupati.
    Misura del 4/12/2026: 8 processi insieme sulla GTX 1080 Ti riempivano la memoria e andavano piu' lenti della CPU."""
    import msvcrt, tempfile
    for s in range(int(os.environ.get('PGD_GPU_SLOTS', '2'))):
        fh = open(os.path.join(tempfile.gettempdir(), f'pgd_gpu_slot{s}.lock'), 'a+')
        try: fh.seek(0); msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1); return fh
        except OSError: fh.close()
    return None

def _release(fh):
    import msvcrt
    try: fh.seek(0); msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    finally: fh.close()

import threading
_tl = threading.local()

def _alive(pid):
    import ctypes
    k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, pid)
    if not h: return k.GetLastError() == 5          # accesso negato = processo vivo di un altro utente
    code = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h); return code.value == 259

def wait_slot():
    """posto GPU in ordine d'arrivo (FIFO): ogni richiesta lascia un biglietto in una cartella comune; prova a prendere un
    posto solo chi e' fra i primi PGD_GPU_SLOTS biglietti di processi vivi. Chi ha appena liberato il posto e lo richiede si
    mette in coda dietro agli altri. 4/12/2026: con il semplice tentativo ripetuto alcuni processi restavano fermi per ore."""
    import time, tempfile
    q = os.path.join(tempfile.gettempdir(), 'pgd_gpu_queue'); os.makedirs(q, exist_ok=True)
    me = '%020d_%d_%d' % (time.time_ns(), os.getpid(), threading.get_ident()); mp = os.path.join(q, me)
    open(mp, 'w').close(); n = int(os.environ.get('PGD_GPU_SLOTS', '2')); last = 0.
    try:
        while True:
            T = sorted(os.listdir(q))
            if time.time() - last > 5:                   # pulizia dei biglietti di processi morti
                last = time.time(); A = []
                for t in T:
                    try: pid = int(t.split('_')[1])
                    except Exception: continue
                    if pid == os.getpid() or _alive(pid): A.append(t)
                    else:
                        try: os.remove(os.path.join(q, t))
                        except OSError: pass
                T = A
            if me not in T: open(mp, 'w').close(); continue
            if T.index(me) < n:
                fh = _slot()
                if fh is not None: return fh
            time.sleep(.05)
    finally:
        try: os.remove(mp)
        except OSError: pass
def _late_lock():
    """in modalita' coda (PGD_GPU_WAIT=1) il posto GPU si prende qui, dopo la preparazione su CPU (FFT del segnale):
    4/12/2026, i processi in coda restavano fermi anche mentre chi aveva il posto lavorava sulla CPU."""
    if getattr(_tl, 'want', False) and getattr(_tl, 'fh', None) is None:
        _tl.fh = wait_slot()

def _safe(gpu_fn, cpu_fn):
    """GPU se c'e' un posto libero, altrimenti CPU (stesso risultato, validato); memoria GPU liberata dopo ogni uso.
    Se la GPU esaurisce la memoria si ripiega sulla CPU."""
    def f(*a, **k):
        if os.environ.get('PGD_GPU_WAIT') == '1':     # coda: aspetta un posto invece di ripiegare sulla CPU (il ripiego
            import cupy as cp                          # costava ~10x); il posto si prende dopo la preparazione (_late_lock)
            _tl.want = True; _tl.fh = None
            try: return gpu_fn(*a, **k)
            except (cp.cuda.memory.OutOfMemoryError, cp.cuda.runtime.CUDARuntimeError, cp.cuda.cufft.CuFFTError):
                print('gacq_gpu: memoria GPU esaurita, ripiego sulla CPU', file=__import__('sys').stderr)
                return cpu_fn(*a, **k)
            finally:
                _tl.want = False
                if _tl.fh is not None:
                    cp.get_default_memory_pool().free_all_blocks(); cp.fft.config.get_plan_cache().clear(); _release(_tl.fh); _tl.fh = None
        fh = _slot()
        if fh is None: return cpu_fn(*a, **k)
        import cupy as cp
        try: return gpu_fn(*a, **k)
        except (cp.cuda.memory.OutOfMemoryError, cp.cuda.runtime.CUDARuntimeError, cp.cuda.cufft.CuFFTError):
            print('gacq_gpu: memoria GPU esaurita, ripiego sulla CPU', file=__import__('sys').stderr)
            return cpu_fn(*a, **k)
        finally:
            cp.get_default_memory_pool().free_all_blocks(); cp.fft.config.get_plan_cache().clear(); _release(fh)
    return f

def install():
    import gacq
    if getattr(gacq, '_gpu', False): return
    gacq.gacq_fast = _safe(gacq_fast, gacq.gacq_fast); gacq.gacq_grid = _safe(gacq_grid, gacq.gacq_grid); gacq._gpu = True
    import sys
    for m in ('eqlong', 'gaps', 'modem'):          # moduli che hanno importato i nomi direttamente
        mod = sys.modules.get(m)
        if mod is not None and hasattr(mod, "gacq_fast"): mod.gacq_fast = gacq.gacq_fast
