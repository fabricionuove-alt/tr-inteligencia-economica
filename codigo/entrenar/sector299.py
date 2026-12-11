"""#299: sector Fama-French 12 (por SIC de la SEC) para cada fila de datos297.npz -> sector297.b64 (uint8 por fila, 0 = Other/sin dato)."""
import glob, json, hashlib, base64, numpy as np
R = [(1,[(100,999),(2000,2399),(2700,2749),(2770,2799),(3100,3199),(3940,3989)]),
     (2,[(2500,2519),(2590,2599),(3630,3659),(3710,3711),(3714,3714),(3716,3716),(3750,3751),(3792,3792),(3900,3939),(3990,3999)]),
     (3,[(2520,2589),(2600,2699),(2750,2769),(3000,3099),(3200,3569),(3580,3629),(3700,3709),(3712,3713),(3715,3715),(3717,3749),(3752,3791),(3793,3799),(3830,3839),(3860,3899)]),
     (4,[(1200,1399),(2900,2999)]), (5,[(2800,2829),(2840,2899)]),
     (6,[(3570,3579),(3660,3692),(3694,3699),(3810,3829),(7370,7379)]), (7,[(4800,4899)]), (8,[(4900,4949)]),
     (9,[(5000,5999),(7200,7299),(7600,7699)]), (10,[(2830,2839),(3693,3693),(3840,3859),(8000,8099)]), (11,[(6000,6999)])]
def ff12(s):
    for k, rr in R:
        if any(a <= s <= b for a, b in rr): return k
    return 0
import os
sec = {}
for f in ['C:/ie-cache/id_cik286.json', 'C:/ie-cache/297/id_cik297.json']:
    for k, c in json.load(open(f)).items():
        p = f'C:/ie-cache/subs286/{str(c).zfill(10)}.json'
        if k not in sec and os.path.exists(p):
            s_ = json.load(open(p, encoding='utf8')).get('sic')
            if s_ and str(s_).isdigit(): sec[k] = ff12(int(s_))
import pandas as pd
D = np.load('C:/ie-cache/297/datos/datos297.npz'); R_, _, _ = pd.read_pickle('C:/ie-cache/297/mes297.pkl'); ii = R_.id.iloc[np.load('C:/ie-cache/297/spy297_real.npz')['idx']].values; w = D['w'].astype(float)
v = np.array([sec.get(str(i), 0) for i in ii], np.uint8); con = np.array([str(i) in sec for i in ii])
print('filas', len(ii), '| con SIC', con.mean().round(3), '| peso con SIC', (w * con).sum() / w.sum())
ult = D['meses'] == D['meses'].max(); r = np.arange(D['ini'][-1], D['fin'][-1]); ww = w[r] / w[r].sum()
print('peso SPY por sector, último mes:', {k: round(100 * ww[v[r] == k].sum(), 1) for k in range(12)})
open('C:/ie-cache/297/sector297.b64', 'w').write(base64.b64encode(v.tobytes()).decode())
