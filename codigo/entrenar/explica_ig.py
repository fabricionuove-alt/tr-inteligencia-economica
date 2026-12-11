"""Documento 16. Paso 4: gradientes integrados de #291 por columna, en lenguaje de finanzas, y por qué borrar columnas no rompe la red.
Lee C:/ie-cache/kaggle287/sal291-*/ig287_5.0_*.npz (aporte de cada entrada a la ganancia de 3 meses de cada mes, pts/año = ×400).
Redundancia: (1) correlación por rangos entre los rasgos de balance que más aportan; (2) correlación de la inclinación g de #286
con la de cada red a la que se le borró un grupo (#287-#290); (3) cuánto de cada rasgo explican los demás (R² de una regresión lineal)."""
import glob, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
D = np.load('C:/ie-cache/kaggle286/datos/datos286.npz'); C = [str(c) for c in D['cols']]; NC = len(C)
FIN = {'r1': 'retorno del último mes (reversión)', 'r2_6': 'impulso 2-6 meses', 'r7_12': 'impulso 7-12 meses', 'r13_36': 'retorno 13-36 meses (reversión larga)',
       'vol': 'volatilidad', 'dmax': 'distancia al máximo de 12 meses', 'lv': 'tamaño (log valor de mercado)', 'lp': 'log precio',
       'b_diferido_ventas': 'ingresos diferidos / ventas', 'b_id_ventas': 'I+D / ventas', 'b_cobertura_int': 'cobertura de intereses',
       'b_altman_z2': 'Altman Z (riesgo de quiebra, alto = sano)', 'b_margen_bruto': 'margen bruto', 'b_rpo_ventas': 'obligaciones de desempeño pendientes / ventas',
       'b_roa': 'ROA', 'b_roe': 'ROE', 'b_margen_op': 'margen operativo', 'b_fco_activos': 'flujo de caja operativo / activos', 'b_piotroski_f': 'Piotroski F',
       'b_deuda_activos': 'deuda / activos', 'b_caja_activos': 'caja / activos', 'b_devengos': 'devengos (accruals)', 'b_log_activos': 'log activos',
       'v_gan': 'ganancia / precio', 'v_pat': 'libro / precio', 'v_caja': 'flujo de caja / precio', 'v_rec': 'recompras / valor',
       'b_crec_ventas_1': 'crecimiento de ventas 1 año', 'b_crec_ventas_3': 'crecimiento de ventas 3 años', 'b_recompras_fco': 'recompras / FCO',
       'b_dividendos_fco': 'dividendos / FCO', 'b_capex_fco': 'capex / FCO', 'b_estab_margen': 'estabilidad del margen', 'b_ohlson_o': 'Ohlson O (riesgo de quiebra)'}
f = sorted(glob.glob('C:/ie-cache/kaggle287/sal291-*/ig287_5.0_*.npz')); z0 = np.load(f[0]); D_IN = z0['ig'].shape[1]; NE = (D_IN - 2 * NC - 2 - 8 - 1) // 9
EST = ['estilo valor', 'estilo calidad', 'estilo impulso', 'estilo reversión', 'estilo baja vol.', 'estilo tamaño', 'estilo riesgo de balance', 'estilo crecimiento']
lab = C + [c + ' (faltante)' for c in C] + ['peso en el índice (log)', 'puesto en el índice'] + [f'estado {k}' for k in range(NE)] + EST + [f'{EST[k]} × estado' for k in range(8) for _ in range(NE)] + ['marca top-10']
assert len(lab) == D_IN
fil = []
for p in f:
    z = np.load(p)
    for q, v in zip(z['meses'], z['ig']): s = pd.Series(v * 400, index=lab).groupby(level=0).sum(); s['año'] = D['meses'][q] // 12; fil.append(s)
