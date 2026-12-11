"""Documento 16. Paso 2b: ¿el «SPY» reconstruido trae empresas que no son del S&P 500 con valor de mercado inflado?
Compara el universo de #286 (top 500 por valor, sin extranjeras) con la composición histórica del S&P 500 (datos/sp500/componentes.csv).
Ticker = el actual de la ficha SEC (puede no coincidir con el histórico si la empresa cambió de ticker: FB→META, etc.).
Escribe dos máscaras para correr explica_factores.py con LIMPIO=nunca|fecha:
  nunca: saca las empresas cuyo ticker actual NUNCA estuvo en el S&P 500 (1996-2026).
  fecha: deja sólo las que estaban en el S&P 500 ese mes (más estricta; pierde las que cambiaron de ticker)."""
import numpy as np, pandas as pd
OUT = 'C:/ie-cache/explica'; Z = np.load(f'{OUT}/panel.npz', allow_pickle=True)
df = pd.DataFrame({'m': Z['m'], 'tk': Z['tk'], 'W': Z['W'], 'ws': Z['ws'], 'cap': np.exp(Z['lcap'])})
C = pd.read_csv('E:/FABRI INFLUENCIA/inteligencia-economica/datos/sp500/componentes.csv'); C['date'] = pd.to_datetime(C.date)
C['m'] = C.date.dt.year * 12 + C.date.dt.month - 1; C = C.sort_values('date').groupby('m').tickers.last()
norm = lambda t: str(t).upper().replace('.', '-')
nunca = set(); [nunca.update(norm(t) for t in s.split(',')) for s in C.values]
tk = df.tk.map(norm)
k_n = tk.isin(nunca).values
mi = C.reindex(range(df.m.min(), df.m.max() + 1)).ffill()
miembro = {m: set(norm(t) for t in s.split(',')) for m, s in mi.items()}
k_f = np.array([t in miembro[m] for t, m in zip(tk, df.m)])
np.save(f'{OUT}/limpio_nunca.npy', k_n); np.save(f'{OUT}/limpio_fecha.npy', k_f)
d = df.assign(n=~k_n, f=~k_f, a=df.m // 12)
print('peso del «SPY» reconstruido en empresas NUNCA del S&P 500 y fuera del S&P 500 ese mes, por año (promedio de los meses):')
print(pd.DataFrame({'nunca_SP500 %': d[d.n].groupby(['a', 'm']).W.sum().groupby('a').mean() * 100,
                    'fuera_ese_mes %': d[d.f].groupby(['a', 'm']).W.sum().groupby('a').mean() * 100,
                    'cartera en nunca %': d[d.n].groupby(['a', 'm']).ws.sum().groupby('a').mean() * 100}).round(2).to_string())
g = d[d.n].groupby('tk').agg(meses=('m', 'size'), peso_max=('W', 'max'), cap_max_mm=('cap', lambda v: v.max() / 1e9), cartera_max=('ws', 'max'))
print('\nlas 20 «nunca del S&P 500» con más peso (valor de mercado en miles de millones de US$):')
print(g.sort_values('peso_max', ascending=False).head(20).round(4).to_string())

# Regla final (las listas de arriba muestran que muchas sin ticker son legítimas: fusionadas o deslistadas, p. ej. Exxon, Google Inc.):
# sospechosa = ticker actual que nunca estuvo en el S&P 500  O  sin ticker y ≤ 6 meses en el universo (cáscaras con valor absurdo: Ameri Metro, Notis Global, Sunergy...).
tl = df.tk.str.fullmatch(r'[A-Z][A-Z0-9\-\.]{0,6}').values
nm = df.groupby('tk').m.transform('size').values
sosp = (tl & ~k_n) | (~tl & (nm <= 6))
np.save(f'{OUT}/limpio_sp.npy', ~sosp)
d = df.assign(s=sosp, a=df.m // 12)
print('\nREGLA FINAL: peso de las sospechosas en el «SPY» y en la cartera elegida (% promedio por mes):')
print(pd.DataFrame({'SPY %': d[d.s].groupby(['a', 'm']).W.sum().groupby('a').mean() * 100, 'cartera %': d[d.s].groupby(['a', 'm']).ws.sum().groupby('a').mean() * 100}).loc[2014:].round(2).to_string())
g = d[d.s].groupby('tk').agg(meses=('m', 'size'), peso_max=('W', 'max'), cap_max_mm=('cap', lambda v: v.max() / 1e9), cartera_max=('ws', 'max'))
print(g.sort_values('peso_max', ascending=False).head(15).round(4).to_string())
