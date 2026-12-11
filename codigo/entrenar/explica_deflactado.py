"""Documento 16. Paso 3: ¿sobrevive a la cantidad de pruebas? Sharpe deflactado (Bailey y López de Prado 2014) y
corrección por pruebas múltiples (Harvey, Liu y Zhu 2016). Necesita series.pkl / series_sp.pkl (explica_factores.py).
Dispersión entre pruebas: las 10 variantes de red entrenadas sobre el mismo universo (#286 λ5, λ15, #287 A/B/C, #288 D/E/F, #289 G, #290 Z),
llevadas igual (escalonada a 3 meses, costo 0,4 % × rotación), 2017-2026."""
import os, glob, warnings, numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
warnings.filterwarnings('ignore'); OUT = 'C:/ie-cache/explica'
Z = np.load(f'{OUT}/panel.npz', allow_pickle=True)
df = pd.DataFrame({'m': Z['m'], 'id': Z['id'], 'W': Z['W'], 'r1': Z['r1']}); rows = np.arange(len(df))
LIM = np.load(f'{OUT}/limpio_sp.npy')
def matriz(v, k):   # mes × empresa
    return pd.DataFrame({'m': df.m[k], 'id': df.id[k], 'v': v[k]}).pivot_table(index='m', columns='id', values='v', aggfunc='first')
def escalonada(L, k):
    """L = base+g (log-pesos) por fila; k = máscara de universo. Devuelve activo neto mensual (escalonada a 3 meses)."""
    Lm = matriz(L, k); Wm = matriz(df.W.values, k); Wm = Wm.div(Wm.sum(1), axis=0); R = matriz(df.r1.values, k)
    E = np.exp(Lm.sub(Lm.max(1), axis=0)); Wn = E.div(E.sum(1), axis=0); Wn = Wn.where(Lm.notna().any(axis=1), Wm, axis=0)
    rB = (Wm * R).sum(1); Rf = R.apply(lambda c: c.fillna(rB))
    C = (Wn.fillna(0) + Wn.shift(1).fillna(0) + Wn.shift(2).fillna(0)) / 3
    act = ((C - Wm.fillna(0)) * Rf).sum(1); rot = .5 * C.diff().abs().sum(1)
    return (act - .004 * rot)
def carga(pat):
    L = np.full(len(df), np.nan); n = 0
    for p in glob.glob(pat): z = np.load(p); L[z['filas']] = z['base'] + z['g']; n += 1
    return L, n
VAR = {'#286 λ5': 'C:/ie-cache/kaggle286/sal-r-*/f286_real_mult_5.0_*.npz', '#286 λ15': 'C:/ie-cache/kaggle286/sal-r-*/f286_real_mult_15.0_*.npz',
       '#287 A sin valor': 'C:/ie-cache/kaggle287/sal-*/f287A_real_mult_5.0_*.npz', '#287 B sin crecimiento': 'C:/ie-cache/kaggle287/sal-*/f287B_real_mult_5.0_*.npz',
       '#287 C sin ambas': 'C:/ie-cache/kaggle287/sal-*/f287C_real_mult_5.0_*.npz', '#288 D sin tamaño': 'C:/ie-cache/kaggle287/sal288-*/f287D_real_mult_5.0_*.npz',
       '#288 E sin precios': 'C:/ie-cache/kaggle287/sal288-*/f287E_real_mult_5.0_*.npz', '#288 F sin directivos': 'C:/ie-cache/kaggle287/sal288-*/f287F_real_mult_5.0_*.npz',
       '#289 G sólo precios': 'C:/ie-cache/kaggle287/sal289-*/f287G_real_mult_5.0_*.npz', '#290 Z sin datos de empresa': 'C:/ie-cache/kaggle287/sal290-*/f287Z_real_mult_5.0_*.npz'}
SR = {}
for nom, pat in VAR.items():
    L, n = carga(pat); out = {}
    for u, k in (('original', np.ones(len(df), bool)), ('limpio', LIM)):
        s = escalonada(L, k); s = s[(s.index // 12 >= 2017)]; out[u] = (s.mean() / s.std(ddof=1), s.mean() * 1200)
    SR[nom] = out; print(f'{nom:28s} ({n} años): original IR mensual {out["original"][0]:+.3f} (anual {out["original"][0] * np.sqrt(12):+.2f}, {out["original"][1]:+.2f} pts/año) | limpio {out["limpio"][0]:+.3f} ({out["limpio"][0] * np.sqrt(12):+.2f}, {out["limpio"][1]:+.2f})')

def dsr(sr, T, g3, g4, N, V):
    """Bailey y López de Prado (2014), ec. 9-10. sr, V por período (mensual); g4 = curtosis (no exceso)."""
    e = .5772156649; sr0 = np.sqrt(V) * ((1 - e) * norm.ppf(1 - 1 / N) + e * norm.ppf(1 - 1 / (N * np.e)))
    return norm.cdf((sr - sr0) * np.sqrt(T - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)), sr0

print('\n=== Sharpe deflactado del rendimiento activo (elegida escalonada, neto, 2017-2026) ===')
for u, f in (('original', 'series.pkl'), ('limpio', 'series_sp.pkl')):
    S = pd.read_pickle(f'{OUT}/{f}')['SER']['elegida_escalonada']; a = S.neto[S.index // 12 >= 2017].values; T = len(a)
    sr = a.mean() / a.std(ddof=1); g3 = skew(a); g4 = kurtosis(a, fisher=False)
    psr = norm.cdf(sr * np.sqrt(T - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
    v_var = np.var([SR[k][u][0] for k in SR], ddof=1)
    print(f'[{u}] T={T} meses | IR mensual {sr:.3f} (anual {sr * np.sqrt(12):.2f}) | asimetría {g3:+.2f} | curtosis {g4:.1f} | PSR (contra 0, sin pruebas múltiples) {psr:.3f}')
    print(f'   dispersión del IR entre las 10 variantes: desvío mensual {np.sqrt(v_var):.3f} (anual {np.sqrt(v_var * 12):.2f})')
    for N in (10, 50, 100, 291):
        for nomv, V in (('V de las 10 variantes', v_var), ('V = (0,5 anual)²', (.5 / np.sqrt(12)) ** 2)):
            d, sr0 = dsr(sr, T, g3, g4, N, V); print(f'   N={N:3d} {nomv:22s}: IR que da el azar al elegir el mejor (anual) {sr0 * np.sqrt(12):.2f} → DSR {d:.3f}')
    # Harvey-Liu-Zhu: Bonferroni / Holm (para la mejor) y umbral t > 3
    _, t_ = None, a.mean() / (a.std(ddof=1) / np.sqrt(T)); p = 2 * (1 - norm.cdf(abs(t_)))
    for N in (10, 50, 100, 291):
        pa = min(1, p * N); ta = norm.ppf(1 - pa / 2) if pa < 1 else 0.
        print(f'   HLZ Bonferroni N={N:3d}: t {t_:.2f} p {p:.4f} → p ajustado {pa:.3f}; t mínimo exigido {norm.ppf(1 - .025 / N):.2f}; Sharpe recortado (anual) {ta / np.sqrt(T) * np.sqrt(12):.2f} (de {sr * np.sqrt(12):.2f})')
