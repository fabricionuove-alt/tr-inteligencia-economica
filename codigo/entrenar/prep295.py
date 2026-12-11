"""#295: datos286 sin filas con valor de mercado absurdo (salto > 20x sobre el último aceptado en 36 meses; o > 300 mil millones sin historia) y ONC ÷ 13."""
import numpy as np, pandas as pd, os
R, _, _ = pd.read_pickle('C:/ie-cache/mes270.pkl'); Z = np.load('C:/ie-cache/nn/panel270.npz')
cap = np.exp(Z['lv'].astype(np.float64)); m = Z['m']; rid = R.id.values
P = np.load('C:/ie-cache/explica/panel.npz', allow_pickle=True); onc = set(P['id'][P['tk'] == 'ONC']); print('ids ONC', onc)
for i in onc: cap[rid == i] /= 13
C = pd.read_csv('E:/FABRI INFLUENCIA/inteligencia-economica/datos/sp500/componentes.csv'); C['date'] = pd.to_datetime(C.date)
C['m'] = C.date.dt.year * 12 + C.date.dt.month - 1; C = C.sort_values('date').groupby('m').tickers.last()
norm = lambda t: str(t).upper().replace('.', '-'); TK = dict(zip(P['id'], P['tk']))
mi = C.reindex(range(int(m.min()), int(m.max()) + 1)).ffill(); MIEM = {q: set(norm(t) for t in v.split(',')) for q, v in mi.items() if isinstance(v, str)}
malo = np.zeros(len(cap), bool); o = np.lexsort((m, rid)); ult = {}
for k in o:
    c = cap[k]
    if not np.isfinite(c): continue
    i = rid[k]; u = ult.get(i); ref = u is not None and m[k] - u[1] <= 36
    mal = c > 1e11 and ((ref and c > 20 * u[0]) or (not ref and c > 3e11)) and norm(TK.get(i, '')) not in MIEM.get(int(m[k]), ())
    if mal: malo[k] = True
    elif c >= 5e7: ult[i] = (c, m[k])
S = dict(np.load('C:/ie-cache/nn/spy286_real.npz')); idx = S['idx']; mm = S['m']
print('filas malas en el universo #286:', malo[idx].sum(), 'de', len(idx))
t = pd.DataFrame({'id': rid[idx], 'm': mm, 'malo': malo[idx], 'cap': cap[idx]})
print(t[t.malo].groupby('id').agg(meses=('m', 'size'), desde=('m', 'min'), capmax=('cap', 'max')).sort_values('capmax').tail(15))
np.save('C:/ie-cache/malo295.npy', malo); np.save('C:/ie-cache/cap295.npy', cap)
