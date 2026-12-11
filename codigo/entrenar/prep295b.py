"""#295: como prep286 + sin filas malas (malo295) y valor de mercado corregido (cap295, ONC/13). -> kaggle295/datos/datos295.npz, nn/spy295_*.npz"""
import json, glob, os, numpy as np, pandas as pd
inv = json.load(open('C:/ie-cache/id_cik286.json')); EXT = {}; SIEMPRE = set()
for h, c in inv.items():
    f = f'C:/ie-cache/subs286/{c}.json'
    if not os.path.exists(f): raise SystemExit(f'falta ficha {c}')
    d = json.load(open(f)); r = d['filings']['recent']; fe = [x for x, fo in zip(r['filingDate'], r['form']) if fo in ('20-F', '40-F', '20-F/A', '40-F/A')]
    for extra in d['filings'].get('files', []):
        g = f'C:/ie-cache/subs286/{c}-{extra["name"]}'
        if os.path.exists(g):
            e = json.load(open(g)); fe += [x for x, fo in zip(e['filingDate'], e['form']) if fo in ('20-F', '40-F', '20-F/A', '40-F/A')]
    EXT[h] = sorted(int(x[:4]) * 12 + int(x[5:7]) - 1 for x in fe)
    if fe and '10-K' not in r['form']: EXT[h] = [0] + EXT[h]; SIEMPRE.add(h)   # sólo informes de extranjero: extranjera en todos los meses
R, _, _ = pd.read_pickle('C:/ie-cache/mes270.pkl')
D = dict(np.load('C:/ie-cache/kaggle282/datos/datos282.npz')); S = {k: dict(np.load(f'C:/ie-cache/nn/spy274_{k}.npz')) for k in ('real', 'ensayo1')}
ids = R.id.iloc[S['real']['idx']].values; mm = S['real']['m']
fuera = np.array([i in SIEMPRE or any(q - 60 <= x < q for x in EXT.get(i, ())) for i, q in zip(ids, mm)])
print('filas fuera', fuera.sum(), 'de', len(fuera), '| por año:', pd.Series(fuera).groupby(mm // 12).sum().to_dict())
print('ejemplos fuera:', sorted(set(ids[fuera]))[:5], len(set(ids[fuera])), 'empresas')
k = ~fuera & ~np.load('C:/ie-cache/malo295.npy')[S['real']['idx']]; m2 = mm[k]; meses, ini = np.unique(m2, return_index=True); fin = np.append(ini[1:], k.sum())
Z = np.load('C:/ie-cache/nn/panel270.npz'); idx = S['real']['idx'][k]
y = np.where(Z['muerta'] == 1, -.3, Z['ret']).astype(np.float64)[idx]; cap = np.load('C:/ie-cache/cap295.npy')[idx]
w = cap / pd.Series(cap).groupby(m2).transform('sum').values; spy = pd.Series(w * y).groupby(m2).transform('sum').values; exr = y - spy
z = pd.Series(Z['broa'][idx]).groupby(m2).rank(pct=True).fillna(.5).values - .5
ex1 = exr + .06 * z; ex1 = ex1 - pd.Series(w * ex1).groupby(m2).transform('sum').values
E = D['estado'].copy(); top = np.array([np.sort(w[ini[j]:fin[j]])[-10:].sum() for j in range(len(meses))]); tops = pd.Series(top, index=meses)
E[:, 0] = (top - .25) / .05; E[:, 3] = (tops - tops.shift(12)).fillna(0).values / .03
sg = np.where(E[:, 2][np.searchsorted(meses, m2)] <= 0, 1., -1.); ex2 = exr + .06 * z * sg; ex2 = ex2 - pd.Series(w * ex2).groupby(m2).transform('sum').values
for nom, ex in (('real', exr), ('ensayo1', ex1)):
    np.savez(f'C:/ie-cache/nn/spy295_{nom}.npz', idx=idx, m=m2, w=w.astype(np.float32), ex=ex.astype(np.float32), meses=meses, ini=ini, fin=fin)
D2 = {'x': D['x'][k], 'ii': D['ii'][k], 'w': w.astype(np.float32), 'ex_real': exr.astype(np.float32), 'ex_ensayo1': ex1.astype(np.float32), 'ex_ensayo2': ex2.astype(np.float32),
      'meses': meses, 'ini': ini, 'fin': fin, 'estado': E, 'cols': D['cols'], 'lcap': np.log(cap).astype(D['lcap'].dtype)}
os.makedirs('C:/ie-cache/kaggle295/datos', exist_ok=True); np.savez_compressed('C:/ie-cache/kaggle295/datos/datos295.npz', **D2)
print('ok filas', k.sum(), 'acciones por mes', int(np.median(fin - ini)), '| peso top10 medio', round(top.mean(), 3))
