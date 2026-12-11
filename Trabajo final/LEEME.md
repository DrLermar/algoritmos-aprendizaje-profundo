# Proyecto: clasificación de enfermedades del aguacate

## Estructura de la carpeta

```
PROYECTO_AGUACATE/
├── LEEME.md
├── avocado_grupos.csv                 <- etiquetas + grupo de foto de cada imagen
├── 00_crear_particiones.py            <- crea AGUACATES/ (lo ejecutan los notebooks solos)
├── 01_VGG16.ipynb                     <- Prueba 1
├── 02_EfficientNet.ipynb              <- Prueba 2
├── 03_Hibrido_EffiMultiRuta.ipynb     <- Prueba 3 (y ablación)
├── 04_Comparacion.ipynb               <- tabla final, gráfica y McNemar
├── Fotos Aguacates/
│   ├── Aguacates sin fondo entrenamiento/   <- las 3983 imágenes (Avocado 0001.jpg ... 3983.jpg)
│   └── Aguacates sin fondo evaluación/      <- las 100 sin etiquetas (no se usan)
│
├── AGUACATES/        <- se crea sola: train / validation / test, separada por foto
└── resultados/       <- se crea sola: una subcarpeta por modelo
```

## Orden de ejecución

1. `01_VGG16.ipynb`
2. `02_EfficientNet.ipynb`
3. `03_Hibrido_EffiMultiRuta.ipynb` con `VARIANTE = 'hibrido'`
4. `03_Hibrido_EffiMultiRuta.ipynb` otra vez, con `VARIANTE = 'multiruta_desde_cero'` (ablación)
5. `04_Comparacion.ipynb`

El primer notebook que se ejecute crea `AGUACATES/`; los demás la reutilizan, así que todos se evalúan
con exactamente las mismas imágenes de prueba.

## Antes de la corrida larga

Pon `PRUEBA_RAPIDA = True` en la celda de configuración y ejecuta el notebook completo.
Tarda un par de minutos y confirma que todo funciona. Luego regresa a `False` para el entrenamiento real.
Los resultados de una prueba rápida no sirven para el reporte (el notebook 04 lo advierte).

## Colab

Sube toda la carpeta a `MyDrive/PROYECTO_AGUACATE` (si usas otro nombre, ajusta `PROYECTO` en la
primera celda de cada notebook). Activa la GPU en *Entorno de ejecución → Cambiar tipo de entorno → T4 GPU*.

## Laptop (Ubuntu / WSL2)

Abre la carpeta en VSCode y ejecuta los notebooks desde ahí. Si usas WSL2, la carpeta debe estar
dentro de Ubuntu (por ejemplo `~/PROYECTO_AGUACATE`), no en `/mnt/c/...`, porque leer miles de
imágenes desde el disco de Windows es mucho más lento.

Dependencias:
```
pip install "tensorflow[and-cuda]" pandas scikit-learn scipy seaborn matplotlib
```

## Separación de datos

566 fotos únicas → 70 % entrenamiento / 15 % validación / 15 % prueba, estratificado por clase.
- train: las 7 versiones de cada foto (2772 imágenes)
- validation y test: 1 imagen por foto (85 cada una)

Ninguna foto aparece en más de una partición. El detalle queda en `AGUACATES/particion.csv`.
