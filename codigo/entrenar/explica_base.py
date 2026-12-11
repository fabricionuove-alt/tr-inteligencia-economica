"""Documento 16 (por qué funciona, para financistas). Paso 1: arma el panel mensual de #286 real.
- Reproduce la elección anual de eval286 (λ5 / λ15 / quedarse en el SPY) y su cifra +6,23.
- Pesos de cada mes: softmax(base + g) (= SPY × exp(f) normalizado, como eval274 'mult').
- Retorno a 1 mes de cada acción con precios273 (igual que prep280: primer mes de la ventana de 3 meses de la etiqueta).
- Guarda C:/ie-cache/explica/panel.npz. Sólo CPU."""
import os, sys, io, glob, json, contextlib, numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = 'C:/ie-cache/explica'; os.makedirs(OUT, exist_ok=True)

# 1) elección anual: se corre eval286 tal cual y se toman sus elecciones
buf = io.StringIO(); ns = {'__name__': 'eval286', '__file__': os.path.join(AQUI, 'eval286.py')}
sys.argv = ['eval286.py', 'real']
with contextlib.redirect_stdout(buf): exec(open(os.path.join(AQUI, 'eval286.py'), encoding='utf8').read(), ns)
print('\n'.join(l for l in buf.getvalue().splitlines() if 'fija' in l or 'TODO' in l or '2017-2020' in l or 'elecciones' in l))
ELIGE = {}
for a, V, c in ns['hist']: ELIGE[a] = c
print('elección por año:', ELIGE)
F286 = ns['F']   # ganancia de 3 meses medida cada mes (la cifra del registro)

# 2) panel
S = np.load('C:/ie-cache/nn/spy286_real.npz'); idx, mm, W = S['idx'], S['m'], S['w'].astype(float)
D = np.load('C:/ie-cache/kaggle286/datos/datos286.npz'); x, ii, lcap = D['x'], D['ii'], D['lcap'].astype(float)
assert (D['w'].astype(float) == W).all()
Wn = W / pd.Series(W).groupby(mm).transform('sum').values
def pesos(lam):
    L = np.full(len(idx), np.nan)
    for p in glob.glob(f'C:/ie-cache/kaggle286/sal-r-*/f286_real_mult_{lam}_*.npz'): z = np.load(p); L[z['filas']] = z['base'] + z['g']
    e = np.exp(L - pd.Series(L).groupby(mm).transform('max').values); return e / pd.Series(e).groupby(mm).transform('sum').values
w5, w15 = pesos('5.0'), pesos('15.0')
ws = np.full(len(idx), np.nan)
for a, c in ELIGE.items():
    r = mm // 12 == a; ws[r] = {'5.0_0': w5, '15.0_0': w15, 'spy': Wn}[c][r]

# 3) retorno a 1 mes (precios273, igual que prep280)
A = np.load('C:/ie-cache/precios273.npz'); pix = {k: j for j, k in enumerate(A['ids'])}; P = A['p'].astype(float); M0 = int(A['M0'])
R, _, _ = pd.read_pickle('C:/ie-cache/mes270.pkl'); ids = R.id.iloc[idx].values; jj = np.array([pix[k] for k in ids])
Z = np.load('C:/ie-cache/nn/panel270.npz'); muerta = Z['muerta'][idx] == 1; ret3 = Z['ret'][idx]
c = mm - M0 + 1
def rk(k):
    v = c + k < P.shape[1]; o = np.full(len(idx), np.nan); o[v] = P[jj[v], c[v] + k] / P[jj[v], c[v] + k - 1] - 1; return o
r1, r2, r3 = rk(1), rk(2), rk(3)
ok3 = np.isfinite(r1) & np.isfinite(r2) & np.isfinite(r3) & ~muerta
comp = (1 + r1) * (1 + r2) * (1 + r3) - 1
print(f'control de alineación: corr(compuesto de 3 retornos de 1 mes, etiqueta de 3 meses) = {np.corrcoef(comp[ok3], ret3[ok3])[0, 1]:.4f}; diferencia mediana {np.median(np.abs(comp[ok3] - ret3[ok3])):.2e}')
nan1 = np.isnan(r1); r1 = np.where(nan1, np.where(muerta, -.3, 0.), r1)
print(f'retornos a 1 mes faltantes: {nan1.sum()} de {len(r1)} ({nan1.mean():.2%}); muertas -30 %: {(nan1 & muerta).sum()}')

# nombres (fichas SEC)
cik = json.load(open('C:/ie-cache/id_cik286.json')); nom = {}
for k, v in cik.items():
    p = f'C:/ie-cache/subs286/{v}.json'
    if os.path.exists(p):
        try: j = json.load(open(p, encoding='utf8')); nom[k] = (j.get('tickers') or [''])[0] or j.get('name', '')[:20]
        except Exception: pass
tk = np.array([nom.get(k, k[:6]) for k in ids])
print(f'con nombre: {np.mean([k in nom for k in ids]):.1%}')
np.savez_compressed(f'{OUT}/panel.npz', m=mm, ii=ii, id=ids, tk=tk, W=Wn, w5=w5, w15=w15, ws=ws, r1=r1, x=x, cols=D['cols'], lcap=lcap, muerta=muerta, estado=D['estado'], meses=D['meses'])
pd.Series(F286).to_pickle(f'{OUT}/F286.pkl'); json.dump({str(k): v for k, v in ELIGE.items()}, open(f'{OUT}/elige.json', 'w'))
print('guardado', OUT)