R = pd.DataFrame(fil).fillna(0); A = R.groupby('año').mean()
T = pd.DataFrame({'2014-2016': A.loc[2014:2016].mean(), '2017-2020': A.loc[2017:2020].mean(), '2021-2026': A.loc[2021:].mean(), '2017-2026': A.loc[2017:].mean()})
T['nombre'] = [FIN.get(k, k) for k in T.index]
print(f'total por período (pts/año): {T.drop(columns="nombre").sum().round(2).to_dict()}')
print('\n=== 20 entradas que más aportan 2017-2026 (pts/año de la ganancia de 3 meses) ===')
print(T.sort_values('2017-2026', ascending=False).head(20).round(2).to_string())
print('\n=== 10 que más restan 2017-2026 ==='); print(T.sort_values('2017-2026').head(10).round(2).to_string())
print('\n=== 2021-2026: 12 que más aportan ==='); print(T.sort_values('2021-2026', ascending=False).head(12).round(2).to_string())
srt = T['2017-2026'].sort_values(ascending=False); pos = srt[srt > 0]
print(f'\nentradas con aporte positivo 2017-2026: {len(pos)} de {len(srt)}; cuántas hacen la mitad de lo positivo: {int((pos.cumsum() / pos.sum() < .5).sum() + 1)}; la mayor sola: {pos.iloc[0]:.2f} de {srt.sum():.2f}')

print('\n=== Redundancia 1: correlación por rangos (Spearman, promedio de los meses 2017-2026) entre rasgos de balance que más aportan ===')
x = D['x']; m = D['meses'][np.repeat(np.arange(len(D['meses'])), D['fin'] - D['ini'])]
sel = ['b_diferido_ventas', 'b_id_ventas', 'b_cobertura_int', 'b_altman_z2', 'b_margen_bruto', 'b_roa', 'b_margen_op', 'b_fco_activos', 'b_deuda_activos', 'b_rpo_ventas', 'b_crec_ventas_1', 'v_pat']
X = pd.DataFrame(x[:, [C.index(c) for c in sel]], columns=sel); X['m'] = m; X = X[X.m // 12 >= 2017]
Cm = X.groupby('m').apply(lambda g: g[sel].corr(method='spearman')).groupby(level=1).mean().loc[sel, sel]
print(Cm.round(2).to_string())
print('\n=== Redundancia 2: R² de cada rasgo explicado linealmente por los otros 57 (percentiles, faltante = 0,5; 2017-2026) ===')
xx = np.nan_to_num(x, nan=.5); k = (m // 12 >= 2017); xx = xx[k]; out = {}
for c in sel + ['r1', 'r2_6', 'r7_12', 'vol', 'lv']:
    j = C.index(c); o = np.delete(xx, j, 1); o = np.column_stack([np.ones(len(o)), o]); b = np.linalg.lstsq(o, xx[:, j], rcond=None)[0]; e = xx[:, j] - o @ b; out[c] = 1 - e.var() / xx[:, j].var()
print(pd.Series(out).round(2).to_string())

print('\n=== Redundancia 3: correlación de la inclinación g (por mes, 2017-2026) entre #286 y las redes con columnas borradas ===')
def g_(pat):
    v = np.full(len(x), np.nan)
    for p in glob.glob(pat): z = np.load(p); v[z['filas']] = z['g']
    return v
g0 = g_('C:/ie-cache/kaggle286/sal-r-*/f286_real_mult_5.0_*.npz')
for nom, pat in (('A sin valor', 'sal-*/f287A'), ('B sin crecimiento', 'sal-*/f287B'), ('C sin valor ni crecimiento', 'sal-*/f287C'), ('D sin tamaño/peso', 'sal288-*/f287D'),
                 ('E sin precios pasados', 'sal288-*/f287E'), ('F sin directivos', 'sal288-*/f287F'), ('G sólo precios', 'sal289-*/f287G'), ('Z sin datos de empresa', 'sal290-*/f287Z')):
    g1 = g_(f'C:/ie-cache/kaggle287/{pat}_real_mult_5.0_*.npz'); d = pd.DataFrame({'m': m, 'a': g0, 'b': g1}); d = d[(d.m // 12 >= 2017)].dropna()
    print(f'  {nom:28s}: {d.groupby("m").apply(lambda h: h.a.corr(h.b)).mean():+.2f}')
