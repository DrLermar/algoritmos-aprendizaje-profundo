"""
06b_etiquetas_kaggle.py

Recupera las etiquetas de las 100 imagenes de evaluacion (Avocado 001 ... Avocado 100) a partir
del repositorio de Kaggle de Campos-Ferreira ("Conjunto Completo", 669 imagenes etiquetadas en el
nombre del archivo).

Hipotesis: 669 = 569 fotografias originales de entrenamiento + 100 de evaluacion.
El script lo comprueba en lugar de suponerlo:
  1. Empareja cada imagen de Kaggle con las 569 originales y con las 100 de evaluacion
     (correlacion de Pearson sobre miniaturas 32x32 en gris, probando las 8 orientaciones).
  2. Con las 569 originales, cuya clase conocemos (avocado_grupos.csv), deduce que significa
     cada prefijo del nombre (A., R., S., ...) y verifica que no haya contradicciones.
  3. Asigna a cada imagen de evaluacion la clase de su pareja en Kaggle.
  4. Guarda etiquetas_externas/etiquetas_kaggle.csv con el mismo formato que 06a, para usarlo
     en 06_Evaluacion_Externa.ipynb con REFERENCIA = 'kaggle'.

Uso:
    pip install kagglehub          (una sola vez, dentro de entornogpu)
    python 06b_etiquetas_kaggle.py
El script descarga el conjunto con kagglehub. Si prefieres, descomprimelo dentro de la carpeta
del proyecto y el script lo usa sin descargar nada.
"""
import os, sys, datetime
import numpy as np
import pandas as pd
from PIL import Image

PROYECTO = os.path.dirname(os.path.abspath(__file__))
UMBRAL = 0.99          # correlacion minima para considerar que dos imagenes son la misma fotografia
CLASE_CSV = {'Healthy': 'Sano', 'Scab': 'Rona', 'Anthracnose': 'Antracnosis'}


def buscar_carpeta(raiz, *centinelas):
    for r, _, archivos in os.walk(raiz, followlinks=True):
        if all(c in archivos for c in centinelas):
            return r
    return None


def firma(ruta):
    """Miniatura 32x32 en gris, normalizada (media 0, norma 1)."""
    im = Image.open(ruta).convert('RGBA')
    fondo = Image.new('RGBA', im.size, (255, 255, 255, 255))   # por si hay transparencia
    im = Image.alpha_composite(fondo, im).convert('L').resize((32, 32), Image.BILINEAR)
    v = np.asarray(im, dtype=np.float64)
    v = v - v.mean()
    return v / (np.linalg.norm(v) + 1e-12)


def orientaciones(v):
    """Las 8 orientaciones posibles (4 rotaciones, con y sin espejo), aplanadas."""
    out = []
    for espejo in (False, True):
        b = np.fliplr(v) if espejo else v
        for k in range(4):
            out.append(np.rot90(b, k).ravel())
    return np.stack(out)


def cargar(carpeta, nombres):
    return np.stack([firma(os.path.join(carpeta, n)) for n in nombres])


# ------------------------------------------------------------------ carpetas
SLUG_KAGGLE = 'camposfe1/clasificacin-de-enfermedades-con-deep-learning'

KAGGLE = buscar_carpeta(PROYECTO, 'A.0.jpg')      # si ya lo descomprimiste dentro del proyecto
if KAGGLE is None:
    try:
        import kagglehub                           # pip install kagglehub
    except ImportError:
        sys.exit('Instala kagglehub (pip install kagglehub) o descomprime el conjunto de Kaggle dentro del proyecto.')
    print('Descargando el conjunto de Kaggle con kagglehub (solo la primera vez; despues usa la cache)...')
    ruta_kaggle = kagglehub.dataset_download(SLUG_KAGGLE)
    print('Descargado en:', ruta_kaggle)
    KAGGLE = buscar_carpeta(ruta_kaggle, 'A.0.jpg')
ORIG = buscar_carpeta(PROYECTO, 'Avocado 0001.jpg', 'Avocado 0569.jpg')
EVAL = buscar_carpeta(PROYECTO, 'Avocado 001.jpg', 'Avocado 100.jpg')
for nombre, c in [('Kaggle (A.0.jpg)', KAGGLE), ('originales (Avocado 0001.jpg)', ORIG),
                  ('evaluacion (Avocado 001.jpg)', EVAL)]:
    print(f'{nombre:32s}: {c}')
    if c is None:
        sys.exit(f'No encontre la carpeta {nombre} dentro de {PROYECTO}')

grupos = pd.read_csv(os.path.join(PROYECTO, 'avocado_grupos.csv'))
orig = grupos[grupos['transformacion'] == 'original'].copy()
orig['archivo'] = orig['Identification'] + '.jpg'
orig['clase'] = orig['Condition'].map(CLASE_CSV)

