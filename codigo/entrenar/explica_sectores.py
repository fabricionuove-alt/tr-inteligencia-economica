"""Documento 16. Paso 5: ¿la red apuesta a sectores? Brinson (asignación entre sectores vs. selección dentro del sector) con el SIC de la ficha SEC,
y qué son los «faltantes» que más aportan en los gradientes integrados (qué empresas NO informan I+D, ingresos diferidos, intereses...).
Cartera: elegida, escalonada a 3 meses (como explica_factores), retornos de 1 mes, sin costos. Universo original y limpio (explica_limpio.py)."""
import json, os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore'); OUT = 'C:/ie-cache/explica'
Z = np.load(f'{OUT}/panel.npz', allow_pickle=True); COLS = [str(c) for c in Z['cols']]
df = pd.DataFrame({'m': Z['m'], 'id': Z['id'], 'tk': Z['tk'], 'W': Z['W'], 'ws': Z['ws'], 'r1': Z['r1']}); df['ws'] = df.ws.fillna(df.W)
cik = json.load(open('C:/ie-cache/id_cik286.json')); sic = {}
for k, v in cik.items():
    p = f'C:/ie-cache/subs286/{v}.json'
    if os.path.exists(p):
        try: sic[k] = int(json.load(open(p, encoding='utf8')).get('sic') or 0)
        except Exception: pass
def sector(s):
    if s == 0: return 'sin dato'
    if 3570 <= s <= 3579 or 3670 <= s <= 3679 or 7370 <= s <= 7379 or s in (3661, 3663, 3669, 3825, 3826): return 'tecnología'
    if 2830 <= s <= 2836 or 3840 <= s <= 3851 or 8000 <= s <= 8099 or s == 5122 or 6324 == s: return 'salud'
    if 6000 <= s <= 6799: return 'financieras e inmobiliarias'
    if 4900 <= s <= 4999: return 'servicios públicos'
    if 1300 <= s <= 1399 or 2900 <= s <= 2999 or s == 4922 or 4610 <= s <= 4619: return 'energía'
    if 4800 <= s <= 4899 or 7810 <= s <= 7841 or 2710 <= s <= 2741: return 'comunicaciones y medios'
    if 5000 <= s <= 5999 or 7000 <= s <= 7099 or 5800 <= s <= 5899: return 'comercio y consumo'
    if 2000 <= s <= 2199: return 'alimentos, bebidas, tabaco'
    if 1000 <= s <= 1499 or 2600 <= s <= 2699 or 2800 <= s <= 2829 or 2840 <= s <= 2899 or 3300 <= s <= 3399: return 'materiales'
    return 'industria y otros'
