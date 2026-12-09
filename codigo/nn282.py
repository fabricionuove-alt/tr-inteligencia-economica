"""#282 ETAPA 1: una red que APRENDE a ser el SPY. No recibe los pesos del SPY: ve los 58 rasgos de cada acción + el tamaño (log de su valor de mercado, centrado en el mes)
y tiene que devolver los pesos. Pérdida: KL(SPY || red). Se entrena con meses hasta a·12−1 y se mide en el año a, que no vio. python nn282.py AÑO,AÑO,..."""
import sys, os, time, json, numpy as np, torch, torch.nn as nn
torch.set_num_threads(int(os.environ.get('HILOS', '4'))); SAL = os.environ.get('SAL', 'C:/ie-cache/nn')
Dd = np.load(os.environ.get('DATOS', 'C:/ie-cache/kaggle282/datos/datos282.npz'))
x, W, meses, ini, fin, lc = Dd['x'], Dd['w'], Dd['meses'], Dd['ini'], Dd['fin'], Dd['lcap'].astype(np.float64)
Xin = np.concatenate([np.nan_to_num(x, nan=.5), np.isnan(x)], 1).astype(np.float32)
MES = []
for j in range(len(meses)):
    r = np.arange(ini[j], fin[j]); w = W[r].astype(np.float64); w /= w.sum(); l = lc[r] - lc[r].mean()
    MES.append((torch.from_numpy(np.concatenate([Xin[r], l[:, None].astype(np.float32)], 1)), torch.from_numpy(w)))
class Red(nn.Module):
    def __init__(s):
        super().__init__(); s.f = nn.Sequential(nn.Linear(Xin.shape[1] + 1, 32), nn.LeakyReLU(), nn.Linear(32, 16), nn.LeakyReLU(), nn.Linear(16, 1))
    def forward(s, x): return torch.log_softmax(s.f(x).squeeze(1).double(), 0)
def kl(red, js): return sum((MES[j][1] * (torch.log(MES[j][1]) - red(MES[j][0]))).sum() for j in js) / len(js)
for a in [int(v) for v in sys.argv[1].split(',')]:
    t0 = time.time(); torch.manual_seed(28200); g = np.random.default_rng(28200)
    trm = np.where(meses <= a * 12 - 1)[0]; tem = np.where(meses // 12 == a)[0]; red = Red(); op = torch.optim.Adam(red.parameters(), 3e-3)
    for v in range(400):
        p = g.permutation(trm)
        for k in range(0, len(p), 12): op.zero_grad(); kl(red, p[k:k + 12]).backward(); op.step()
    with torch.no_grad(): lw = np.concatenate([red(MES[j][0]).numpy() for j in tem]); e = float(kl(red, tem)); et = float(kl(red, trm))
    np.savez(f'{SAL}/f282_{a}.npz', filas=np.concatenate([np.arange(ini[j], fin[j]) for j in tem]), logw=lw)
    print(f'año {a}: KL entrenado {et:.2e} | KL año nuevo {e:.2e} | {time.time() - t0:.0f} s', flush=True)
