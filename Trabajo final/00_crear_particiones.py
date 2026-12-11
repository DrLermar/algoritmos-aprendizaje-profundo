"""
00_crear_particiones.py
=======================
Crea la carpeta AGUACATES/ con la estructura que esperan los notebooks de clase:

    AGUACATES/
        train/       Sano/  Rona/  Antracnosis/
        validation/  Sano/  Rona/  Antracnosis/
        test/        Sano/  Rona/  Antracnosis/

La separacion se hace POR FOTO, no por imagen: las 7 versiones de una misma
foto (original, espejos y rotaciones) siempre quedan en la misma particion.
Asi se evita la fuga de datos del articulo original.

  * train      -> las 7 versiones de cada foto (el aumento ya hecho sirve para entrenar)
  * validation -> solo 1 imagen por foto (la original)
  * test       -> solo 1 imagen por foto (la original)

Uso (desde la carpeta del proyecto):
    python 00_crear_particiones.py
    python 00_crear_particiones.py --semilla 7 --salida AGUACATES_s7   # otra particion
    python 00_crear_particiones.py --sobrescribir                      # regenerar

Requisitos: pandas (pip install pandas)
"""
import argparse
import os
import random
import shutil

import pandas as pd

CLASES = {'Healthy': 'Sano', 'Scab': 'Rona', 'Anthracnose': 'Antracnosis'}


def buscar_carpeta_imagenes(proyecto, excluir):
    """Busca la carpeta que contiene 'Avocado 0001.jpg' (las 3983 de entrenamiento)."""
    for raiz, dirs, archivos in os.walk(proyecto):
        dirs[:] = [d for d in dirs if os.path.join(raiz, d) not in excluir]
        if 'Avocado 0001.jpg' in archivos and 'Avocado 3983.jpg' in archivos:
            return raiz
    return None


def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser()
    p.add_argument('--proyecto', default=aqui, help='Carpeta del proyecto (por defecto, la de este script)')
    p.add_argument('--csv', default='avocado_grupos.csv')
    p.add_argument('--imagenes', default=None, help='Carpeta con Avocado 0001.jpg ... Avocado 3983.jpg (se busca sola si no se indica)')
    p.add_argument('--salida', default='AGUACATES')
    p.add_argument('--semilla', type=int, default=42)
    p.add_argument('--val', type=float, default=0.15)
    p.add_argument('--test', type=float, default=0.15)
    p.add_argument('--sobrescribir', action='store_true')
    a = p.parse_args()

    proyecto = os.path.abspath(a.proyecto)
    salida = os.path.join(proyecto, a.salida)
    csv_path = os.path.join(proyecto, a.csv)
    if not os.path.exists(csv_path):
        raise SystemExit(f'No encuentro {csv_path}. Copia avocado_grupos.csv a la carpeta del proyecto.')

    img_dir = a.imagenes or buscar_carpeta_imagenes(proyecto, excluir={salida})
    if not img_dir or not os.path.isdir(img_dir):
        raise SystemExit('No encuentro la carpeta con las 3983 imagenes (Avocado 0001.jpg ... Avocado 3983.jpg).\n'
                         'Ponla dentro de la carpeta del proyecto o indica --imagenes "ruta".')
    print('Imagenes :', img_dir)

    if os.path.exists(salida):
        if not a.sobrescribir:
            raise SystemExit(f'{salida} ya existe. Usa --sobrescribir para regenerarla.')
        shutil.rmtree(salida)

    g = pd.read_csv(csv_path)
    faltan = [i for i in g.Identification if not os.path.exists(os.path.join(img_dir, i + '.jpg'))]
    if faltan:
        raise SystemExit(f'Faltan {len(faltan)} imagenes, por ejemplo: {faltan[:3]}')

    # --- Separacion estratificada por clase, a nivel de foto unica ---
    fotos = g.groupby('grupo_foto_unica').Condition.first()      # cada foto tiene una sola clase
    rng = random.Random(a.semilla)
    particion_de_foto = {}
    for clase in sorted(fotos.unique()):
        ids = sorted(fotos[fotos == clase].index)
        rng.shuffle(ids)
        n_test = round(len(ids) * a.test)
        n_val = round(len(ids) * a.val)
        for i, f in enumerate(ids):
            particion_de_foto[f] = 'test' if i < n_test else ('validation' if i < n_test + n_val else 'train')

    g['particion'] = g.grupo_foto_unica.map(particion_de_foto)
    g['clase'] = g.Condition.map(CLASES)

    # En validation y test: una sola imagen por foto (la original con el numero mas bajo)
    eval_mask = g.particion != 'train'
    representante = (g[eval_mask & (g.transformacion == 'original')]
                     .sort_values('foto_original')
                     .groupby('grupo_foto_unica').head(1).index)
    g['usar'] = (~eval_mask) | g.index.isin(representante)

    # Verificaciones
    por_foto = g.groupby('grupo_foto_unica').particion.nunique()
    assert (por_foto == 1).all(), 'Una foto quedo en dos particiones'
    assert g[g.usar & eval_mask].groupby('grupo_foto_unica').size().max() == 1

    # Copiar
    for part in ['train', 'validation', 'test']:
        for c in CLASES.values():
            os.makedirs(os.path.join(salida, part, c), exist_ok=True)
    for _, r in g[g.usar].iterrows():
        shutil.copy2(os.path.join(img_dir, r.Identification + '.jpg'),
                     os.path.join(salida, r.particion, r.clase, r.Identification + '.jpg'))

    g.to_csv(os.path.join(salida, 'particion.csv'), index=False)

    print(f'\nParticion creada en: {salida}  (semilla {a.semilla})\n')
    tabla = g[g.usar].groupby(['particion', 'clase']).size().unstack().reindex(['train', 'validation', 'test'])
    tabla['TOTAL'] = tabla.sum(axis=1)
    print('Imagenes por particion:')
    print(tabla.to_string())
    fotos_tabla = g.groupby(['particion']).grupo_foto_unica.nunique().reindex(['train', 'validation', 'test'])
    print('\nFotos unicas por particion:')
    print(fotos_tabla.to_string())
    print('\nVerificado: ninguna foto aparece en mas de una particion.')


if __name__ == '__main__':
    main()
