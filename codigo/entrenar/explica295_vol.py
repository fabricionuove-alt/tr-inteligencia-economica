"""Volatilidad y Sharpe de #295 (λ5, 5 semillas), misma cuenta que explica_factores 'escalonada' (3 tramos, costo 0,4 % de la rotación). Sólo CPU."""
import glob, numpy as np, pandas as pd
S = np.load('C:/ie-cache/nn/spy295_real.npz'); idx, mm, W = S['idx'], S['m'], S['w'].astype(float)
Wn = W / pd.Series(W).groupby(mm).transform('sum').values
L = np.full(len(idx), np.nan); n = 0
for p in glob.glob('C:/ie-cache/kaggle287/sal295-[0-9]/f293_real_mult_5.0_*.npz'): z = np.load(p); L[z['filas']] = z['base'] + z['g']; n += 1
print('archivos', n, 'filas con peso', np.isfinite(L).sum())
e = np.exp(L - pd.Series(L).groupby(mm).transform('max').values); w5 = e / pd.Series(e).groupby(mm).transform('sum').values
A = np.load('C:/ie-cache/precios273.npz'); pix = {k: j for j, k in enumerate(A['ids'])}; P = A['p'].astype(float); M0 = int(A['M0'])
R, _, _ = pd.read_pickle('C:/ie-cache/mes270.pkl'); ids = R.id.iloc[idx].values; jj = np.array([pix[k] for k in ids])
Z = np.load('C:/ie-cache/nn/panel270.npz'); muerta = Z['muerta'][idx] == 1
c = mm - M0 + 1; v = c + 1 < P.shape[1]; r1 = np.full(len(idx), np.nan); r1[v] = P[jj[v], c[v] + 1] / P[jj[v], c[v]] - 1
r1 = np.where(np.isnan(r1), np.where(muerta, -.3, 0.), r1)
df = pd.DataFrame({'m': mm, 'id': ids, 'W': Wn, 'w5': w5, 'r1': r1}); df = df[np.isfinite(df.w5)]
df['W'] = df.W / df.groupby('m').W.transform('sum')
MESES = sorted(df.m.unique()); G = {q: g.set_index('id') for q, g in df.groupby('m')}
rB = pd.Series({q: (G[q].W * G[q].r1).sum() for q in MESES})
rf = pd.read_pickle('C:/ie-cache/explica/series_sp.pkl')['rf']
filas = []; prev = None
for k, q in enumerate(MESES):
    cur = G[q]; ws = [G[MESES[k - j]]['w5'] for j in range(3) if k - j >= 0 and MESES[k - j] == q - j]
    C = pd.concat(ws, axis=1).fillna(0).mean(axis=1) if len(ws) == 3 else cur['w5']
    r = cur.r1.reindex(C.index).fillna(rB[q]); a = C.subtract(cur.W, fill_value=0); act = (a * r.reindex(a.index).fillna(rB[q])).sum()
    rot = .5 * C.subtract(prev, fill_value=0).abs().sum() if prev is not None else 0.; prev = C
    filas.append((q, act - .004 * rot))
neto = pd.DataFrame(filas, columns=['m', 'neto']).set_index('m').neto
for a, b in ((2017, 2026), (2021, 2026)):
    k = neto.index[(neto.index // 12 >= a) & (neto.index // 12 <= b)]; d = neto[k]; B = rB[k]; Rr = B + d; F = rf.reindex(k).ffill().bfill()
    vb, vc = B.std() * 12 ** .5, Rr.std() * 12 ** .5
    print(f'{a}-{b} ({len(k)} m): activo {d.mean()*1200:+.2f} | SPY {B.mean()*1200:.1f}%/a vol {vb*100:.1f}% Sharpe {(B-F).mean()*12/vb:.2f} | #295 {Rr.mean()*1200:.1f}%/a vol {vc*100:.1f}% Sharpe {(Rr-F).mean()*12/vc:.2f} | beta {np.cov(Rr,B)[0,1]/B.var():.2f} TE {d.std()*12**.5*100:.1f} IR {d.mean()*12/(d.std()*12**.5):.2f}')
# serie mensual pública (fecha = mes de la decisión; retornos del mes siguiente)
out = pd.DataFrame({'mes': [f'{q//12}-{q%12+1:02d}' for q in neto.index], 'spy': rB[neto.index].values, 'red295_neta': (rB[neto.index] + neto).values, 'activo_neto': neto.values, 'letra_tesoro': rf.reindex(neto.index).ffill().bfill().values})
out.round(6).to_csv('C:/ie-cache/explica/serie_mensual_295.csv', index=False); print('serie', len(out), out.mes.iloc[0], out.mes.iloc[-1])
