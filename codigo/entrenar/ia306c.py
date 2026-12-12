import numpy as np
exec(open('ia306.py', encoding='utf8').read().split("print('base")[0])
import glob
Bs, Gs = carga('sal305s', '5.0')
print('archivos 305s ok', np.isfinite(Gs).sum(), np.isfinite(G).sum())
R = {}
for a in [0, .25, .5, .75]:
    L = (1 - a) * (B + G) + a * (Bs + Gs); R[a] = ev(B, L - B, a=2020); print(f'α {a}: 2017-20 {f(R[a])}')
ba = max(R, key=lambda t: R[t][0]); L = (1 - ba) * (B + G) + ba * (Bs + Gs)
print(f'ELEGIDA α {ba} | juicio 2021-26: {f(ev(B, L - B, de=2021))} | red sola {f(ev(B, G, de=2021))} | 2017-26 {f(ev(B, L - B))}')
