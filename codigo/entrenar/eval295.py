"""#292: promedio de log-pesos (base+g) de #286, A-F (preregistrado). Misma cuenta que eval287."""
import sys, os, glob, numpy as np, pandas as pd
ARG = sys.argv[:]; sys.argv = [sys.argv[0], os.environ.get('MODO', 'real')]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eval274.py'), encoding='utf8').read().split('el = {}')[0].replace('spy274_', 'spy295_').replace('datos286', 'datos295').replace('kaggle286', 'kaggle295'); exec(src)
D2 = np.load('C:/ie-cache/kaggle295/datos/datos295.npz'); EX = D2['ex_' + os.environ.get('MODO', 'real')].astype(float); FO = 'mult'
lw = np.log(W / pd.Series(W).groupby(mm).transform('sum').values)
def carga(pat):
    f = np.full(len(idx), np.nan); n = 0
    for p in glob.glob(pat): z = np.load(p); fi = z['filas']; f[fi] = z['base'] + z['g']; n += 1
    return f, n
PATS = {'#286': 'C:/ie-cache/kaggle286/sal-r-*/f286_real_mult_5.0_*.npz', 'A': 'C:/ie-cache/kaggle287/sal-*/f287A_real_mult_5.0_*.npz', 'B': 'C:/ie-cache/kaggle287/sal-*/f287B_real_mult_5.0_*.npz', 'C': 'C:/ie-cache/kaggle287/sal-*/f287C_real_mult_5.0_*.npz', 'D': 'C:/ie-cache/kaggle287/sal288-*/f287D_real_mult_5.0_*.npz', 'E': 'C:/ie-cache/kaggle287/sal288-*/f287E_real_mult_5.0_*.npz', 'F': 'C:/ie-cache/kaggle287/sal288-*/f287F_real_mult_5.0_*.npz'}
if len(ARG) > 2: PATS = {'#293': ARG[2]}
def informa(nom, f):
    Dd, _, _ = corre(f - lw); Dd = Dd[Dd.m // 12 >= 2017]; r = ci(Dd.d.values)
    print(f'{nom}: 2017-2026 {r[0]*400:+.2f} [{r[1]*400:+.2f} {r[2]*400:+.2f}] p {r[3]:.4f} | 2021-2026 {Dd[Dd.m//12>=2021].d.mean()*400:+.2f} | por año {(Dd.groupby(Dd.m//12).d.mean()*400).round(1).to_dict()}')
L = []
for k, p in PATS.items():
    f, n = carga(p); assert n == 13, (k, n); L.append(f)
    if k == '#286': informa('#286 (control de la cuenta)', f)
if len(L) == 1: informa(list(PATS)[0], L[0])
if len(L) > 1:
    F = np.stack(L); print('filas con todas:', np.isfinite(F).all(0).sum(), 'de', np.isfinite(F).any(0).sum()); informa('#292 promedio de 7 redes', F.mean(0))
