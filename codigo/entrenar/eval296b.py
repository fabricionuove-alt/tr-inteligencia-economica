"""#295: #286 (sus pesos) medida sobre el universo corregido de #295, para comparar con la misma vara."""
import sys, os, glob, numpy as np
S286 = np.load('C:/ie-cache/nn/spy286_real.npz'); malo = np.load('C:/ie-cache/malo295.npy')
keep = ~malo[S286['idx']]; nuevo = np.cumsum(keep) - 1   # fila 286 -> fila 295
exec(open('eval295.py', encoding='utf8').read().split('L = []')[0])
f = np.full(len(idx), np.nan)
for p in glob.glob('C:/ie-cache/kaggle287/sal294-*/f293_real_mult_5.0_*.npz'):
    z = np.load(p); fi = z['filas']; k = keep[fi]; f[nuevo[fi[k]]] = (z['base'] + z['g'])[k]
informa('#294 (20 semillas) medida en el universo corregido', f)
