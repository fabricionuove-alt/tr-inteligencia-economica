"""#274 en Kaggle (CPU, 4 núcleos). python armar_kaggle274.py NOMBRE SEGUNDOS "modo forma lam año" ...  -> C:/ie-cache/kaggle287/push-NOMBRE"""
import json, os, sys
NOMBRE, SEG, ENVX = sys.argv[1], int(sys.argv[2]), sys.argv[3]; TAREAS = sys.argv[4:]
slots = [TAREAS[k::4] for k in range(4)]
guion = 'set -u\ncd /kaggle/working\nDATOS=$(find /kaggle/input -name datos297.npz | head -1); echo "datos: $DATOS"; echo "== empieza $(date +%T) núcleos $(nproc)"\n'
for k, s in enumerate(slots):
    if s: guion += '( ' + ' ; '.join(f'DATOS=$DATOS GDROP=0 NSEM=5 NOIG=1 MEDIA={t.split("|")[1] if "|" in t else 0} HILOS=1 SAL=/kaggle/working {ENVX} python -u nn293.py {t.split("|")[0]}' for t in s) + f' ) > registro-{k}.txt 2>&1 &\n'
guion += 'wait; echo "== fin $(date +%T)"; ls f293* 2>/dev/null | wc -l; tail -n 3 registro-*.txt\n'
cel = lambda src: {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': src}
here = os.path.dirname(os.path.abspath(__file__))
celdas = [cel(['%%writefile fijas297.b64\n', open('C:/ie-cache/297/fijas297.b64').read()]), cel(['%%writefile sector297.b64\n', open('C:/ie-cache/297/sector297.b64').read()]), cel(['%%writefile nn293.py\n'] + open(os.path.join(here, 'nn299.py'), encoding='utf-8').read().splitlines(keepends=True)),
          cel(['%%writefile corrida.sh\n'] + guion.splitlines(keepends=True)),
          cel([f'!timeout {SEG} bash corrida.sh 2>&1 | tee corrida.txt'])]
d = f'C:/ie-cache/kaggle287/push-{NOMBRE}'; os.makedirs(d, exist_ok=True)
json.dump({'cells': celdas, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 5}, open(f'{d}/notebook.ipynb', 'w', encoding='utf-8'))
json.dump({'id': f'fabri9/{NOMBRE}', 'title': NOMBRE, 'code_file': 'notebook.ipynb', 'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
           'enable_gpu': False, 'enable_internet': False, 'dataset_sources': ['fabri9/ie-297'], 'competition_sources': [], 'kernel_sources': []},
          open(f'{d}/kernel-metadata.json', 'w', encoding='utf-8'), indent=2)
print(d, len(TAREAS), 'tareas')
