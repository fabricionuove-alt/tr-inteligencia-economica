"""#306: por qué gana la red #305 (mirada de IA) y perillas para que gane más. Elegir en 2017-2020, juzgar en 2021-2026."""
import numpy as np, pandas as pd, glob
D = np.load('C:/ie-cache/305nq/datos/datos297.npz', allow_pickle=True)
W = D['w'].astype(float); EX = D['ex_real'].astype(float); X = D['x'].astype(float); ii = D['ii']; meses, ini, fin = D['meses'], D['ini'], D['fin']; COLS = [str(c) for c in D['cols']]
def carga(c, lam='2.0'):
    B = np.full(len(W), np.nan); G = np.full(len(W), np.nan)
    for p in glob.glob(f'C:/ie-cache/kaggle287/{c}/f293_real_mult_{lam}_*.npz'): z = np.load(p); B[z['filas']] = z['base']; G[z['filas']] = z['g']
    return B, G
Bn, Gn = carga('sal305n'); Bc, Gc = carga('sal305c'); B = Bn; G = (5 * Gn + 20 * Gc) / 25
def ev(B, G, T=1., k=None, half=0, de=2017, a=2026):
    filas = []; prev = None; ema = {}
    for j, q in enumerate(meses):
        r = np.arange(ini[j], fin[j])
        if q // 12 < 2014 or not np.isfinite(G[r]).all(): continue
        g = G[r].copy()
        if half > 0:
            al = 1 - 0.5 ** (1 / half); g = np.array([ema.get(i, x) * (1 - al) + al * x for i, x in zip(ii[r], g)]); ema.update(zip(ii[r], g))
        w = W[r] / W[r].sum(); lo = B[r] + T * g; e = np.exp(lo - lo.max()); wn = e / e.sum()
        if k is not None:
            K = np.argsort(-(wn - w))[:k]; m = np.zeros(len(r), bool); m[K] = True; wf = w.copy(); wf[m] = wn[m]; wf[~m] *= (1 - wn[m].sum()) / w[~m].sum(); wn = wf
        cur = pd.Series(wn, index=ii[r]); rot = 0 if prev is None else np.abs(cur.subtract(prev, fill_value=0)).sum() / 2; prev = cur
        filas.append((q, ((wn - w) * EX[r]).sum() - .004 * rot, rot))
    d = pd.DataFrame(filas, columns=['m', 'd', 'rot']); d = d[(d.m // 12 >= de) & (d.m // 12 <= a)]; v = d.d.values
    g_ = np.random.default_rng(1); b = 6; n = len(v); qs = np.array([v[((g_.integers(0, n, n // b + 1)[:, None] + np.arange(b)) % n).ravel()[:n]].mean() for _ in range(3000)])
    return v.mean() * 400, np.mean(qs <= 0), d.rot.mean() * 100
f = lambda t: f'{t[0]:+.2f} p {t[1]:.3f} rot {t[2]:.0f}%'
print('base 25 semillas | 2017-20', f(ev(B, G, a=2020)), '| 2017-26', f(ev(B, G)))
print('\nH3 temperatura (elegir en 2017-2020):'); R3 = {T: ev(B, G, T=T, a=2020) for T in [.5, .75, 1, 1.5, 2, 3]}
for T, v in R3.items(): print(f'  T {T}: {f(v)}')
print('\nH4 sólo k apuestas:'); R4 = {k: ev(B, G, k=k, a=2020) for k in [5, 10, 20, 50, None]}
for k, v in R4.items(): print(f'  k {k}: {f(v)}')
print('\nH5 semillas 2017-2020: 5 →', f(ev(Bn, Gn, a=2020)), '| 20 →', f(ev(Bc, Gc, a=2020)), '| 25 →', f(ev(B, G, a=2020)))
print('   (2017-2026: 5 →', f(ev(Bn, Gn)), '| 20 →', f(ev(Bc, Gc)), ')')
print('\nH6 suavizado:'); R6 = {h: ev(B, G, half=h, a=2020) for h in [0, 1, 2, 3]}
for h, v in R6.items(): print(f'  media vida {h}: {f(v)}')
bT = max(R3, key=lambda t: R3[t][0]); bk = max(R4, key=lambda t: R4[t][0] if t is not None else R4[t][0] - 1e-9); bh = max(R6, key=lambda t: R6[t][0])
print(f'\nELEGIDAS en 2017-2020: T {bT}, k {bk}, media vida {bh}')
print('JUICIO 2021-2026 (una sola vez):')
print('  red tal cual      ', f(ev(B, G, de=2021)))
print('  T elegida         ', f(ev(B, G, T=bT, de=2021)))
print('  k elegida         ', f(ev(B, G, k=bk, de=2021)))
print('  suavizado elegido ', f(ev(B, G, half=bh, de=2021)))
print('  las tres juntas   ', f(ev(B, G, T=bT, k=bk, half=bh, de=2021)))
np.savez('C:/ie-cache/306/sel.npz', T=bT, k=-1 if bk is None else bk, h=bh)
