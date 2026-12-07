"""Codice polare con decodifica a lista (SCL, Tal-Vardy, copia pigra) e selezione per CRC.
Costruzione con approssimazione gaussiana sui canali effettivi (anche non uniformi)."""
import numpy as np, functools
from numba import njit

# ---------- costruzione ----------
def _phi_exact(x):
    """phi(x)=1-E[tanh(u/2)], u~N(x,2x), per quadratura di Gauss-Hermite"""
    t, w = np.polynomial.hermite.hermgauss(120); x = np.asarray(x, float)[..., None]
    u = x + np.sqrt(4 * x) * t; return 1 - (w * np.tanh(u / 2)).sum(-1) / np.sqrt(np.pi)
_LX = np.linspace(np.log(1e-7), np.log(60.), 4000)
_LY = np.log(np.maximum(_phi_exact(np.exp(_LX)), 1e-300))
def _phi(x):
    x = np.maximum(x, 1e-7); lx = np.log(x)
    big = np.sqrt(np.pi / x) * np.exp(-x / 4) * (1 - 10 / (7 * np.maximum(x, 60.)))
    return np.where(lx < _LX[-1], np.exp(np.interp(lx, _LX, _LY)), big)
def _phiinv(y):
    """inversa per interpolazione della tabella (phi monotona decrescente); coda: Newton sull'asintotica"""
    y = np.clip(y, 1e-300, 1.); ly = np.log(y)
    x = np.exp(np.interp(-ly, -_LY, _LX))
    tail = ly < _LY[-1]
    if tail.any():
        t = np.full(int(tail.sum()), 60.); lt = ly[tail]
        for _ in range(40):
            f = .5 * np.log(np.pi / t) + np.log1p(-10 / (7 * t)) - t / 4 - lt; t = np.maximum(t + f / (.5 / t + .25), 1.)
        x[tail] = t
    return x
def ga(m):
    """m: medie LLR dei bit codificati (ordine del decodificatore) -> medie dei canali sintetici u_phi"""
    Z = np.asarray(m, float)[None, :]
    while Z.shape[1] > 1:
        a, b = Z[:, 0::2], Z[:, 1::2]
        left = _phiinv(1 - (1 - _phi(a)) * (1 - _phi(b))); right = a + b
        Z = np.stack([left, right], 1).reshape(2 * Z.shape[0], -1)
    return Z.ravel()
@functools.lru_cache(64)
def info_set(N, K, design):
    """design: media LLR per bit codificato. Indici (crescenti) dei K canali migliori."""
    z = ga(np.full(N, design)); return np.sort(np.argsort(-z, kind='stable')[:K])

