"""#303: cartera = ½ red contra SPY (#297) + ½ red contra Nasdaq-100 (302e). Mide contra SPY y contra el Nasdaq-100 aprox."""
import glob, numpy as np, pandas as pd
DS = np.load('C:/ie-cache/297/datos/datos297.npz'); DQ = np.load('C:/ie-cache/302/datos/datos297.npz')
EX = DS['ex_real'].astype(float); ii = DS['ii']; meses, ini, fin = DS['meses'], DS['ini'], DS['fin']
def logit(glb, lam):
    f = np.full(len(EX), np.nan)
    for p in glob.glob(f'{glb}/f293_real_mult_{lam}_*.npz'): z = np.load(p); f[z['filas']] = z['base'] + z['g']
    return f
FS, FQ = logit('C:/ie-cache/kaggle287/sal297-[0-9]', '5.0'), logit('C:/ie-cache/kaggle287/sal302e[12]', '2.0')
def sm(x): e = np.exp(x - x.max()); return e / e.sum()
def boot(v):
    g = np.random.default_rng(1); b = 6; n = len(v); qs = np.array([v[((g.integers(0, n, n // b + 1)[:, None] + np.arange(b)) % n).ravel()[:n]].mean() for _ in range(5000)]); return np.percentile(qs, [2.5, 97.5]) * 400, np.mean(qs <= 0)
res = {}
for nom, mezcla in [('sólo SPY', (1, 0)), ('sólo Nasdaq', (0, 1)), ('juntas ½+½', (.5, .5))]:
    out = []; prev = None
    for j, q in enumerate(meses):
        r = np.arange(ini[j], fin[j])
        if q // 12 < 2014 or not (np.isfinite(FS[r]).all() and np.isfinite(FQ[r]).all()): continue
        wn = mezcla[0] * sm(FS[r]) + mezcla[1] * sm(FQ[r]); cur = pd.Series(wn, index=ii[r]); rot = 0 if prev is None else np.abs(cur.subtract(prev, fill_value=0)).sum() / 2; prev = cur
        ws = DS['w'][r].astype(float); ws /= ws.sum(); wq = DQ['w'][r].astype(float); wq /= wq.sum()
        if q // 12 >= 2017: out.append((q, ((wn - ws) * EX[r]).sum() - .004 * rot, ((wn - wq) * EX[r]).sum() - .004 * rot))
    d = pd.DataFrame(out, columns=['m', 'spy', 'nq'])
    for c in ['spy', 'nq']:
        (a, b), p = boot(d[c].values); ya = (d.groupby(d.m // 12)[c].mean() * 400).round(1)
        print(f'{nom:12s} contra {c.upper():3s}: {d[c].mean()*400:+.2f} [{a:+.2f} {b:+.2f}] p {p:.4f} | 2021-26 {d[d.m//12>=2021][c].mean()*400:+.2f} | peor año {ya.idxmin()} {ya.min():+.1f} | 2024 {ya.get(2024):+.1f}')
