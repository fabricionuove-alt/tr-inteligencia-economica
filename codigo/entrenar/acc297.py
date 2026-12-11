"""#297: acciones en circulación de respaldo para empresas sin dei:EntityCommonStockSharesOutstanding.
python acc297.py <companyfacts.zip o carpeta> salida.csv   →   id,fecha,presentado,acciones,fuente"""
import sys, os, json, zipfile, hashlib
anonimo = lambda cik: hashlib.sha256(('sal-ie-' + str(cik)).encode()).hexdigest()[:12]
src, out = sys.argv[1], sys.argv[2]
def items():
    if os.path.isdir(src):
        for n in sorted(os.listdir(src)):
            if n.startswith('CIK') and n.endswith('.json'): yield n, open(os.path.join(src, n), 'rb').read()
    else:
        z = zipfile.ZipFile(src)
        for n in z.namelist():
            if n.startswith('CIK') and n.endswith('.json'): yield n, z.read(n)
n = con = filas = 0
with open(out, 'w') as fh:
    fh.write('id,fecha,presentado,acciones,fuente\n')
    for nom, b in items():
        n += 1
        try: f = json.loads(b).get('facts', {})
        except Exception: continue
        if f.get('dei', {}).get('EntityCommonStockSharesOutstanding', {}).get('units', {}).get('shares'): continue
        s = f.get('us-gaap', {}).get('CommonStockSharesOutstanding', {}).get('units', {}).get('shares', [])
        s = [x for x in s if x.get('val') and x.get('filed') and x.get('end') and x.get('form') in ('10-K', '10-Q', '10-K/A', '10-Q/A')]; fu = 'usgaap'
        if not s:   # enmienda: promedio básico de trimestres (Meta y otras)
            from datetime import date
            dias = lambda x: (date.fromisoformat(x['end']) - date.fromisoformat(x['start'])).days if x.get('start') else 999
            s = [x for x in f.get('us-gaap', {}).get('WeightedAverageNumberOfSharesOutstandingBasic', {}).get('units', {}).get('shares', [])
                 if x.get('val') and x.get('filed') and x.get('end') and x.get('form') in ('10-K', '10-Q', '10-K/A', '10-Q/A') and dias(x) <= 100]; fu = 'promedio'
        if not s: continue
        con += 1; i = anonimo(nom[3:13])
        for x in s: fh.write(f"{i},{x['end']},{x['filed']},{x['val']},{fu}\n"); filas += 1
        if n % 2000 == 0: print(n, con, filas, flush=True)
print(f'LISTO {n} empresas, {con} con respaldo, {filas} filas')