# ---------- codifica (coerente con la ricorsione del decodificatore) ----------
def encode_u(u):
    n = len(u)
    if n == 1: return u.copy()
    a = encode_u(u[:n // 2]); b = encode_u(u[n // 2:]); x = np.empty(n, u.dtype); x[0::2] = a ^ b; x[1::2] = b; return x
def encode(bits, N, design, taps=()):
    K = len(bits); A = info_set(N, K, design); u = np.zeros(N, np.int64); u[A] = bits; return encode_u(conv(u, taps))

# ---------- decodifica SCL ----------
@njit(cache=True)
def _f(a, b):
    s = 1. if (a >= 0) == (b >= 0) else -1.
    return s * min(abs(a), abs(b))
@njit(cache=True)
def _pen(llr, u):
    x = -llr if u == 0 else llr
    return x + np.log1p(np.exp(-x)) if x > 0 else np.log1p(np.exp(x))
@njit(cache=True)
def _fb(st, taps):
    # contributo dei bit u precedenti alla convoluzione: taps[j] moltiplica u_{phi-1-j}
    r = 0
    for j in range(len(taps)):
        if taps[j]: r ^= (st >> j) & 1
    return r
@njit(cache=True)
def scl(ch, frozen, L, taps):
    """ch: LLR dei bit codificati (N=2^n), frozen: maschera (1=congelato).
    Ritorna (decisioni per percorso sui bit informativi [L,K], metriche [L], attivo [L]) ordinati per metrica."""
    N = len(ch); n = 0
    while (1 << n) < N: n += 1
    K = 0
    for i in range(N):
        if frozen[i] == 0: K += 1
    # offset per livello: livello lam ha L array di 2^(n-lam)
    offP = np.zeros(n + 2, np.int64)
    for lam in range(n + 1): offP[lam + 1] = offP[lam] + L * (1 << (n - lam))
    P = np.zeros(offP[n + 1]); C = np.zeros((offP[n + 1], 2), np.int8)
    idx = np.zeros((n + 1, L), np.int64); ref = np.zeros((n + 1, L), np.int64)
    inact = np.zeros((n + 1, L), np.int64); ninact = np.zeros(n + 1, np.int64)
    for lam in range(n + 1):
        for s in range(L): inact[lam, s] = L - 1 - s
        ninact[lam] = L
    active = np.zeros(L, np.bool_); pinact = np.zeros(L, np.int64); npin = L
    for s in range(L): pinact[s] = L - 1 - s
    PM = np.zeros(L); mreg = len(taps); st = np.zeros(L, np.int64); rmask = (1 << mreg) - 1
    # storia delle decisioni (albero): nodo = (genitore, bit)
    hpar = np.empty(K * 2 * L + 1, np.int64); hbit = np.empty(K * 2 * L + 1, np.int8); nh = 1; hpar[0] = -1; hbit[0] = 0
    cur = np.zeros(L, np.int64)
    # percorso iniziale
    npin -= 1; l0 = pinact[npin]; active[l0] = True
    for lam in range(n + 1):
        ninact[lam] -= 1; s = inact[lam, ninact[lam]]; idx[lam, l0] = s; ref[lam, s] = 1
    s0 = idx[0, l0]; b0 = offP[0] + s0 * N
    for i in range(N): P[b0 + i] = ch[i]
    cand = np.empty(2 * L); cpath = np.empty(2 * L, np.int64); cbit = np.empty(2 * L, np.int64)
    for phi in range(N):
        # ---- calcolo dei LLR fino al livello n ----
        t = 0
        while t < n - 1 and ((phi >> t) & 1) == 0: t += 1
        if phi == 0: t = n - 1
        for lam in range(n - t, n + 1):
            psi = phi >> (n - lam); sz = 1 << (n - lam)
            for l in range(L):
                if not active[l]: continue
                # copia su scrittura
                s = idx[lam, l]
                if ref[lam, s] > 1:
                    ninact[lam] -= 1; s2 = inact[lam, ninact[lam]]; ref[lam, s] -= 1; ref[lam, s2] = 1
                    a1 = offP[lam] + s * sz; a2 = offP[lam] + s2 * sz
                    for i in range(sz): P[a2 + i] = P[a1 + i]; C[a2 + i, 0] = C[a1 + i, 0]; C[a2 + i, 1] = C[a1 + i, 1]
                    idx[lam, l] = s2; s = s2
                bp = offP[lam] + s * sz; bq = offP[lam - 1] + idx[lam - 1, l] * (2 * sz)
                if psi % 2 == 0:
                    for be in range(sz): P[bp + be] = _f(P[bq + 2 * be], P[bq + 2 * be + 1])
                else:
                    for be in range(sz):
                        a = P[bq + 2 * be]; b = P[bq + 2 * be + 1]
                        P[bp + be] = b + a if C[bp + be, 0] == 0 else b - a
        # ---- decisione ----
        if frozen[phi]:
            for l in range(L):
                if not active[l]: continue
                s = idx[n, l]
                if ref[n, s] > 1:
                    ninact[n] -= 1; s2 = inact[n, ninact[n]]; ref[n, s] -= 1; ref[n, s2] = 1
                    P[offP[n] + s2] = P[offP[n] + s]; C[offP[n] + s2, 0] = C[offP[n] + s, 0]; C[offP[n] + s2, 1] = C[offP[n] + s, 1]
                    idx[n, l] = s2; s = s2
                fb = _fb(st[l], taps); PM[l] += _pen(P[offP[n] + s], fb); C[offP[n] + s, phi % 2] = fb
                st[l] = ((st[l] << 1) & rmask) if mreg > 0 else 0
        else:
            nc = 0
            for l in range(L):
                if not active[l]: continue
                llr = P[offP[n] + idx[n, l]]; fb = _fb(st[l], taps)
                for u in range(2):
                    cand[nc] = PM[l] + _pen(llr, u ^ fb); cpath[nc] = l; cbit[nc] = u; nc += 1
            keep = np.zeros(2 * L, np.bool_)
            if nc <= L:
                for i in range(nc): keep[i] = True
            else:
                o = np.argsort(cand[:nc])
                for i in range(L): keep[o[i]] = True
            # uccidi i percorsi senza continuazione
            for i in range(0, nc, 2):
                if not keep[i] and not keep[i + 1]:
                    l = cpath[i]; active[l] = False; pinact[npin] = l; npin += 1
                    for lam in range(n + 1):
                        s = idx[lam, l]; ref[lam, s] -= 1
                        if ref[lam, s] == 0: inact[lam, ninact[lam]] = s; ninact[lam] += 1
            for i in range(0, nc, 2):
                l = cpath[i]; k0 = keep[i]; k1 = keep[i + 1]
                if not k0 and not k1: continue
                pm0 = cand[i]; pm1 = cand[i + 1]; h = cur[l]
                if k0 and k1:
                    npin -= 1; l2 = pinact[npin]; active[l2] = True
                    for lam in range(n + 1):
                        s = idx[lam, l]; idx[lam, l2] = s; ref[lam, s] += 1
                    st[l2] = st[l]
                    pairs = ((l, 0, pm0), (l2, 1, pm1))
                    for (pl, ub, pmv) in pairs:
                        s = idx[n, pl]
                        if ref[n, s] > 1:
                            ninact[n] -= 1; s2 = inact[n, ninact[n]]; ref[n, s] -= 1; ref[n, s2] = 1
                            P[offP[n] + s2] = P[offP[n] + s]; C[offP[n] + s2, 0] = C[offP[n] + s, 0]; C[offP[n] + s2, 1] = C[offP[n] + s, 1]
                            idx[n, pl] = s2; s = s2
                        fb = _fb(st[pl], taps); C[offP[n] + s, phi % 2] = ub ^ fb; PM[pl] = pmv; hpar[nh] = h; hbit[nh] = ub; cur[pl] = nh; nh += 1
                        st[pl] = (((st[pl] << 1) | ub) & rmask) if mreg > 0 else 0
                else:
                    ub = 0 if k0 else 1; s = idx[n, l]
                    if ref[n, s] > 1:
                        ninact[n] -= 1; s2 = inact[n, ninact[n]]; ref[n, s] -= 1; ref[n, s2] = 1
                        P[offP[n] + s2] = P[offP[n] + s]; C[offP[n] + s2, 0] = C[offP[n] + s, 0]; C[offP[n] + s2, 1] = C[offP[n] + s, 1]
                        idx[n, l] = s2; s = s2
                    fb = _fb(st[l], taps); C[offP[n] + s, phi % 2] = ub ^ fb; PM[l] = pm0 if k0 else pm1; hpar[nh] = h; hbit[nh] = ub; cur[l] = nh; nh += 1
                    st[l] = (((st[l] << 1) | ub) & rmask) if mreg > 0 else 0
            if nh > len(hpar) - 2 * L - 1:      # compatta la storia
                pass
        # ---- propagazione delle somme parziali ----
        if phi % 2 == 1:
            lam = n; pc = phi
            while pc % 2 == 1 and lam > 1:
                psi = pc >> 1; sz = 1 << (n - lam)
                for l in range(L):
                    if not active[l]: continue
                    s = idx[lam - 1, l]
                    if ref[lam - 1, s] > 1:
                        sz2 = 2 * sz; ninact[lam - 1] -= 1; s2 = inact[lam - 1, ninact[lam - 1]]; ref[lam - 1, s] -= 1; ref[lam - 1, s2] = 1
                        a1 = offP[lam - 1] + s * sz2; a2 = offP[lam - 1] + s2 * sz2
                        for i in range(sz2): P[a2 + i] = P[a1 + i]; C[a2 + i, 0] = C[a1 + i, 0]; C[a2 + i, 1] = C[a1 + i, 1]
                        idx[lam - 1, l] = s2; s = s2
                    bc = offP[lam] + idx[lam, l] * sz; bd = offP[lam - 1] + s * (2 * sz); col = psi % 2
                    for be in range(sz):
                        C[bd + 2 * be, col] = C[bc + be, 0] ^ C[bc + be, 1]; C[bd + 2 * be + 1, col] = C[bc + be, 1]
                lam -= 1; pc = psi
    # ---- uscita ----
    out = np.zeros((L, K), np.int8); pm = np.full(L, 1e300); ok = np.zeros(L, np.bool_)
    for l in range(L):
        if not active[l]: continue
        h = cur[l]; j = K - 1
        while h > 0: out[l, j] = hbit[h]; h = hpar[h]; j -= 1
        pm[l] = PM[l]; ok[l] = True
    o = np.argsort(pm)
    return out[o], pm[o], ok[o]
def conv(u, taps):
    """v_i = u_i xor sum_j taps[j] u_{i-1-j}"""
    v = u.copy()
    for j, t in enumerate(taps):
        if t: v[j + 1:] ^= u[:len(u) - j - 1]
    return v
PAC = np.array([0, 1, 1, 0, 1, 1], np.int64)     # 1+D^2+D^3+D^5+D^6 (0o133)
NOTAPS = np.zeros(0, np.int64)
def decode(ch, K, design, L=32, check=None, taps=NOTAPS):
    N = len(ch); A = info_set(N, K, design); fr = np.ones(N, np.int8); fr[A] = 0
    out, pm, ok = scl(np.ascontiguousarray(ch, dtype=np.float64), fr, L, taps)
    for i in range(L):
        if not ok[i]: break
        h = out[i].astype(np.int64)
        if check is None or check(h): return h, True
    return out[0].astype(np.int64), check is None

# ---------- costruzione Monte Carlo (decodifica genio, parola nulla) ----------
def mc_reliab(N, design, trials=2000, seed=0, chunk=50):
    """stima P(errore) di ogni canale sintetico: LLR canale ~ N(m, 2m), trasformazione f/g con u noti (=0)"""
    rng = np.random.default_rng(seed); err = np.zeros(N)
    for _ in range(trials // chunk):
        Z = design + np.sqrt(2 * design) * rng.standard_normal((chunk, N))
        Z = Z[:, None, :]
        while Z.shape[2] > 1:
            a, b = Z[:, :, 0::2], Z[:, :, 1::2]
            left = np.sign(a) * np.sign(b) * np.minimum(np.abs(a), np.abs(b)); right = a + b
            Z = np.stack([left, right], 2).reshape(chunk, 2 * Z.shape[1], -1)
        z = Z[:, :, 0]; err += (z < 0).sum(0) + .5 * (z == 0).sum(0)
    return err / (trials // chunk * chunk)
