"""
Apunta los enlaces (PDF, README, botones de Colab) y la descarga de los notebooks
a una version fija del repositorio, o los regresa a la rama main.

Uso, desde la raiz del repositorio:
    python3 fijar_version.py                 # apunta a la etiqueta entrega-final
    python3 fijar_version.py --version main  # regresa todo a main
"""
import argparse, glob, json, os, re

ap = argparse.ArgumentParser()
ap.add_argument('--version', default='entrega-final')
v = ap.parse_args().version
raiz = os.path.dirname(os.path.abspath(__file__))
tf = os.path.join(raiz, 'Trabajo final')
REPO = r'DrLermar/algoritmos-aprendizaje-profundo'

def enlaces(t):
    # github.com/.../blob|tree/<ref>/Trabajo...  y  colab.../github/.../blob/<ref>/Trabajo...
    return re.sub(rf'({REPO}/(?:blob|tree)/)[^/\s]+(/Trabajo)', rf'\g<1>{v}\g<2>', t)

def clonado(t):
    t = re.sub(r"'--depth', '1', '--branch', '[^']+', ", "'--depth', '1', ", t)
    if v != 'main':
        t = t.replace("'--depth', '1', ", f"'--depth', '1', '--branch', '{v}', ")
    return t

def a_lineas(t):
    l = t.split('\n')
    return [x + '\n' for x in l[:-1]] + ([l[-1]] if l[-1] else [])

cambiados = []
for ruta in sorted(glob.glob(os.path.join(tf, '0*.ipynb'))):
    nb = json.load(open(ruta, encoding='utf-8')); cambio = False
    for c in nb['cells']:
        s = ''.join(c['source'])
        n = enlaces(s)
        if c['cell_type'] == 'code':
            n = clonado(n)
        if n != s:
            c['source'] = a_lineas(n); cambio = True
    if cambio:
        with open(ruta, 'w', encoding='utf-8') as f:
            json.dump(nb, f, ensure_ascii=False, indent=1); f.write('\n')
        cambiados.append(os.path.relpath(ruta, raiz))

for ruta in [os.path.join(tf, 'README.md'), os.path.join(tf, 'Reporte Final', 'main.tex')]:
    if os.path.exists(ruta):
        s = open(ruta, encoding='utf-8').read(); n = enlaces(s)
        if n != s:
            open(ruta, 'w', encoding='utf-8').write(n); cambiados.append(os.path.relpath(ruta, raiz))

print(f'Version: {v}')
print('\n'.join('  modificado: ' + c for c in cambiados) or '  nada que cambiar')
if any(c.endswith('main.tex') for c in cambiados):
    print('Recuerda recompilar main.tex para actualizar main.pdf.')
