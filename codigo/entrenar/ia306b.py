"""#306 H1/H2: modelo sustituto que imita g y de dónde sale la ganancia."""
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.inspection import permutation_importance
exec(open('ia306.py', encoding='utf8').read().split("f = lambda")[0])
ok = np.isfinite(G); yrs = np.zeros(len(W), int)
for j, q in enumerate(meses): yrs[ini[j]:fin[j]] = q // 12
# g demeaned por mes (lo que importa en el softmax)
gd = G.copy()
for j in range(len(meses)):
    r = slice(ini[j], fin[j]); gd[r] = G[r] - np.nanmean(G[r])
Xc = np.nan_to_num(X); tr = ok & (yrs <= 2021); te = ok & (yrs >= 2022)
lin = Ridge(1.0).fit(Xc[tr], gd[tr]); hgb = HistGradientBoostingRegressor(max_iter=300, learning_rate=.05).fit(Xc[tr], gd[tr])
r2 = lambda m: 1 - np.mean((m.predict(Xc[te]) - gd[te]) ** 2) / np.var(gd[te])
print(f'H1 cuánto de la decisión de la red explica un modelo simple (fuera de muestra 2022-26): lineal R² {r2(lin):.2f} | árbol R² {r2(hgb):.2f}')
s = np.where(te)[0]; s = np.random.default_rng(0).choice(s, 6000, replace=False)
pi = permutation_importance(hgb, Xc[s], gd[s], n_repeats=3, random_state=0)
imp = pd.Series(pi.importances_mean, index=COLS).sort_values(ascending=False); print("   R² base de la muestra", round(hgb.score(Xc[s], gd[s]),3))
print('   lo que más mira (parte de la importancia):'); print("   caída de R² al desordenar cada dato:"); print(imp.head(12).round(3).to_string())
c = pd.Series([np.corrcoef(Xc[ok][:, i], gd[ok])[0, 1] if Xc[ok][:, i].std() > 0 else 0 for i in range(len(COLS))], index=COLS)
print('   signo (correlación con la apuesta) de las 12:'); print(c[imp.head(12).index].round(2).to_string())
# H2: de dónde sale la ganancia
import sys; sys.exit() if 0 else None
top = []; rest = []
for j, q in enumerate(meses):
    r = np.arange(ini[j], fin[j])
    if q // 12 < 2017 or not np.isfinite(G[r]).all(): continue
    w = W[r] / W[r].sum(); lo = B[r] + G[r]; e = np.exp(lo - lo.max()); wn = e / e.sum(); dv = wn - w; o = np.argsort(-np.abs(dv))
    top.append((dv[o[:10]] * EX[r][o[:10]]).sum()); rest.append((dv[o[10:]] * EX[r][o[10:]]).sum())
print(f'H2 ganancia bruta 2017-26: 10 apuestas más grandes {np.mean(top)*400:+.2f} | las otras {np.mean(rest)*400:+.2f}')
