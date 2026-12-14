"""
06_Evaluacion_Externa.ipynb: si no hay modelos entrenados (como en Colab recien abierto),
usa las predicciones guardadas en resultados/<modelo>/predicciones_externas_kaggle.csv.
Uso, desde la raiz del repositorio:  python3 arreglar_06.py
"""
import json, os

CELDA = r'''from sklearn.metrics import accuracy_score, f1_score, confusion_matrix

# Fuente de las predicciones de cada modelo:
#   - el modelo entrenado (resultados/<modelo>/mejor_modelo.keras), si existe;
#   - si no, las predicciones guardadas (resultados/<modelo>/predicciones_externas{SUFIJO}.csv),
#     que es lo que ocurre en Colab sin haber entrenado, porque los pesos no se suben a GitHub.
FUENTES = {n: 'modelo' for n in MODELOS}
for ruta in sorted(glob.glob(os.path.join(RES, '*', f'predicciones_externas{SUFIJO}.csv'))):
    n = os.path.basename(os.path.dirname(ruta))
    FUENTES.setdefault(n, 'guardadas')
if not FUENTES:
    raise SystemExit('No hay modelos entrenados ni predicciones guardadas. Entrena primero los modelos (notebooks 01, 02, 03 y 05).')
for n, f in FUENTES.items():
    print(f'  {n:35s} -> {"modelo entrenado" if f == "modelo" else "predicciones guardadas"}')

filas, PRED = [], {}
for nombre, fuente in FUENTES.items():
    ruta_pred = os.path.join(RES, nombre, f'predicciones_externas{SUFIJO}.csv')
    if fuente == 'modelo':
        modelo = MODELOS[nombre]
        tam = tuple(modelo.input_shape[1:3])
        x = cargar_imagenes(tam)
        x = PREPROCESAMIENTO.get(nombre, lambda v: v)(x.copy())
        prob = modelo.predict(x, batch_size=16, verbose=0)
        y_pred = prob.argmax(1)
        pd.DataFrame({'archivo': ARCHIVOS, 'real': [CLASES[i] for i in Y_TRUE], 'pred': [CLASES[i] for i in y_pred],
                      'correcto': (Y_TRUE == y_pred).astype(int),
                      **{f'prob_{c}': prob[:, i] for i, c in enumerate(CLASES)}}
                     ).to_csv(ruta_pred, index=False)
    else:
        guardadas = pd.read_csv(ruta_pred).set_index('archivo').reindex(ARCHIVOS)
        if guardadas['pred'].isna().any():
            print(f'  Aviso: a {nombre} le faltan predicciones para algunas imagenes; se omite.')
            continue
        y_pred = np.array([CLASES.index(c) for c in guardadas['pred']])
    PRED[nombre] = y_pred

    f1c = f1_score(Y_TRUE, y_pred, average=None, labels=range(3), zero_division=0)
    n_antr = int((Y_TRUE == 2).sum())
    interno = os.path.join(RES, nombre, 'resumen.json')
    acc_interna = json.load(open(interno))['test_accuracy'] if os.path.exists(interno) else np.nan
    filas.append({'Modelo': nombre,
                  'Exactitud externa': accuracy_score(Y_TRUE, y_pred),
                  'F1 macro externo': f1_score(Y_TRUE, y_pred, average='macro', zero_division=0),
                  **{f'F1 {c}': v for c, v in zip(CLASES, f1c)},
                  'Antracnosis detectadas': f'{int(((Y_TRUE == 2) & (y_pred == 2)).sum())}/{n_antr}',
                  'Exactitud prueba interna (85)': acc_interna})

TABLA = pd.DataFrame(filas).sort_values('F1 macro externo', ascending=False).reset_index(drop=True)
TABLA.to_csv(os.path.join(SALIDA, 'tabla_externa.csv'), index=False)
print(f'\nn = {len(Y_TRUE)} imagenes. El articulo original reporto {EXACTITUD_ARTICULO:.0%} de exactitud en este conjunto.')
TABLA.round(3)'''

def a_lineas(t):
    l = t.split('\n')
    return [x + '\n' for x in l[:-1]] + ([l[-1]] if l[-1] else [])

ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Trabajo final', '06_Evaluacion_Externa.ipynb')
nb = json.load(open(ruta, encoding='utf-8'))
n = 0
for c in nb['cells']:
    s = ''.join(c['source'])
    if c['cell_type'] == 'code' and 'filas, PRED = [], {}' in s and 'FUENTES' not in s:
        c['source'] = a_lineas(CELDA); c['outputs'] = []; c['execution_count'] = None; n += 1
    if c['cell_type'] == 'code' and "raise SystemExit('No hay etiquetas. Primero usa 06a_Etiquetado.ipynb.')" in s:
        c['source'] = a_lineas(s.replace("Primero usa 06a_Etiquetado.ipynb.", "Falta etiquetas_externas/etiquetas_kaggle.csv (se crea con 06b_etiquetas_kaggle.py)."))
if n:
    with open(ruta, 'w', encoding='utf-8') as f:
        json.dump(nb, f, ensure_ascii=False, indent=1); f.write('\n')
print('06_Evaluacion_Externa.ipynb:', 'corregido' if n else 'sin cambios (ya estaba corregido)')