df['sector'] = [sector(sic.get(k, 0)) for k in df.id]
print('peso del «SPY» por sector (promedio 2017-2026, %):', (df[df.m // 12 >= 2017].groupby(['m', 'sector']).W.sum().groupby('sector').mean() * 100).round(1).sort_values(ascending=False).to_dict())

def brinson(d, desde=2017):
    P = d.pivot_table(index='m', columns='id', values='ws', aggfunc='first'); B = d.pivot_table(index='m', columns='id', values='W', aggfunc='first')
    B = B.div(B.sum(1), axis=0); P = P.div(P.sum(1), axis=0); C = (P.fillna(0) + P.shift(1).fillna(0) + P.shift(2).fillna(0)) / 3
    R = d.pivot_table(index='m', columns='id', values='r1', aggfunc='first'); S = d.drop_duplicates('id').set_index('id').sector
    rB = (B * R).sum(1); R = R.apply(lambda c: c.fillna(rB))
    filas = []; aw = []
    for q in C.index:
        if q // 12 < desde: continue
        c, b, r = C.loc[q], B.loc[q].fillna(0), R.loc[q]; ids = c.index[(c > 0) | (b > 0)]; c, b, r = c[ids], b[ids], r[ids]; s = S.reindex(ids).fillna('sin dato')
        wp = c.groupby(s).sum(); wb = b.groupby(s).sum(); Rp = (c * r).groupby(s).sum() / wp.replace(0, np.nan); Rb = (b * r).groupby(s).sum() / wb.replace(0, np.nan)
        Rb = Rb.fillna(Rp).fillna(0); Rp = Rp.fillna(Rb); RB = (b * r).sum()
        alo = ((wp - wb) * (Rb - RB)).sum(); sel = (wp * (Rp - Rb)).sum(); filas.append((q, alo, sel, (c * r).sum() - RB)); aw.append((wp - wb).rename(q))
    F = pd.DataFrame(filas, columns=['m', 'asignación', 'selección', 'total']).set_index('m'); return F, pd.DataFrame(aw)
for u, k in (('original', np.ones(len(df), bool)), ('limpio', np.load(f'{OUT}/limpio_sp.npy'))):
    d = df[k]; F, AW = brinson(d)
    print(f'\n=== Brinson [{u}] (pts/año, sin costos) ===')
    print('2017-2026:', (F.mean() * 1200).round(2).to_dict(), '| 2021-2026:', (F[F.index // 12 >= 2021].mean() * 1200).round(2).to_dict())
    print((F.groupby(F.index // 12).sum() * 100).round(2).to_string())
    print('sobrepeso/subpeso medio por sector (puntos de peso, 2017-2026):', (AW.mean() * 100).round(1).sort_values().to_dict())
    print('por año, tecnología y financieras:', (AW.groupby(AW.index // 12).mean()[['tecnología', 'financieras e inmobiliarias']] * 100).round(1).to_dict())

print('\n=== ¿Quién tiene «faltante» en los rasgos que más aportan? (% de empresas del sector SIN el dato, 2017-2026) ===')
X = pd.DataFrame(Z['x'], columns=COLS); X['sector'] = df.sector; X = X[df.m.values // 12 >= 2017]
cl = ['b_diferido_ventas', 'b_id_ventas', 'b_cobertura_int', 'b_altman_z2', 'b_margen_bruto', 'b_ohlson_o']
print((X.groupby('sector')[cl].apply(lambda g: g.isna().mean()) * 100).round(0).to_string())
# peso activo de la cartera según tenga o no el dato
A = df.assign(a=df.ws - df.W)[df.m // 12 >= 2017]; xx = pd.DataFrame(Z['x'], columns=COLS)[df.m.values // 12 >= 2017]
print('\npeso activo medio (puntos) en empresas QUE INFORMAN / NO INFORMAN cada dato (cartera del mes, 2017-2026):')
for c in cl: print(f'  {c:20s}: informan {A.a[xx[c].notna().values].groupby(A.m[xx[c].notna().values]).sum().mean() * 100:+.1f} | no informan {A.a[xx[c].isna().values].groupby(A.m[xx[c].isna().values]).sum().mean() * 100:+.1f}')

print('\n=== Control sin red: inclinaciones fijas simples (mismo universo, rearmado mensual, sin costos; activo +22 puntos de peso en el grupo) ===')
S_ = pd.read_pickle(f'{OUT}/series.pkl'); red = S_['SER']['elegida_escalonada'].neto
xx_all = pd.DataFrame(Z['x'], columns=COLS)
for nom, grupo in (('tecnología (SIC)', (df.sector == 'tecnología').values), ('informa I+D', xx_all.b_id_ventas.notna().values),
                   ('informa ingresos diferidos', xx_all.b_diferido_ventas.notna().values), ('no financiera', (df.sector != 'financieras e inmobiliarias').values)):
    d = df.assign(g=grupo); out = {}
    for q, h in d.groupby('m'):
        b = h.W[h.g].sum()
        if b <= 0 or b >= 1: continue
        b2 = min(b + .22, .99); w = np.where(h.g, h.W * b2 / b, h.W * (1 - b2) / (1 - b)); out[q] = ((w - h.W) * h.r1).sum()
    s = pd.Series(out); s = s[s.index // 12 >= 2017]; c = s.corr(red.reindex(s.index)); s2 = s[s.index // 12 >= 2021]
    print(f'  {nom:28s}: 2017-2026 {s.mean() * 1200:+.2f} pts/año t {s.mean() / s.std() * np.sqrt(len(s)):+.2f} IR {s.mean() / s.std() * np.sqrt(12):.2f} | 2021-2026 {s2.mean() * 1200:+.2f} | corr. con la red {c:+.2f}')

print('\n=== Rendimiento activo de la red (elegida escalonada, neto) contra: mercado + inclinación fija a tecnología + 9 factores (Newey-West 3) ===')
def nw(y, Xm, L=3):
    Xm = np.column_stack([np.ones(len(y)), Xm]); b = np.linalg.lstsq(Xm, y, rcond=None)[0]; e = y - Xm @ b; Q = np.linalg.inv(Xm.T @ Xm); S = (Xm * e[:, None]).T @ (Xm * e[:, None])
    for l in range(1, L + 1): G_ = (Xm[l:] * e[l:, None]).T @ (Xm[:-l] * e[:-l, None]); S += (1 - l / (L + 1)) * (G_ + G_.T)
    return b, b / np.sqrt(np.diag(Q @ S @ Q)), 1 - e.var() / y.var()
for u, fpk, k in (('original', 'series.pkl', np.ones(len(df), bool)), ('limpio', 'series_sp.pkl', np.load(f'{OUT}/limpio_sp.npy'))):
    S_ = pd.read_pickle(f'{OUT}/{fpk}'); red = S_['SER']['elegida_escalonada'].neto; FAC = S_['FAC']; d = df[k].copy(); d['W'] = d.W / d.groupby('m').W.transform('sum'); d['g'] = d.sector == 'tecnología'; tt = {}
    for q, h in d.groupby('m'):
        b = h.W[h.g].sum(); b2 = min(b + .22, .99); w = np.where(h.g, h.W * b2 / b, h.W * (1 - b2) / (1 - b)); tt[q] = ((w - h.W) * h.r1).sum()
    tt = pd.Series(tt)
    for per, a0 in (('2017-2026', 2017), ('2021-2026', 2021)):
        q = [m for m in red.index if m // 12 >= a0 and m in FAC.dropna().index]; y = red[q].values
        b, t, r2 = nw(y, np.column_stack([FAC.loc[q].values, tt[q].values]))
        print(f'  [{u}] {per}: alfa {b[0] * 1200:+.2f} pts/año (t {t[0]:+.2f}) | carga a tecnología fija {b[-1]:+.2f} (t {t[-1]:+.1f}) | R² {r2:.2f}')
