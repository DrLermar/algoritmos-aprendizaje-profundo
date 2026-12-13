"""
08_extraer_resultados.py
Imprime en pantalla los datos exactos que faltan para completar la seccion de Resultados.
Puede estar en "Trabajo final" o dentro de "resultados", y ejecutarse desde cualquier carpeta.
Copia TODO lo que imprima y pegalo en el chat.
"""
import os, glob, json
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
candidatos = [os.path.join(AQUI, 'resultados'), AQUI, os.path.join(os.getcwd(), 'resultados')]
RES = next((c for c in candidatos if glob.glob(os.path.join(c, '*', 'resumen.json'))), None)
if RES is None:
    raise SystemExit('No encuentro la carpeta resultados. Pon este script en "Trabajo final" o dentro de "resultados".')
print('Leyendo:', RES)

print('=== Entrenamiento por modelo ===')
for d in sorted(glob.glob(os.path.join(RES, '*'))):
    r = os.path.join(d, 'resumen.json')
    if not os.path.exists(r):
        continue
    s = json.load(open(r))
    fila = {'modelo': s['modelo'], 'fase_elegida': s.get('fase_elegida'),
            'epocas_totales': s.get('epocas_entrenadas'), 'tiempo_min': s.get('tiempo_entrenamiento_min'),
            'test_acc': round(s['test_accuracy'], 4), 'test_f1_macro': round(s['test_f1_macro'], 4)}
    for fase in (1, 2):
        h = os.path.join(d, f'history_fase{fase}.csv')
        if os.path.exists(h):
            hh = pd.read_csv(h)
            fila[f'f{fase}_epocas'] = len(hh)
            fila[f'f{fase}_min_val_loss'] = round(hh['val_loss'].min(), 4)
            fila[f'f{fase}_epoca_min_val_loss'] = int(hh['val_loss'].idxmin()) + 1
            fila[f'f{fase}_max_val_acc'] = round(hh['val_acc'].max(), 4)
            fila[f'f{fase}_ultima_train_acc'] = round(hh['acc'].iloc[-1], 4)
            fila[f'f{fase}_ultima_train_loss'] = round(hh['loss'].iloc[-1], 4)
    print(json.dumps(fila, ensure_ascii=False))

for nombre in ['tabla_comparativa.csv', 'mcnemar.csv']:
    p = os.path.join(RES, nombre)
    print(f'\n=== {nombre} ===')
    print(pd.read_csv(p).to_string(index=False) if os.path.exists(p) else 'NO EXISTE: corre 04_Comparacion.ipynb')
