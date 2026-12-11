"""#297: la red #295 sin reentrenar, medida en el universo con las empresas recuperadas (las nuevas, a su peso del índice)."""
import glob, numpy as np, pandas as pd
R, _, _ = pd.read_pickle('C:/ie-cache/297/mes297.pkl'); R0, _, _ = pd.read_pickle('C:/ie-cache/mes270.pkl')
S7 = np.load('C:/ie-cache/297/spy297_real.npz'); S5 = np.load('C:/ie-cache/nn/spy295_real.npz')
D = np.load('C:/ie-cache/297/datos/datos297.npz'); W = D['w'].astype(float); EX = D['ex_real'].astype(float); ii = D['ii']; meses, ini, fin = D['meses'], D['ini'], D['fin']
k7 = pd.MultiIndex.from_arrays([R.id.iloc[S7['idx']].values, S7['m']]); k5 = pd.MultiIndex.from_arrays([R0.id.iloc[S5['idx']].values, S5['m']])
f5 = np.full(len(S5['idx']), np.nan)
for p in glob.glob('C:/ie-cache/kaggle287/sal295-[0-9]/f293_real_mult_5.0_*.npz'): z = np.load(p); f5[z['filas']] = z['base'] + z['g']
pos = pd.Series(np.arange(len(k5)), index=k5); j = pos.reindex(k7).values; vieja = np.isfinite(j)
print('filas #297', len(k7), '| ya estaban en #295', vieja.sum(), '| nuevas', (~vieja).sum())
filas = []; prev = None; nuevo = []
for t, q in enumerate(meses):
    r = np.arange(ini[t], fin[t])
    if q // 12 < 2014: continue
    w = W[r] / W[r].sum(); v = vieja[r]; fo = f5[j[r[v]].astype(int)]
    if not np.isfinite(fo).all(): continue
    e = np.exp(fo - fo.max()); wo = e / e.sum(); s = w[~v].sum()
    wn = np.zeros(len(r)); wn[v] = wo * (1 - s); wn[~v] = w[~v]
    cur = pd.Series(wn, index=ii[r]); rot = 0 if prev is None else np.abs(cur.subtract(prev, fill_value=0)).sum() / 2; prev = cur
    filas.append((q, ((wn - w) * EX[r]).sum() - .004 * rot)); nuevo.append((q, s))
d = pd.DataFrame(filas, columns=['m', 'd']); d = d[d.m // 12 >= 2017]; v = d.d.values
g = np.random.default_rng(1); b = 6; n = len(v); qs = np.array([v[((g.integers(0, n, n // b + 1)[:, None] + np.arange(b)) % n).ravel()[:n]].mean() for _ in range(5000)])
print(f'#295 en el universo #297: 2017-2026 {v.mean()*400:+.2f} [{np.percentile(qs,2.5)*400:+.2f} {np.percentile(qs,97.5)*400:+.2f}] p {np.mean(qs<=0):.4f} | 2021-2026 {d[d.m//12>=2021].d.mean()*400:+.2f}')
print('por año', (d.groupby(d.m // 12).d.mean() * 400).round(1).to_dict())
N = pd.DataFrame(nuevo, columns=['m', 's']); print('peso de las recuperadas en el índice, por año:', (N.groupby(N.m // 12).s.mean() * 100).round(1).to_dict())
