"""#286 evalúa: elección anual con el pasado (regla #276) entre 2 variantes + SPY. python eval277.py real|ensayo2"""
import sys, os, glob, numpy as np, pandas as pd
MODO7 = sys.argv[1]; sys.argv = [sys.argv[0], 'real']
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eval274.py'), encoding='utf8').read().split('el = {}')[0].replace('spy274_', 'spy286_'); exec(src); MODO = MODO7
D2 = np.load('C:/ie-cache/kaggle286/datos/datos286.npz'); EX = D2['ex_' + MODO].astype(float); FO = 'mult'
def carga7(lam, med):
    f = np.full(len(idx), np.nan); n = 0
    for p in glob.glob(f'C:/ie-cache/kaggle286/sal-*/f286_{MODO}_mult_{lam}_*.npz'): z = np.load(p); fi = z['filas']; wq = W[fi] / pd.Series(W).groupby(mm).transform('sum').values[fi]; f[fi] = z['base'] + z['g'] - np.log(wq); n += 1
    print(f'   λ {lam} media {med}: {n} años', flush=True); return f
G = {}
for lam in ('5.0', '15.0'):
    for med in (0,):
        D, _, _ = corre(carga7(lam, med)); G[f'{lam}_{med}'] = D.set_index('m').d
        A = D[D.m // 12 <= 2020].d.mean() * 400; B = D[D.m // 12 >= 2021].d.mean() * 400; print(f'  fija λ{lam} media{med}: 2014-2020 {A:+.2f} | 2021-2026 {B:+.2f}')
G = pd.DataFrame(G).dropna(); G['spy'] = 0.; meses_ = G.index.values
def elige(a, V):
    ok = (meses_ <= a * 12 - 4) & (meses_ > a * 12 - 4 - V); return G[ok].mean().idxmax() if ok.sum() >= 6 else 'spy'
res = {V: pd.Series({q: G.loc[q, elige(q // 12, V)] for q in meses_ if q // 12 >= 2015}) for V in (12, 24, 36)}
fin_ = {}; hist = []
for q in meses_:
    a = q // 12
    if a < 2017: continue
    ok = lambda s: s[(s.index <= a * 12 - 4) & (s.index > a * 12 - 40)].mean()
    V = max((12, 24, 36), key=lambda v: ok(res[v])) if a >= 2018 else 24
    fin_[q] = res[V][q]; hist.append((int(a), V, elige(a, V)))
F = pd.Series(fin_); print('elecciones:', sorted(set(hist)))
A = F[F.index // 12 <= 2020]; B = F[F.index // 12 >= 2021]; r = ci(B.values); vS = vC = 10000.
for q in B.index:
    if q % 3 == 0: vS *= 1 + spy[q]; vC *= 1 + spy[q] + B[q]
print(f'{MODO} 2017-2020: {A.mean() * 400:+.2f} | 2021-2026: {r[0] * 400:+.2f} [{r[1] * 400:+.2f} {r[2] * 400:+.2f}] p {r[3]:.4f} | por año {(B.groupby(B.index // 12).mean() * 400).round(2).to_dict()}')
print(f'   10.000 2021-2026: SPY {vS:,.0f} | red {vC:,.0f}')
r2 = ci(F.values); print(f'2017-2026 TODO FUERA DE MUESTRA ({len(F)} meses): {r2[0] * 400:+.2f} [{r2[1] * 400:+.2f} {r2[2] * 400:+.2f}] p {r2[3]:.4f}')
print('CRITERIO286 (2017-2026)', MODO, bool(r2[0] > 0 and r2[3] < .05), '| 2021-2026 solo:', bool(r[0] > 0 and r[3] < .05))

fb = np.full(len(idx), np.nan)
for p in glob.glob(f'C:/ie-cache/kaggle286/sal-*/f286_{MODO}_mult_5.0_*.npz'):
    z = np.load(p); fi = z['filas']; wq = W[fi] / pd.Series(W).groupby(mm).transform('sum').values[fi]; fb[fi] = z['base'] - np.log(wq)
D, _, _ = corre(fb); print(f'control: etapa 1 sola (debe ser ~0): {D.d.mean() * 400:+.3f} pts/año')
