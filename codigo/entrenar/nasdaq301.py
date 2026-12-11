"""¿La red es «comprar el Nasdaq»? Nasdaq-100 aproximado con los mismos datos (bolsa y SIC de la ficha SEC): las 100 más grandes que cotizan en Nasdaq, sin financieras, por valor; y una «inclinación a tecnología» simple."""
import json, os, base64, numpy as np, pandas as pd
D = np.load('C:/ie-cache/297/datos/datos297.npz'); W = D['w'].astype(float); EX = D['ex_real'].astype(float); meses, ini, fin = D['meses'], D['ini'], D['fin']
R, _, _ = pd.read_pickle('C:/ie-cache/297/mes297.pkl'); ids = R.id.iloc[np.load('C:/ie-cache/297/spy297_real.npz')['idx']].values
c = json.load(open('C:/ie-cache/297/id_cik297.json')); nas = {}; fin_ = {}
for i in set(ids):
    d = json.load(open(f'C:/ie-cache/subs286/{str(c[i]).zfill(10)}.json', encoding='utf8'))
    nas[i] = 'Nasdaq' in (d.get('exchanges') or []); s = int(d.get('sic') or 0); fin_[i] = 6000 <= s <= 6999
SEC = np.frombuffer(base64.b64decode(open('C:/ie-cache/297/sector297.b64').read()), np.uint8)
isn = np.array([nas[i] for i in ids]); isf = np.array([fin_[i] for i in ids])
def serie(fw):
    out = []
    for j, q in enumerate(meses):
        if q // 12 < 2017: continue
        r = np.arange(ini[j], fin[j]); w = W[r] / W[r].sum(); wq = fw(r, w); out.append((q, ((wq - w) * EX[r]).sum()))
    return pd.DataFrame(out, columns=['m', 'd'])
def nq(r, w):
    ok = isn[r] & ~isf[r]; o = np.argsort(-w * ok)[:100]; m = np.zeros(len(r)); m[o] = w[o] * ok[o]; return m / m.sum()
def tec(r, w, k=1.5):   # tecnología (BusEq) ×1,5, el resto escalado
    t = SEC[r] == 6; v = w * np.where(t, k, 1.); v[~t] *= (1 - v[t].sum()) / v[~t].sum(); return v
def boot(v):
    g = np.random.default_rng(1); b = 6; n = len(v); qs = np.array([v[((g.integers(0, n, n // b + 1)[:, None] + np.arange(b)) % n).ravel()[:n]].mean() for _ in range(5000)]); return np.percentile(qs, [2.5, 97.5]) * 400, np.mean(qs <= 0)
for nom, f in [('Nasdaq-100 aprox.', nq), ('SPY con tecnología x1,5', tec)]:
    d = serie(f); (a, b), p = boot(d.d.values)
    print(f'{nom}: 2017-2026 {d.d.mean()*400:+.2f} [{a:+.2f} {b:+.2f}] p {p:.4f} | 2021-2026 {d[d.m//12>=2021].d.mean()*400:+.2f}')
    print('   por año', (d.groupby(d.m // 12).d.mean() * 400).round(1).to_dict())
r = np.arange(ini[-1], fin[-1]); w = W[r] / W[r].sum(); print('peso tecnología en el SPY hoy %.1f%%' % (100 * w[SEC[r] == 6].sum()), '| empresas Nasdaq-100 aprox. hoy', (nq(r, w) > 0).sum())
