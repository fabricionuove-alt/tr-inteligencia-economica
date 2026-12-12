"""#297: rehace la cadena de datos de #295 sumando las empresas sin dei:EntityCommonStockSharesOutstanding (acc297.csv).
Corre cada paso original con las rutas cambiadas a C:/ie-cache/297/ (no toca nada de #295). python cadena297.py [desde_paso]"""
import sys, os, json, hashlib, glob, time, numpy as np, pandas as pd
AQ = os.path.dirname(os.path.abspath(__file__)); os.chdir(AQ); O = os.environ.get('O297', 'C:/ie-cache/305'); os.makedirs(O, exist_ok=True)
DESDE = int(sys.argv[1]) if len(sys.argv) > 1 else 1
def corre(script, reps, argv):
    s = open(script, encoding='utf8').read()
    for a, b in reps: assert a in s, (script, a); s = s.replace(a, b)
    sys.argv = argv; t = time.time()
    try: exec(compile(s, script, 'exec'), {'__name__': '__main__', '__file__': script})
    except SystemExit as e:
        if e.code not in (None, 0): raise
    print(f'== {script} {time.time()-t:.0f}s', flush=True)
PAN = [('C:/ie-cache/nn/panel270.npz', f'{O}/panel297.npz')]; MES = [('C:/ie-cache/mes270.pkl', f'{O}/mes297.pkl')]
SPY = [('C:/ie-cache/nn/spy274_', f'{O}/spy274_')]
if DESDE <= 1:   # base mensual con las acciones de respaldo
    corre('mes270.py', [("S='C:/ie-cache/mes270.pkl'", f"S='{O}/mes297.pkl'"), ('        for k in np.where(abs(l)>np.log(1.8))[0]:\n            a=av[(am>=m[k+1]-9)&(am<m[k+1])];b=av[(am>=m[k+1])&(am<=m[k+1]+9)]\n            if len(a) and len(b):\n                s=np.log(b[0]/a[-1])\n                if s*l[k]<0 and abs(s+l[k])<.25:f[k+1:]*=np.exp(s)\n', '        R_=np.log([2,3,4,5,6,7,8,10,12,15,20,25,30,40,50])   # #305: divisiones redondeadas, ventana corrida, sin acciones y precios de otro papel\n        for k in np.where(abs(l)>np.log(1.8))[0]:\n            mk=m[k+1];a=av[(am>=mk-15)&(am<mk-2)];b=av[(am>=mk)&(am<=mk+9)];a2=av[(am>=mk-9)&(am<mk)]\n            ss=[np.log(b[0]/x[-1]) for x in (a,a2) if len(x) and len(b)]\n            hecho=False\n            for s in ss:\n                q=np.sign(s)*R_[np.argmin(abs(abs(s)-R_))]\n                if s*l[k]<0 and abs(abs(s)-abs(q))<.2 and abs(q+l[k])<np.log(1.8):f[k+1:]*=np.exp(q);hecho=True;break\n            if not hecho and not ss and l[k]<0:\n                d_=abs(-l[k]-R_[1:])\n                if d_.min()<.06:f[k+1:]*=np.exp(R_[1:][np.argmin(d_)])\n        lp=np.log(p*f);dl=np.diff(lp)\n        for k in np.where(dl<-np.log(4))[0]:\n            up=np.where((dl[k+1:k+19]>np.log(4)))[0]\n            if len(up) and abs(dl[k]+dl[k+1+up[0]])<np.log(3):p=p.astype(float).copy();p[k+1:k+2+up[0]]=np.nan\n'), ("glob.glob(D+'/filas-kaggle/*/filas-*-acciones.csv')", f"(glob.glob(D+'/filas-kaggle/*/filas-*-acciones.csv')+['{O}/acc297.csv'])")], ['mes270.py', 'datos'])
if DESDE <= 2: corre('panel270.py', [], ['panel270.py', f'{O}/mes297.pkl', f'{O}/panel297.npz'])
if DESDE <= 3: corre('prep274.py', PAN + SPY, ['prep274.py'])
if DESDE <= 4:   # datos274 (comando del 09-12 08:35)
    Z = np.load(f'{O}/panel297.npz'); R = np.load(f'{O}/spy274_real.npz'); E = np.load(f'{O}/spy274_ensayo1.npz'); idx = R['idx']
    np.savez_compressed(f'{O}/datos274.npz', x=Z['X'][idx].astype(np.float32), ii=Z['i'][idx], w=R['w'], ex_real=R['ex'], ex_ensayo1=E['ex'], meses=R['meses'], ini=R['ini'], fin=R['fin']); print('== datos274')
