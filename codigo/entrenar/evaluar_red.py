"""Evalúa una red entrenada con nn293.py contra el SPY reconstruido, sólo con datos295.npz (o datos297.npz).
python evaluar_red.py DATOS.npz "CARPETA(S)_CON_f293 (acepta comodines)" [real|ensayo1] [lam]
Cuenta (igual que el registro): cada mes, pesos = softmax(base + g); ganancia del mes = Σ(peso − peso SPY)·retorno a 3 meses contra el SPY − 0,004·rotación.
Cifra = promedio mensual × 400 (puntos por año), 2017-2026; intervalo y p por bootstrap de bloques de 6 meses."""
import sys, os, glob, numpy as np, pandas as pd
D = np.load(sys.argv[1]); CARP = sys.argv[2]; MODO = sys.argv[3] if len(sys.argv) > 3 else 'real'; LAM = sys.argv[4] if len(sys.argv) > 4 else '5.0'
W = D['w'].astype(float); EX = D['ex_' + MODO].astype(float); ii = D['ii']; meses, ini, fin = D['meses'], D['ini'], D['fin']
f = np.full(len(W), np.nan); n = 0
for p in [p for c in glob.glob(CARP) for p in glob.glob(f'{c}/f293{os.environ.get("SINP", "")}_{MODO}_mult_{LAM}_*.npz')]: z = np.load(p); f[z['filas']] = z['base'] + z['g']; n += 1
print('años encontrados', n)
import os, base64
SECV = np.frombuffer(base64.b64decode(open(os.environ['SECT']).read()), np.uint8)[:len(W)] if os.environ.get('SECT') else None   # #299: neutral por sector
filas = []; prev = None
for j, q in enumerate(meses):
    r = np.arange(ini[j], fin[j])
    if q // 12 < 2014 or not np.isfinite(f[r]).all(): continue
    w = W[r] / W[r].sum(); e = np.exp(f[r] - f[r].max()); wn = e / e.sum()
    if SECV is not None: sr = SECV[r]; wn = wn * (np.bincount(sr, w, 12) / np.maximum(np.bincount(sr, wn, 12), 1e-300))[sr]
    cur = pd.Series(wn, index=ii[r])
    rot = 0 if prev is None else np.abs(cur.subtract(prev, fill_value=0)).sum() / 2; prev = cur
    filas.append((q, ((wn - w) * EX[r]).sum() - .004 * rot))
d = pd.DataFrame(filas, columns=['m', 'd']); d = d[d.m // 12 >= 2017]; v = d.d.values
g = np.random.default_rng(1); b = 6; nn_ = len(v); qs = np.array([v[((g.integers(0, nn_, nn_ // b + 1)[:, None] + np.arange(b)) % nn_).ravel()[:nn_]].mean() for _ in range(5000)])
print(f'{MODO}: 2017-2026 {v.mean()*400:+.2f} pts/año [{np.percentile(qs,2.5)*400:+.2f} {np.percentile(qs,97.5)*400:+.2f}] p {np.mean(qs<=0):.4f} | 2021-2026 {d[d.m//12>=2021].d.mean()*400:+.2f}')
print('por año', (d.groupby(d.m // 12).d.mean() * 400).round(1).to_dict())
