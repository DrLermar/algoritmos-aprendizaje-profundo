# Trabajo final: clasificación de enfermedades del fruto de aguacate sin fuga de datos

**Curso:** Algoritmos de Aprendizaje Profundo · Posgrado en Ingeniería Agrícola y Uso Integral del Agua, Universidad Autónoma Chapingo
**Autor:** David Lerma-Ramírez

Se comparan cuatro modelos para clasificar frutos de aguacate cv. Fuerte como **sanos**, **con roña** o **con antracnosis**: la CNN de Campos-Ferreira y González-Camacho (2021), VGG16 y EfficientNetB0 preentrenados, y una arquitectura híbrida que fusiona VGG16 y EfficientNetB0. Todos se evalúan con una partición agrupada por fotografía, para que versiones rotadas de una misma foto no queden en entrenamiento y prueba. También se evalúan con un conjunto externo de 100 imágenes.

📄 **Reporte:** [`Reporte Final/main.pdf`](Reporte%20Final/main.pdf)

## Resultados principales

| Modelo | Exactitud (prueba, 85 fotos) | F1 macro | Antracnosis detectada | Exactitud (externo, 100) |
|---|---|---|---|---|
| EfficientNetB0 | 0.847 | 0.840 | 16/22 | 0.71 |
| Híbrido VGG16 + EfficientNetB0 | 0.835 | 0.829 | 14/22 | 0.70 |
| VGG16 | 0.824 | 0.810 | 14/22 | 0.72 |
| CNN original (réplica fiel) | 0.788 | 0.767 | 11/22 | 0.62 |
| CNN original (protocolo del proyecto) | 0.765 | 0.755 | 12/22 | 0.62 |

Ninguna diferencia fue significativa con la prueba de McNemar en el conjunto interno (p ≥ 0.12).

## Notebooks

Ejecútalos en este orden. Cada botón abre el notebook en Google Colab con sus salidas.

| # | Notebook | Qué hace | Colab |
|---|---|---|---|
| 00 | `00_crear_particiones.py` | Crea `AGUACATES/` (partición 70/15/15 agrupada por fotografía, semilla 42) a partir de `avocado_grupos.csv`. Los notebooks lo llaman solos si falta. | — |
| 01 | `01_VGG16.ipynb` | Prueba 1: VGG16 preentrenado, dos fases | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/entrega-final/Trabajo%20final/01_VGG16.ipynb) |
| 02 | `02_EfficientNet.ipynb` | Prueba 2: EfficientNetB0 preentrenado, dos fases | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/entrega-final/Trabajo%20final/02_EfficientNet.ipynb) |
| 03 | `03_Hibrido_VGG16_EfficientNet.ipynb` | Prueba 3: arquitectura híbrida propia | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/entrega-final/Trabajo%20final/03_Hibrido_VGG16_EfficientNet.ipynb) |
| 05 | `05_CNN_Articulo.ipynb` | Línea base: CNN del artículo original (réplica fiel y con el protocolo del proyecto) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/entrega-final/Trabajo%20final/05_CNN_Articulo.ipynb) |
| 04 | `04_Comparacion.ipynb` | Tabla comparativa, gráfica y prueba de McNemar. Corre de inmediato con los resultados ya guardados en `resultados/`. | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/entrega-final/Trabajo%20final/04_Comparacion.ipynb) |
| 06 | `06_Evaluacion_Externa.ipynb` | Evaluación en las 100 imágenes externas (requiere haber entrenado los modelos) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/entrega-final/Trabajo%20final/06_Evaluacion_Externa.ipynb) |

**Scripts auxiliares**
- `capas_propias.py`: capa `PreprocesoVGG16` del modelo híbrido (necesaria para cargarlo).
- `06b_etiquetas_kaggle.py`: recupera las etiquetas de las 100 imágenes externas del repositorio de los autores en Kaggle. El resultado ya está en `etiquetas_externas/`.
- `08_extraer_resultados.py`: reúne las cifras de `resultados/` para el reporte.

**En Colab:** elige *Entorno de ejecución → Cambiar tipo de entorno → GPU (T4)*. El notebook clona este repositorio en `/content` y crea la partición automáticamente; no hace falta Google Drive. Los resultados se guardan en la sesión de Colab y se pierden al cerrarla. Para una prueba rápida, pon `PRUEBA_RAPIDA = True` en la primera celda de código.

## Estructura

```
Trabajo final/
├── 00_crear_particiones.py ... 08_extraer_resultados.py   código
├── avocado_grupos.csv           imagen -> fotografía original (566 fotos únicas)
├── Fotos Aguacates/             imágenes de Campos-Ferreira y González-Camacho (2021)
│   ├── Aguacates sin fondo entrenamiento/   3983 imágenes (569 fotos × 7 versiones)
│   └── Aguacates sin fondo evaluacion/      100 imágenes del conjunto externo
├── etiquetas_externas/          etiquetas de las 100 imágenes (Kaggle)
├── resultados/                  métricas, predicciones, curvas y matrices de cada modelo
└── Reporte Final/               manuscrito en LaTeX, figuras y PDF
```

## Datos y créditos

Las imágenes pertenecen a Campos-Ferreira, U. E., y González-Camacho, J. M. (2021). Clasificador de red neuronal convolucional para identificar enfermedades del fruto de aguacate (*Persea americana* Mill.) a partir de imágenes digitales. *Agrociencia*, 55(8), 695–709. https://doi.org/10.47163/agrociencia.v55i8.2662. Las etiquetas del conjunto externo provienen del [repositorio de Kaggle del autor](https://www.kaggle.com/datasets/camposfe1/clasificacin-de-enfermedades-con-deep-learning). Se incluyen aquí solo para reproducir los experimentos.

Los diagramas de arquitectura se generaron con [PlotNeuralNet](https://github.com/HarisIqbal88/PlotNeuralNet) (licencia en `Reporte Final/figuras/diagramas/`).
