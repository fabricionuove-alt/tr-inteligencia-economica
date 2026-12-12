import numpy as np
exec(open('mide307.py', encoding='utf8').read().split("EXr = EX.copy()")[0])
R = [('sal305n','2.0'),('sal305c','2.0'),('sal307a','2.0'),('sal307b','1.0'),('sal307c','2.0'),('sal308a','2.0'),('sal308b','2.0'),('sal309a','2.0'),('sal309b','1.0')]
EXr = EX.copy()
for modo in ['ensayo1', 'real']:
    EX[:] = D['ex_' + modo] if modo != 'real' else EXr
    L = []; B0 = None
    for c, lam in R:
        b_, g_ = carga2(c, lam, modo)
        if np.isfinite(g_).any(): L.append(b_ + g_); B0 = b_ if B0 is None else B0
    Lm = np.mean(L, 0); print(modo, len(L), 'redes')
    if modo == 'ensayo1': print('  ensayo 2017-26', f(ev(B0, Lm - B0)))
    else: print('  real 2017-20', f(ev(B0, Lm - B0, a=2020)), '| 2021-26', f(ev(B0, Lm - B0, de=2021)), '| 2017-26', f(ev(B0, Lm - B0)))
