"""Documento 16. Paso 2: rendimiento activo MENSUAL de #286 contra el «SPY» sin extranjeras, factores, métricas de gestor.
Necesita C:/ie-cache/explica/panel.npz (explica_base.py). Sólo CPU.
Dos formas de llevar la cartera (las dos con costo 0,4 % × rotación de la cartera, como eval274):
  mensual    = se rearma todos los meses con la cartera del mes.
  escalonada = 1/3 en cada una de las carteras de los últimos 3 meses (Jegadeesh-Titman 1993), coherente con la etiqueta de 3 meses
               con la que se entrenó y se juzga; da una serie mensual SIN solapamiento (t-stats normales).
Factores: no hay factores Fama-French oficiales en el disco (sólo Portfolios_Formed_on_ME/VAR); se arman dentro del universo,
long-short por quintiles ponderados por valor, con los mismos retornos de 1 mes. Son aproximaciones, no los de Ken French."""
import os, json, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
OUT = 'C:/ie-cache/explica'; Z = np.load(f'{OUT}/panel.npz', allow_pickle=True); COLS = [str(c) for c in Z['cols']]
df = pd.DataFrame({'m': Z['m'], 'id': Z['id'], 'tk': Z['tk'], 'W': Z['W'], 'w5': Z['w5'], 'ws': Z['ws'], 'r1': Z['r1'], 'cap': np.exp(Z['lcap'])})
X = pd.DataFrame(Z['x'], columns=COLS)
LIMPIO = os.environ.get('LIMPIO', ''); SUF = f'_{LIMPIO}' if LIMPIO else ''
if LIMPIO:   # universo sin las empresas sospechosas (explica_limpio.py); se renormalizan SPY y carteras (= softmax sobre las que quedan)
    k = np.load(f'{OUT}/limpio_{LIMPIO}.npy'); df = df[k].reset_index(drop=True); X = X[k].reset_index(drop=True)
    for c_ in ('W', 'w5', 'ws'): df[c_] = df[c_] / df.groupby('m')[c_].transform('sum')
    print(f'*** UNIVERSO LIMPIO ({LIMPIO}): quedan {k.mean():.1%} de las filas ***')
MESES = np.array(sorted(df.m.unique()))
df['ws'] = df.ws.fillna(df.W); df['w5'] = df.w5.fillna(df.W)   # antes de 2017 (2014) no hay cartera: SPY
rB = df.assign(c=df.W * df.r1).groupby('m').c.sum()