kag = sorted(f for f in os.listdir(KAGGLE) if f.lower().endswith(('.jpg', '.jpeg', '.png')))
eva = sorted(f for f in os.listdir(EVAL) if f.startswith('Avocado ') and f.lower().endswith('.jpg'))
print(f'\nImagenes: Kaggle {len(kag)} | originales {len(orig)} | evaluacion {len(eva)}')

print('Calculando firmas...')
F_kag = cargar(KAGGLE, kag)
F_ori = cargar(ORIG, orig['archivo'].tolist()).reshape(len(orig), -1)
F_eva = cargar(EVAL, eva).reshape(len(eva), -1)

# Correlacion maxima sobre las 8 orientaciones de cada imagen de Kaggle
O_kag = np.stack([orientaciones(v) for v in F_kag])           # (n_kag, 8, 1024)
corr_ori = np.einsum('kod,nd->kon', O_kag, F_ori).max(axis=1)  # (n_kag, n_ori)
corr_eva = np.einsum('kod,nd->kon', O_kag, F_eva).max(axis=1)  # (n_kag, n_eva)

prefijo = [f.split('.')[0] for f in kag]
filas = []
for i, f in enumerate(kag):
    jo, je = corr_ori[i].argmax(), corr_eva[i].argmax()
    co, ce = corr_ori[i, jo], corr_eva[i, je]
    if max(co, ce) < UMBRAL:
        origen, pareja, c = 'sin pareja', '', max(co, ce)
    elif co >= ce:
        origen, pareja, c = 'original', orig['archivo'].iloc[jo], co
    else:
        origen, pareja, c = 'evaluacion', eva[je], ce
    filas.append({'kaggle': f, 'prefijo': prefijo[i], 'origen': origen, 'pareja': pareja, 'correlacion': round(float(c), 5)})
tab = pd.DataFrame(filas)
os.makedirs(os.path.join(PROYECTO, 'etiquetas_externas'), exist_ok=True)
tab.to_csv(os.path.join(PROYECTO, 'etiquetas_externas', 'emparejamiento_kaggle.csv'), index=False)

print('\n=== 1. De donde viene cada imagen de Kaggle ===')
print(pd.crosstab(tab['prefijo'], tab['origen'], margins=True, margins_name='Total').to_string())

# ------------------------------------------------------------------ significado de los prefijos
m = tab[tab['origen'] == 'original'].merge(orig[['archivo', 'clase']], left_on='pareja', right_on='archivo')
print('\n=== 2. Prefijo de Kaggle contra la clase conocida de las 569 originales ===')
cruce = pd.crosstab(m['prefijo'], m['clase'])
print(cruce.to_string())
significado = cruce.idxmax(axis=1).to_dict()
contradicciones = int((m['prefijo'].map(significado) != m['clase']).sum())
print('Significado deducido:', significado)
print('Contradicciones (prefijo distinto de la clase conocida):', contradicciones)

# ------------------------------------------------------------------ etiquetas de evaluacion
e = tab[tab['origen'] == 'evaluacion'].copy()
e['etiqueta'] = e['prefijo'].map(significado)
repetidas = e['pareja'].duplicated(keep=False)
faltan = sorted(set(eva) - set(e['pareja']))
print('\n=== 3. Imagenes de evaluacion ===')
print(f'Con pareja en Kaggle: {e["pareja"].nunique()} de {len(eva)}')
print(f'Sin pareja: {faltan if faltan else "ninguna"}')
if repetidas.any():
    print('Con mas de una pareja (revisar a mano):')
    print(e[repetidas].sort_values('pareja').to_string(index=False))
print('\nComposicion recuperada:', e.drop_duplicates('pareja')['etiqueta'].value_counts().to_dict())
print('Composicion del articulo (Cuadro 3): {Sano: 47, Rona: 43, Antracnosis: 10}')

hoy = datetime.date.today().isoformat()
salida = (e.drop_duplicates('pareja')
          .assign(etiquetador='kaggle', fecha=hoy,
                  nota=lambda d: 'Kaggle ' + d['kaggle'] + ' r=' + d['correlacion'].astype(str))
          .rename(columns={'pareja': 'archivo'})
          [['archivo', 'etiquetador', 'etiqueta', 'nota', 'fecha']]
          .sort_values('archivo'))
ruta = os.path.join(PROYECTO, 'etiquetas_externas', 'etiquetas_kaggle.csv')
salida.to_csv(ruta, index=False)
print(f'\nGuardado: {ruta}')
print("Siguiente paso: en 06_Evaluacion_Externa.ipynb pon REFERENCIA = 'kaggle' y ejecutalo.")