if DESDE <= 5: corre('prep277.py', PAN + SPY + [('C:/ie-cache/kaggle274/datos/datos274.npz', f'{O}/datos274.npz'), ("C:/ie-cache/kaggle277/datos', exist_ok", f"{O}', exist_ok"), ('C:/ie-cache/kaggle277/datos/datos277.npz', f'{O}/datos277.npz')], ['prep277.py'])
if DESDE <= 6:   # datos279 (09-12 10:10) y datos282 (09-12 11:04)
    _, P, _ = pd.read_pickle(f'{O}/mes297.pkl'); D = dict(np.load(f'{O}/datos277.npz')); D['cols'] = np.array(list(P.columns))
    Z = np.load(f'{O}/panel297.npz'); S = np.load(f'{O}/spy274_real.npz'); D['lcap'] = Z['lv'][S['idx']].astype(np.float32)
    np.savez_compressed(f'{O}/datos282.npz', **D); print('== datos282')
if DESDE <= 7:   # empresas nuevas: CIK, ficha de la SEC (extranjera o no) y ticker
    R, _, _ = pd.read_pickle(f'{O}/mes297.pkl'); inv = json.load(open('C:/ie-cache/id_cik286.json')); falta = set(R.id.unique()) - set(inv)
    print('ids sin CIK', len(falta))
    h = lambda c: hashlib.sha256(('sal-ie-' + str(c).zfill(10)).encode()).hexdigest()[:12]
    for c in range(1, 2200000):
        k = h(c)
        if k in falta: inv[k] = str(c).zfill(10)
    print('sin CIK después de buscar', len(set(R.id.unique()) - set(inv)))
    json.dump(inv, open(f'{O}/id_cik297.json', 'w'))
    import urllib.request
    UA = {'User-Agent': 'inteligencia-economica research contacto@inteligencia-economica.local'}
    for k, c in inv.items():
        p = f'C:/ie-cache/subs286/{c}.json'
        if os.path.exists(p): continue
        try:
            b = urllib.request.urlopen(urllib.request.Request(f'https://data.sec.gov/submissions/CIK{c}.json', headers=UA), timeout=30).read(); open(p, 'wb').write(b)
            d = json.loads(b)
            for e in d['filings'].get('files', []):
                g = f'C:/ie-cache/subs286/{c}-{e["name"]}'
                if not os.path.exists(g): open(g, 'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://data.sec.gov/submissions/{e["name"]}', headers=UA), timeout=30).read())
            time.sleep(.12)
        except Exception as ex: print('ficha', c, ex)
    tk = {}
    for k, c in inv.items():
        p = f'C:/ie-cache/subs286/{c}.json'
        if os.path.exists(p):
            try: j = json.load(open(p, encoding='utf8')); tk[k] = (j.get('tickers') or [''])[0] or j.get('name', '')[:20]
            except Exception: pass
    P0 = np.load('C:/ie-cache/explica/panel.npz', allow_pickle=True); old = dict(zip(P0['id'], P0['tk']))
    for k, v in old.items(): tk.setdefault(k, v)
    ids = np.array(list(tk)); np.savez(f'{O}/tk297.npz', id=ids, tk=np.array([tk[i] for i in ids])); print('== fichas y tickers', len(tk))
IC = [('C:/ie-cache/id_cik286.json', f'{O}/id_cik297.json')]
if DESDE <= 8:   # regla de limpieza de #295 (misma), con tickers de todas las empresas
    corre('prep295.py', MES + PAN + [("C:/ie-cache/explica/panel.npz', allow_pickle=True)", f"{O}/tk297.npz', allow_pickle=True)"), ('C:/ie-cache/nn/spy286_real.npz', f'{O}/spy274_real.npz'),
          ("'C:/ie-cache/malo295.npy'", f"'{O}/malo297.npy'"), ("'C:/ie-cache/cap295.npy'", f"'{O}/cap297.npy'")], ['prep295.py'])
if DESDE <= 9:
    corre('prep295b.py', IC + MES + PAN + SPY + [('C:/ie-cache/kaggle282/datos/datos282.npz', f'{O}/datos282.npz'), ("'C:/ie-cache/malo295.npy'", f"'{O}/malo297.npy'"), ("'C:/ie-cache/cap295.npy'", f"'{O}/cap297.npy'"),
          ("f'C:/ie-cache/nn/spy295_{nom}.npz'", f"f'{O}/spy297_{{nom}}.npz'"), ("os.makedirs('C:/ie-cache/kaggle295/datos', exist_ok=True)", f"os.makedirs('{O}/datos', exist_ok=True)"), ("'C:/ie-cache/kaggle295/datos/datos295.npz'", f"'{O}/datos/datos297.npz'")], ['prep295b.py'])
