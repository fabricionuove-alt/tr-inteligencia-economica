"""#274 evalúa (CPU). python eval274.py real|ensayo1 lam1 lam2 ..."""
import sys, os, numpy as np, pandas as pd
MODO = sys.argv[1]; FORMAS = ['mult', 'suma']; LAMS = ['5.0', '15.0', '50.0']
Z = np.load('C:/ie-cache/nn/panel270.npz'); ii = Z['i']
S = np.load(f'C:/ie-cache/nn/spy274_{MODO}.npz'); idx, mm, W, EX = S['idx'], S['m'], S['w'].astype(float), S['ex'].astype(float)
y = np.where(Z['muerta'] == 1, -.3, Z['ret'])[idx]; spy = pd.Series(W * y).groupby(mm).sum()
def ci(v, b=6):
    g = np.random.default_rng(1); v = np.asarray(v); n = len(v); q = np.array([v[((g.integers(0, n, n // b + 1)[:, None] + np.arange(b)) % n).ravel()[:n]].mean() for _ in range(5000)]); return v.mean(), *np.percentile(q, [2.5, 97.5]), np.mean(q <= 0)
import glob
def carga(fo, lam):
    f = np.full(len(idx), np.nan); n = 0
    for p in glob.glob(os.environ.get('RAIZ', 'C:/ie-cache/kaggle274/sal-*') + f'/f274_{MODO}_{fo}_{lam}_*.npz'):
        z = np.load(p); f[z['filas']] = z['g']; n += 1
    print(f'   {fo} λ {lam}: {n} años bajados', flush=True); return f
def corre(f):
    din = []; prev = None; vS = vC = 10000.
    for q in sorted(set(mm)):
        r = np.where(mm == q)[0]
        if q // 12 < 2014 or not np.isfinite(f[r]).all(): continue
        w = W[r]; wn = w * np.exp(f[r]) if FO == 'mult' else np.maximum(w + f[r] / len(r), 0); wn /= wn.sum(); cur = pd.Series(wn, index=ii[idx[r]])
        rot = 0 if prev is None else np.abs(cur.subtract(prev, fill_value=0)).sum() / 2; prev = cur
        d = ((wn - w) * EX[r]).sum() - .004 * rot; din.append((q, d, np.abs(wn - w).sum() / 2, rot))
        if q % 3 == 0 and q // 12 >= 2021: vS *= 1 + spy[q]; vC *= 1 + spy[q] + d
    return pd.DataFrame(din, columns=['m', 'd', 'activo', 'rot']), vS, vC
el = {}
for FO in FORMAS:
  for lam in LAMS:
    D, _, _ = corre(carga(FO, lam)); E = D[D.m // 12 <= 2020]; el[(FO, lam)] = E.d.mean()
    print(f'elección 2014-2020 {FO} λ {lam}: {E.d.mean() * 400:+.2f} pts/año, se aparta {E.activo.mean():.1%} del SPY, rota {E.rot.mean():.1%} por mes')
FO, lam = max(el, key=el.get); D, vS, vC = corre(carga(FO, lam)); E = D[D.m // 12 >= 2021]; r = ci(E.d)
print(f'{MODO} ELEGIDO {FO} λ {lam} | 2021-2026 ({len(E)} meses): {r[0] * 400:+.2f} pts/año [{r[1] * 400:+.2f} {r[2] * 400:+.2f}] p {r[3]:.4f} | se aparta {E.activo.mean():.1%} | por año {(E.groupby(E.m // 12).d.mean() * 400).round(2).to_dict()}')
print(f'   10.000 2021-2026: SPY {vS:,.0f} | red {vC:,.0f}')
print('CRITERIO274', MODO, 'le_gana_al_spy', bool(r[0] > 0 and r[3] < .05))
