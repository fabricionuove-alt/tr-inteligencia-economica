"""#277 prepara: datos274 + estado del mercado por mes (conocido en el mes) + ensayo2 (señal que se da vuelta según las tasas)."""
import numpy as np, pandas as pd
D = dict(np.load('C:/ie-cache/kaggle274/datos/datos274.npz')); meses, ini, fin, W = D['meses'], D['ini'], D['fin'], D['w'].astype(float)
y = pd.read_csv('C:/ie-cache/fred/y10_mensual.csv'); f = pd.to_datetime(y.f); y = pd.Series(y.y10.astype(float).values, index=f.dt.year * 12 + f.dt.month - 1)
y = y.reindex(range(int(meses.min()) - 13, int(meses.max()) + 1)).bfill()   # antes de 2010: primer dato (sólo afecta 2009)
top = np.array([np.sort(W[ini[j]:fin[j]] / W[ini[j]:fin[j]].sum())[-10:].sum() for j in range(len(meses))]); tops = pd.Series(top, index=meses)
dtop = (tops - tops.shift(12)).fillna(0).values
E = np.stack([(top - .25) / .05, (y[meses].values - 3) / 1, (y[meses].values - y[meses - 12].values) / 1, dtop / .03], 1).astype(np.float32)
print('estado (top10, tasa, cambio tasa 12m, cambio top10 12m):'); print(pd.DataFrame(E, index=meses // 12).groupby(level=0).mean().round(2))
S = np.load('C:/ie-cache/nn/spy274_ensayo1.npz'); Z = np.load('C:/ie-cache/nn/panel270.npz'); mm = S['m']
z = pd.Series(Z['broa'][S['idx']]).groupby(mm).rank(pct=True).fillna(.5).values - .5
sg = np.where(pd.Series(E[:, 2], index=meses).reindex(mm).values <= 0, 1., -1.)
ex = D['ex_real'].astype(float) + .06 * z * sg; ex = ex - pd.Series(W * ex).groupby(mm).transform('sum').values
print('meses con señal al revés (tasa subiendo):', int((E[:, 2] > 0).sum()), 'de', len(meses), '| desde 2021:', int((E[meses // 12 >= 2021, 2] > 0).sum()))
D['estado'] = E; D['ex_ensayo2'] = ex.astype(np.float32)
import os; os.makedirs('C:/ie-cache/kaggle277/datos', exist_ok=True); np.savez_compressed('C:/ie-cache/kaggle277/datos/datos277.npz', **D)
