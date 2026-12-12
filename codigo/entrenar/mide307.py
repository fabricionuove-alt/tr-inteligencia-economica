import sys, numpy as np
exec(open('ia306.py', encoding='utf8').read().split("f = lambda")[0])
f = lambda t: f'{t[0]:+.2f} p {t[1]:.3f}'
def carga2(c, lam, modo):
    B_ = np.full(len(W), np.nan); G_ = np.full(len(W), np.nan)
    for p in glob.glob(f'C:/ie-cache/kaggle287/{c}/f293_{modo}_mult_{lam}_*.npz'): z = np.load(p); B_[z['filas']] = z['base']; G_[z['filas']] = z['g']
    return B_, G_
EXr = EX.copy()
for c, lam in [a.split(':') for a in sys.argv[1:]]:
    EX[:] = D['ex_ensayo1']; Be, Ge = carga2(c, lam, 'ensayo1'); en = ev(Be, Ge) if np.isfinite(Ge).any() else (np.nan, np.nan, 0)
    EX[:] = EXr; Br, Gr = carga2(c, lam, 'real')
    print(f'{c}: ensayo {f(en)} | real 2017-20 {f(ev(Br, Gr, a=2020))} | 2021-26 {f(ev(Br, Gr, de=2021))} | 2017-26 {f(ev(Br, Gr))}', flush=True)