# tasa libre de riesgo: letra a 3 meses (H.15), promedio del mes en que se cobra el retorno (t+2: precio medio de t+1 a t+2)
h = pd.read_csv('E:/FABRI INFLUENCIA/inteligencia-economica/datos/fred/h15.csv', skiprows=5, na_values=['ND', 'NC'])
h['f'] = pd.to_datetime(h.iloc[:, 0]); h = h.set_index('f').iloc[:, 1:].astype(float); t3 = h['RIFLGFCM03_N.B'].groupby([h.index.year, h.index.month]).mean()
rf = pd.Series({q: t3.get(((q + 2) // 12, (q + 2) % 12 + 1), np.nan) / 1200 for q in MESES}).ffill().bfill()

# ---------------- carteras ----------------
G = {q: g.set_index('id') for q, g in df.groupby('m')}
def serie(col, tramos):
    filas = []; prev = None
    for k, q in enumerate(MESES):
        cur = G[q]; ws = [G[MESES[k - j]][col] for j in range(tramos) if k - j >= 0 and MESES[k - j] == q - j]
        C = pd.concat(ws, axis=1).fillna(0).mean(axis=1) if len(ws) == tramos else cur[col]
        r = cur.r1.reindex(C.index).fillna(rB[q])           # acción que salió del universo: retorno del SPY (activo 0)
        a = C.subtract(cur.W, fill_value=0); act = (a * r.reindex(a.index).fillna(rB[q])).sum()
        rot = .5 * C.subtract(prev, fill_value=0).abs().sum() if prev is not None else 0.; prev = C
        filas.append((q, act, rot, act - .004 * rot, .5 * a.abs().sum(), a))
    S = pd.DataFrame([f[:5] for f in filas], columns=['m', 'bruto', 'rot', 'neto', 'activo']).set_index('m'); S.attrs['a'] = {f[0]: f[5] for f in filas}; return S
SER = {'elegida_escalonada': serie('ws', 3), 'elegida_mensual': serie('ws', 1), 'l5_escalonada': serie('w5', 3), 'l5_mensual': serie('w5', 1)}

# ---------------- factores ----------------
def car(nom):
    sg = [(-1, c[1:]) if c[0] == '-' else (1, c) for c in nom]
    v = np.nanmean(np.stack([(X[c].values if s > 0 else 1 - X[c].values) for s, c in sg], 1), 1); return v
DEF = {'SMB tamaño (chicas−grandes)': None, 'HML valor (libro/precio)': ['v_pat'], 'UMD impulso (2-12 m)': ['r2_6', 'r7_12'], 'STR reversión 1 m': ['-r1'],
       'RMW rentabilidad (ROE)': ['b_roe'], 'CMA inversión (crec. ventas bajo)': ['-b_crec_ventas_1'],
       'QMJ calidad': ['b_roa', 'b_margen_bruto', 'b_fco_activos', 'b_piotroski_f', '-b_devengos', '-b_deuda_activos', 'b_estab_margen'],
       'BAB baja volatilidad': ['-vol']}
import warnings; warnings.filterwarnings('ignore')
FAC = pd.DataFrame(index=MESES)
for k, cs in DEF.items():
    v = -np.log(df.cap.values) if cs is None else car(cs); d = df.assign(v=v).dropna(subset=['v'])
    d['q'] = d.groupby('m').v.rank(pct=True)
    hi = d[d.q > .8].assign(c=lambda e: e.W * e.r1).groupby('m'); lo = d[d.q <= .2].assign(c=lambda e: e.W * e.r1).groupby('m')
    FAC[k] = hi.c.sum() / hi.W.sum() - lo.c.sum() / lo.W.sum()
FAC.insert(0, 'MKT (SPY − letra)', rB - rf)

def nw(y, Xm, L=3):
    Xm = np.column_stack([np.ones(len(y)), Xm]); b = np.linalg.lstsq(Xm, y, rcond=None)[0]; e = y - Xm @ b; n = len(y)
    Q = np.linalg.inv(Xm.T @ Xm); S = (Xm * e[:, None]).T @ (Xm * e[:, None])
    for l in range(1, L + 1):
        G_ = (Xm[l:] * e[l:, None]).T @ (Xm[:-l] * e[:-l, None]); S += (1 - l / (L + 1)) * (G_ + G_.T)
    V = Q @ S @ Q; r2 = 1 - e.var() / y.var(); return b, b / np.sqrt(np.diag(V)), r2, e

def ddrel(a, b):  # peor caída de la cartera relativa al SPY (riqueza relativa)
    rel = np.cumprod(1 + a + b) / np.cumprod(1 + b); return (rel / np.maximum.accumulate(rel) - 1).min()

print('=== Control: cifra del registro (+6,23, 3 meses medidos cada mes) vs. serie mensual ===')
F286 = pd.read_pickle(f'{OUT}/F286.pkl'); print(f'registro 2017-2026: {F286.mean() * 400:+.2f} pts/año (n={len(F286)})')
for k, S in SER.items():
    s = S[S.index // 12 >= 2017]; print(f'{k:22s} 2017-2026: bruto {s.bruto.mean() * 1200:+.2f}  neto {s.neto.mean() * 1200:+.2f} pts/año | rotación {s.rot.mean():.1%}/mes | se aparta {s.activo.mean():.1%}')

print('\n=== Métricas de gestor (neto de costos) ===')
filas = []
for k in ('elegida_escalonada', 'elegida_mensual', 'l5_escalonada'):
    for per, a0, a1 in (('2017-2026', 2017, 2026), ('2017-2020', 2017, 2020), ('2021-2026', 2021, 2026), ('2014-2026', 2014, 2026)):
        if k.startswith('elegida') and a0 < 2017: continue
        S = SER[k]; s = S[(S.index // 12 >= a0) & (S.index // 12 <= a1)]; q = s.index; a = s.neto.values; b = rB[q].values; r_ = rf[q].values
        bC, tC, r2C, _ = nw(a, (b - r_)[:, None]); bp, _, _, _ = nw(a + b - r_, (b - r_)[:, None])
        tm = a.mean() / (a.std(ddof=1) / np.sqrt(len(a))); _, tnw, _, _ = nw(a, np.zeros((len(a), 0)))
        filas.append({'serie': k, 'período': per, 'meses': len(a), 'activo pts/año': a.mean() * 1200, 't (NW3)': tnw[0], 't simple': tm,
                      'alfa CAPM pts/año': bC[0] * 1200, 't alfa': tC[0], 'beta vs SPY': bp[1], 'TE %/año': a.std(ddof=1) * np.sqrt(12) * 100,
                      'IR': a.mean() / a.std(ddof=1) * np.sqrt(12), 'meses ganados': (a > 0).mean(), 'peor caída rel.': ddrel(a, b),
                      'rotación/mes': s.rot.mean(), 'costo pts/año': .004 * s.rot.mean() * 1200, 'se aparta': s.activo.mean(),
                      'SPY %/año': ((np.prod(1 + b)) ** (12 / len(b)) - 1) * 100, 'cartera %/año': ((np.prod(1 + a + b)) ** (12 / len(b)) - 1) * 100})
M = pd.DataFrame(filas); pd.set_option('display.width', 250); print(M.round(3).to_string(index=False))
M.to_csv(f'{OUT}/metricas{SUF}.csv', index=False)

print('\n=== Por año (elegida escalonada, neto; año en que se arma la cartera) ===')
S = SER['elegida_escalonada']; s = S[S.index // 12 >= 2017].copy(); s['spy'] = rB[s.index]
Y = s.groupby(s.index // 12).agg(activo=('neto', lambda v: v.sum() * 100), meses=('neto', 'size'), spy=('spy', lambda v: (np.prod(1 + v) - 1) * 100), rot=('rot', 'mean'), aparta=('activo', 'mean'))
print(Y.round(2).to_string())
S5 = SER['l5_escalonada']; print('λ5 fija escalonada por año (activo neto, puntos):', (S5.groupby(S5.index // 12).neto.sum() * 100).round(2).to_dict())

print('\n=== Correlación entre factores (2017-2026) y medias ===')
FF = FAC[(FAC.index // 12 >= 2017)].dropna(); print((FF.mean() * 1200).round(2).to_string()); print(FF.corr().round(2).to_string())

print('\n=== Regresión del rendimiento activo mensual contra factores (Newey-West 3 rezagos) ===')
ESP = {'CAPM': ['MKT (SPY − letra)'], 'FF3+impulso': ['MKT (SPY − letra)', 'SMB tamaño (chicas−grandes)', 'HML valor (libro/precio)', 'UMD impulso (2-12 m)'],
       'FF5+impulso': ['MKT (SPY − letra)', 'SMB tamaño (chicas−grandes)', 'HML valor (libro/precio)', 'UMD impulso (2-12 m)', 'RMW rentabilidad (ROE)', 'CMA inversión (crec. ventas bajo)'],
       'todos (9)': list(FAC.columns)}
REG = []
for k in ('elegida_escalonada', 'elegida_mensual', 'l5_escalonada'):
    for per, a0, a1 in (('2017-2026', 2017, 2026), ('2021-2026', 2021, 2026), ('2014-2026', 2014, 2026)):
        if k.startswith('elegida') and a0 < 2017: continue
        S = SER[k]; q = [m for m in S.index if a0 <= m // 12 <= a1 and m in FAC.dropna().index]; y = S.neto[q].values
        for e, cs in ESP.items():
            b, t, r2, _ = nw(y, FAC.loc[q, cs].values)
            d = {'serie': k, 'período': per, 'modelo': e, 'alfa pts/año': b[0] * 1200, 't alfa': t[0], 'R2': r2}
            d.update({c.split(' ')[0]: f'{b[i + 1]:+.3f} ({t[i + 1]:+.1f})' for i, c in enumerate(cs)}); REG.append(d)
REG = pd.DataFrame(REG); print(REG.fillna('').to_string(index=False)); REG.to_csv(f'{OUT}/regresiones{SUF}.csv', index=False)

# sin los años de mayor aporte, para ver dependencia
S = SER['elegida_escalonada']
for nom, fuera in (('sin 2019-2020', (2019, 2020)), ('sin 2019, 2020, 2026', (2019, 2020, 2026))):
    q = [m for m in S.index if m // 12 >= 2017 and m // 12 not in fuera and m in FAC.dropna().index]; y = S.neto[q].values
    b, t, r2, _ = nw(y, FAC.loc[q, ESP['todos (9)']].values); _, t0, _, _ = nw(y, np.zeros((len(y), 0)))
    print(f'{nom}: activo {y.mean() * 1200:+.2f} pts/año t {t0[0]:+.2f} | alfa 9 factores {b[0] * 1200:+.2f} t {t[0]:+.2f} R2 {r2:.2f} | IR {y.mean() / y.std() * np.sqrt(12):.2f}')

print('\n=== Concentración (elegida escalonada, 2017-2026) ===')
A = S.attrs['a']; n50 = []; top10 = []; maxa = []
for q in S.index:
    if q // 12 < 2017: continue
    a = A[q].abs().sort_values(ascending=False); c = a.cumsum() / a.sum(); n50.append(int((c < .5).sum() + 1)); maxa.append(A[q].max())
print(f'acciones que suman la mitad del peso activo: mediana {np.median(n50):.0f} (rango {min(n50)}-{max(n50)}) | mayor sobrepeso en una acción: mediana {np.median(maxa):.1%}, máx {max(maxa):.1%}')
# aporte por acción (activo × retorno contra el SPY), todo 2017-2026
con = {}
for q in S.index:
    if q // 12 < 2017: continue
    r = G[q].r1.reindex(A[q].index).fillna(rB[q]) - rB[q]; v = A[q] * r
    for k_, x_ in v.items(): con[(q // 12, k_)] = con.get((q // 12, k_), 0) + x_
CO = pd.Series(con); TK = df.drop_duplicates('id').set_index('id').tk
tot = CO.groupby(level=1).sum().sort_values(ascending=False); print(f'aporte total 2017-2026 (suma de meses, pts): {tot.sum() * 100:+.1f}; de las 10 que más aportan {tot.head(10).sum() * 100:+.1f}; de las 10 que más restan {tot.tail(10).sum() * 100:+.1f}')
print('las 10 que más aportan (pts):', {TK[k]: round(v * 100, 1) for k, v in tot.head(10).items()})
print('las 10 que más restan (pts):', {TK[k]: round(v * 100, 1) for k, v in tot.tail(10).items()})
pos = tot[tot > 0]; print(f'cuántas acciones explican la mitad de los aportes positivos: {int((pos.cumsum() / pos.sum() < .5).sum() + 1)} de {len(pos)} con aporte positivo')
for a_ in range(2017, 2027):
    t_ = CO[a_].sort_values(ascending=False); print(f'  {a_}: total {t_.sum() * 100:+.1f} | top 3 {[(TK[k], round(v * 100, 1)) for k, v in t_.head(3).items()]} | sin las 5 mejores {t_.iloc[5:].sum() * 100:+.1f}')
top5 = tot.head(5).index; sin = sum(CO.xs(k, level=1).sum() for k in top5)
nm = sum(1 for q in S.index if q // 12 >= 2017)
print(f'sin las 5 acciones que más aportan (en todo el período): activo bruto {(tot.sum() - sin) * 100 / nm * 12:+.2f} pts/año (con: {tot.sum() * 100 / nm * 12:+.2f})')

print('\n=== Exposición media del peso activo a cada rasgo (percentil centrado, ponderado por peso activo; 2017-2026) ===')
EXPO = {}
for q in S.index:
    if q // 12 < 2017: continue
    g = G[q]; a = A[q].reindex(g.index).fillna(0); xx = X.loc[(df.m == q).values].set_index(g.index)
    EXPO[q] = (xx.sub(.5).mul(a, axis=0)).sum() / a.abs().sum() * 2   # +1 = todo el sobrepeso en el percentil 100
E = pd.DataFrame(EXPO).T; e = E.groupby(E.index // 12).mean()
cl = ['lv', 'v_pat', 'v_gan', 'r1', 'r2_6', 'r7_12', 'vol', 'b_roa', 'b_margen_bruto', 'b_diferido_ventas', 'b_id_ventas', 'b_cobertura_int', 'b_altman_z2', 'b_deuda_activos', 'b_crec_ventas_1']
print(e[cl].round(2).to_string())

print('\n=== Capacidad: qué parte de cada empresa habría que tener (elegida, jun-2026 y promedio) ===')
for aum in (1e9, 1e10, 1e11):
    sh = []
    for q in S.index:
        if q // 12 < 2017: continue
        g = G[q]; w = g.ws; sh.append((w * aum / g.cap).max())
    print(f'cartera de US$ {aum / 1e9:.0f} mil millones: la mayor tenencia como % del valor de la empresa: mediana {np.median(sh):.3%}, peor mes {max(sh):.3%}')
print('valor de mercado típico (control de unidades): mediana', f'{df.cap.median():,.0f}', 'máx', f'{df.cap.max():,.0f}')
pd.to_pickle({'SER': {k: v.drop(columns=[]) for k, v in SER.items()}, 'FAC': FAC, 'rB': rB, 'rf': rf}, f'{OUT}/series{SUF}.pkl')
