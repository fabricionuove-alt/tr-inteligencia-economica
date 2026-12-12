"""#284 = etapa 1 (#282) congelada como base + parte de #279 que aprende la mejora.
#279 = #278 con 8 estilos × 2 datos de estado (16 combinaciones) y perilla aparte para las 10 gigantes.
#278 = #277 con interacción explícita rasgo×estado (Gu-Kelly-Xiu), validación intercalada con purga, meses de tasa subiendo/bajando con igual peso, paciencia 50.
#277 = #274 + la red ve el estado del mercado (peso de las 10 gigantes, tasa a 10 años y sus cambios a 12 meses) y, con MEDIA>0, pesa más los meses recientes (vida media en meses).
#274 la red ES la cartera (receta DPPP, Simon-Weibels-Zimmermann): pesos = SPY + g(x)/N (suma) o SPY×exp(g) (mult); g arranca en 0 = SPY exacto.
Pérdida por mes: −(Σ(peso−SPY)·ret contra SPY − 0,004·rotación) + λ·(ganancia)². Red 32-16-8 leaky ReLU, lotes de 12 meses, Adam 1e-3, paciencia 20, 5 semillas. CPU.
python nn274.py real|ensayo1|prueba forma [lam...]"""
import sys, time, json, numpy as np, torch, torch.nn as nn
import os
MODO = sys.argv[1]; FORMA = sys.argv[2]; LAMS = [float(sys.argv[3])] if len(sys.argv) > 3 else [15.]; ANIOS = [int(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else list(range(2014, 2027))
torch.set_num_threads(int(os.environ.get('HILOS', '6'))); ESC = float(os.environ.get('ESC', '3')); SAL = os.environ.get('SAL', 'C:/ie-cache/nn')
Dd = np.load(os.environ.get('DATOS', 'C:/ie-cache/kaggle277/datos/datos277.npz')); MEDIA = float(os.environ.get('MEDIA', '0')); EST = np.clip(Dd['estado'], -3, 3); EST = np.stack([np.where(EST[:, 2] > 0, 1., -1.), EST[:, 0]], 1).astype(np.float32); SUBE = EST[:, 0] > 0
import pandas as _pd; COL = list(_pd.read_pickle(os.environ.get('COLS', 'C:/ie-cache/cols270.pkl'))) if os.path.exists(os.environ.get('COLS', 'C:/ie-cache/cols270.pkl')) else list(Dd['cols'])
ESTILOS = [['v_gan', 'v_pat', 'v_caja'], ['b_roa', 'b_roe', 'b_margen_op', 'b_fco_activos', 'b_piotroski_f'], ['r2_6', 'r7_12'], ['r1'], ['-vol', '-dmax'], ['lv'], ['b_deuda_activos', 'b_pasivo_activos', '-b_altman_z2', 'b_ohlson_o'], ['b_crec_ventas_1', 'b_crec_ventas_3', 'b_id_ventas']]
def estilos(xc): return np.stack([np.mean([(-1 if c[0] == '-' else 1) * xc[:, COL.index(c.lstrip('-'))] for c in grp], 0) for grp in ESTILOS], 1)
x, ii, W, meses, ini, fin = Dd['x'], Dd['ii'], Dd['w'], Dd['meses'], Dd['ini'], Dd['fin']; EX = Dd['ex_real' if MODO == 'prueba' else 'ex_' + MODO]
SIN = os.environ.get('SIN', ''); BORRA = {'A': ['v_gan', 'v_pat', 'v_caja', 'v_rec'], 'B': ['b_crec_ventas_1', 'b_crec_ventas_3', 'b_id_ventas']}
BORRA['C'] = BORRA['A'] + BORRA['B']
BORRA['Z'] = list(COL); BORRA['G'] = [c for c in COL if c not in ('r1', 'r2_6', 'r7_12', 'r13_36', 'vol', 'dmax')]; BORRA['D'] = ['lv', 'lp']; BORRA['E'] = ['r1', 'r2_6', 'r7_12', 'r13_36', 'vol', 'dmax']; BORRA['F'] = ['dir1', 'dir3', 'dir12', 'opo1', 'opo3', 'opo12', 'ncv', 'nvv', 'nov', 'now', 'venop', 'emi']
if SIN: x = x.copy(); x[:, [COL.index(c) for c in BORRA[SIN]]] = np.nan; print('sin', BORRA[SIN], flush=True)
if os.environ.get('RANGO') == '1':   # #309: ranking dentro del índice de cada mes (los datos venían rankeados contra todas las empresas)
    x = x.astype(np.float64).copy()
    for j in range(len(meses)):
        sl = slice(ini[j], fin[j]); v = x[sl]
        for c in range(v.shape[1]):
            ok = np.isfinite(v[:, c]); n = ok.sum()
            if n > 1: v[ok, c] = (np.argsort(np.argsort(v[ok, c])) + .5) / n
        x[sl] = v
    print('RANGO dentro del índice', flush=True)
Xin = np.concatenate([np.nan_to_num(x, nan=.5), np.isnan(x)], 1).astype(np.float32)
MES = []
for j in range(len(meses)):
    r = np.arange(ini[j], fin[j]); w = W[r].astype(np.float64); w = w / w.sum(); n = len(r)
    e = np.stack([np.log(w * n), np.argsort(np.argsort(-w)) / n], 1)
    if SIN == 'D': e = np.zeros_like(e)
    xc = np.nan_to_num(x[r], nan=.5) - .5; MES.append((torch.from_numpy(np.concatenate([Xin[r], e, np.repeat(EST[j:j + 1], n, 0), estilos(xc), (estilos(xc)[:, :, None] * EST[j][None, None, :]).reshape(n, -1), ((np.argsort(np.argsort(-w)) < 10) & (SIN != 'D'))[:, None].astype(np.float32)], 1).astype(np.float32)), torch.from_numpy(w), torch.from_numpy(EX[r].astype(np.float64)), ii[r]))
PREV = [None] * len(meses)
for j in range(1, len(meses)):
    if meses[j] - meses[j - 1] == 1:
        o = np.argsort(MES[j - 1][3]); a_ = MES[j][3]; p = np.searchsorted(MES[j - 1][3][o], a_).clip(0, len(o) - 1); okk = MES[j - 1][3][o][p] == a_
        PREV[j] = (torch.from_numpy(o[p]), torch.from_numpy(okk))
NSEM = int(os.environ.get('NSEM', '5')); NOIG = os.environ.get('NOIG', '') == '1'; GDROP = float(os.environ.get('GDROP', '0')); _V = ['v_gan', 'v_pat', 'v_caja', 'v_rec']; _B = ['b_crec_ventas_1', 'b_crec_ventas_3', 'b_id_ventas']; _T = ['lv', 'lp']; _P = ['r1', 'r2_6', 'r7_12', 'r13_36', 'vol', 'dmax']; _F = ['dir1', 'dir3', 'dir12', 'opo1', 'opo3', 'opo12', 'ncv', 'nvv', 'nov', 'now', 'venop', 'emi']
_U = set(_V + _B + _T + _P + _F); FAM = [[COL.index(c) for c in f if c in COL] for f in (_V, _B, _T, _P, _F, [c for c in COL if c not in _U])]
NX = Xin.shape[1]; D_IN = NX + 2 + EST.shape[1] + 8 + 8 * EST.shape[1]; PW = np.ones(len(meses))

import base64 as _b64
FIJ = np.unpackbits(np.frombuffer(_b64.b64decode(open(os.environ['FIJAS']).read()), np.uint8))[:len(W)].astype(bool) if os.environ.get('FIJAS') else np.zeros(len(W), bool)
LIBRE = [torch.from_numpy((~FIJ[ini[j]:fin[j]]).astype(np.float64)) for j in range(len(meses))]
LC = Dd['lcap'].astype(np.float64); BASE = [None] * len(meses)
X1 = [torch.from_numpy(np.concatenate([Xin[ini[j]:fin[j]], (LC[ini[j]:fin[j]] - LC[ini[j]:fin[j]].mean())[:, None]], 1).astype(np.float32)) for j in range(len(meses))]
class Red1(nn.Module):
    def __init__(s):
        super().__init__(); s.f = nn.Sequential(nn.Linear(Xin.shape[1] + 1, 32), nn.LeakyReLU(), nn.Linear(32, 16), nn.LeakyReLU(), nn.Linear(16, 1))
    def forward(s, x): return torch.log_softmax(s.f(x).squeeze(1).double(), 0)
def etapa1(a):
    torch.manual_seed(28200); g = np.random.default_rng(28200); red = Red1(); op = torch.optim.Adam(red.parameters(), 3e-3); trm = np.where(meses <= a * 12 - 1)[0]
    kl = lambda j: (MES[j][1] * (torch.log(MES[j][1]) - red(X1[j]))).sum()
    for v in range(400):
        p = g.permutation(trm)
        for k in range(0, len(p), 12): op.zero_grad(); (sum(kl(j) for j in p[k:k + 12]) / len(p[k:k + 12])).backward(); op.step()
    with torch.no_grad():
        for j in range(len(meses)): BASE[j] = red(X1[j]).detach()
        return float(sum(kl(j) for j in np.where(meses // 12 == a)[0]))
ANCHO = int(os.environ.get('ANCHO', '1')); RUIDO = float(os.environ.get('RUIDO', '0')); ATT = os.environ.get('ATT') == '1'; CABEZAS = int(os.environ.get('CABEZAS', '2')); CAPAS_ATT = int(os.environ.get('CAPAS_ATT', '1')); CUR_A = 2026; HALF = float(os.environ.get('HALF', '0'))
class Red(nn.Module):
    def __init__(s):
        super().__init__(); s.k = nn.Linear(2, 1); nn.init.zeros_(s.k.weight); nn.init.zeros_(s.k.bias); s.d = nn.Dropout(.1); s.f = nn.Sequential(nn.Linear(D_IN, 32 * ANCHO), nn.LeakyReLU(), nn.Linear(32 * ANCHO, 16 * ANCHO), nn.LeakyReLU(), nn.Linear(16 * ANCHO, 8 * ANCHO), nn.LeakyReLU(), nn.Linear(8 * ANCHO, 1))
        nn.init.zeros_(s.f[-1].weight); nn.init.zeros_(s.f[-1].bias)   # arranca en el SPY exacto
        if ATT:
            s.atts = nn.ModuleList([nn.MultiheadAttention(16 * ANCHO, CABEZAS, batch_first=True) for _ in range(CAPAS_ATT)])   # #317: cabezas y capas
            for m in s.atts: nn.init.zeros_(m.out_proj.weight); nn.init.zeros_(m.out_proj.bias)
            s.att = s.atts[0]   # #311: atención entre las empresas del mes
    def forward(s, x):
        if s.training and RUIDO > 0: x = x.clone(); x[:, :NX] = x[:, :NX] + RUIDO * torch.randn_like(x[:, :NX])   # #308: ruido en las entradas
        if s.training and GDROP > 0:   # dropout por grupos: apaga familias enteras (valor faltante .5 + marca 1)
            x = x.clone(); h = NX // 2
            for f in FAM:
                if torch.rand(()) < GDROP: x[:, f] = .5; x[:, [h + c for c in f]] = 1.
        z = torch.cat([s.d(x[:, :NX]), x[:, NX:-1]], 1)
        if ATT:
            h = s.f[:4](z)
            for m in s.atts: h = h + m(h[None], h[None], h[None], need_weights=False)[0][0]
            fz = s.f[4:](h)
        else: fz = s.f(z)
        return ESC * torch.tanh(fz.squeeze(1) + s.k(x[:, NX + 2:NX + 4]).squeeze(1) * x[:, -1])
def pesos(red, j):
    xx, w, ex, _ = MES[j]; g = red(xx).double() * LIBRE[j]; n = len(w)
    wn = torch.softmax(BASE[j] + g, 0) if FORMA == 'mult' else (lambda v: v / v.sum())(torch.relu(w + g / n))
    return wn, w, ex, g
def mes(red, j, wprev=None):
    wn, w, ex, g = pesos(red, j); gana = ((wn - w) * ex).sum(); rot = torch.zeros((), dtype=torch.float64)
    if wprev is not None and PREV[j] is not None:
        p, okk = PREV[j]; wp = torch.where(okk, wprev[p], torch.zeros_like(wn)); rot = (wn - wp).abs().sum() / 2 - (1 - wp.sum()) / 2
    return gana, rot, g, wn
def obj(red, js, lam):
    tot = 0
    for j in js:
        wp = pesos(red, j - 1)[0].detach() if j > 0 else None
        ga, ro, _, _ = mes(red, j, wp); tot = tot + PW[j] * ((ga - .004 * ro) - lam * ga ** 2)
    return tot / len(js)
if MODO == 'prueba':
    print('KL etapa 1 en 2022:', etapa1(2022)); red = Red(); red.eval(); j = len(meses) - 40
    MES[j] = (MES[j][0], torch.exp(BASE[j]), MES[j][2], MES[j][3])
    with torch.no_grad(): ga, ro, g, wn = mes(red, j, pesos(red, j - 1)[0])
    assert float((wn - MES[j][1]).abs().max()) < 1e-12; print('al arrancar = SPY exacto. ganancia', float(ga), 'rotación extra', float(ro)); sys.exit()
def entrena(trm, vam, lam, semilla, vueltas=300):
    torch.manual_seed(semilla); g = np.random.default_rng(semilla)
    red = Red(); op = torch.optim.Adam(red.parameters(), 1e-3)
    mejor, est, pac, hist = -9e9, None, 0, []
    PW[:] = 1
    sube = SUBE[trm]; PW[trm[sube]] = .5 / max(sube.mean(), 1e-9); PW[trm[~sube]] = .5 / max((~sube).mean(), 1e-9)
    if HALF > 0: PW[trm] *= 0.5 ** ((CUR_A * 12 - meses[trm]) / (12 * HALF))   # #304: lo reciente pesa más (después del equilibrio sube/baja)
    for v in range(vueltas):
        red.train(); p = g.permutation(trm)
        for k in range(0, len(p), 12):
            op.zero_grad(); L1 = sum(q.abs().sum() for n_, q in red.named_parameters() if 'weight' in n_)
            (-obj(red, p[k:k + 12], lam) + 1e-5 * L1).backward(); op.step()
        red.eval(); PW[vam] = 1
        with torch.no_grad(): vv = float(obj(red, vam, lam))
        hist.append(round(vv * 400, 3))
        if vv > mejor + 1e-9: mejor, est, pac = vv, {k: w.clone() for k, w in red.state_dict().items()}, 0
        else:
            pac += 1
            if pac >= 50: break
    red.load_state_dict(est); return red, hist
if __name__ == '__main__':
    reg = {}; T0 = time.time()
    for lam in LAMS:
        for a in ANIOS:
            el = meses <= a * 12 - 6; va = el & ((meses // 6) % 4 == 3); vm = meses[va]; cerca = np.array([np.abs(vm - q).min() <= 3 if len(vm) else False for q in meses]); vam = np.where(va)[0]; trm = np.where(el & ~va & ~cerca)[0]; tem = np.where(meses // 12 == a)[0]
            if not len(tem): continue
            CUR_A = a
            print(f'  etapa 1 año {a}: KL {etapa1(a):.2e}', flush=True); acc = {j: 0 for j in tem}; IG = {}
            for sd in range(1, NSEM + 1):
                t0 = time.time(); red, hist = entrena(trm, vam, lam, int(os.environ.get('SEED0', '28400')) + sd)
                with torch.no_grad():
                    for j in tem: acc[j] = acc[j] + pesos(red, j)[3].numpy() / NSEM
                red.eval()
                for j in ([] if NOIG else tem):   # gradientes integrados de la ganancia del mes (Sundararajan 2017); base = todas las empresas iguales (promedio del mes)
                    xx, w, ex, _ = MES[j]; xb = xx.mean(0, keepdim=True).expand_as(xx); tot = torch.zeros(xx.shape[1], dtype=torch.float64)
                    for t in (np.arange(32) + .5) / 32:
                        xi = (xb + float(t) * (xx - xb)).clone().requires_grad_(True)
                        wn = torch.softmax(BASE[j] + red(xi).double(), 0); gana = ((wn - w) * ex).sum(); gr, = torch.autograd.grad(gana, xi)
                        tot += ((gr * (xx - xb)).double() / 32).sum(0)
                    IG[j] = IG.get(j, 0) + tot.numpy() / 5
                reg[f'{lam}-{a}-{sd}'] = {'meses_aprende': int(len(trm)), 'vueltas': len(hist), 'validacion_pts_anio': hist, 'segundos': round(time.time() - t0)}
                print(f'  {MODO} {FORMA} lam {lam} año {a} semilla {sd}: {len(hist)} vueltas, {time.time() - t0:.0f} s, valid {hist[0]} -> {max(hist)}', flush=True)
            np.savez(f'{SAL}/f293{SIN}_{MODO}_{FORMA}_{lam}_{a}.npz', filas=np.concatenate([np.arange(ini[j], fin[j]) for j in tem]), g=np.concatenate([acc[j] for j in tem]), base=np.concatenate([BASE[j].numpy() for j in tem]))
            json.dump(reg, open(f'{SAL}/reg293{SIN}_{MODO}_{FORMA}_{lam}_{a}.json', 'w'))
    print(f'total {time.time() - T0:.0f} s', flush=True)
