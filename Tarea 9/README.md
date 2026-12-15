# Modelo residual ResNet50: ¿qué cambia?

## 1. ¿Qué es ResNet50?

### 1.1 Origen

ResNet (*Residual Network*) fue propuesta por **Kaiming He, Xiangyu Zhang, Shaoqing Ren y Jian Sun**, de Microsoft Research, en el artículo *Deep Residual Learning for Image Recognition*. Se publicó en arXiv en diciembre de 2015 y se presentó en CVPR 2016. Con un conjunto de redes residuales, los autores ganaron el primer lugar en clasificación de ILSVRC 2015 (ImageNet), con 3.57 % de error top-5 en el conjunto de prueba. También ganaron detección y localización en ImageNet, y detección y segmentación en COCO.

El número indica las **capas con pesos**: ResNet50 tiene 50 (convoluciones más la capa densa final). En el mismo artículo hay versiones de 18, 34, 101 y 152 capas.

### 1.2 El problema que resuelve: la degradación

Antes de ResNet se pensaba que bastaba con apilar más capas para obtener mejores redes. Los autores mostraron que en una red **plana** (capas en serie, como VGG), a partir de cierta profundidad, agregar capas **aumenta el error de entrenamiento**, no solo el de prueba:

- En CIFAR-10, una red plana de 56 capas tuvo mayor error de entrenamiento que una de 20.
- En ImageNet, la red plana de 34 capas tuvo 28.54 % de error top-1, peor que la de 18 capas (27.94 %).

A esto se le llama **problema de degradación**. No es sobreajuste, porque el sobreajuste baja el error de entrenamiento y sube el de prueba. Aquí empeoran los dos. Tampoco es el desvanecimiento del gradiente clásico, porque esas redes ya usaban BatchNormalization. El problema es que al optimizador le cuesta encontrar buenos pesos en redes planas muy profundas.

El argumento de los autores es este: una red de 34 capas siempre podría ser al menos tan buena como una de 18, porque bastaría con que las 16 capas extra copiaran su entrada (función identidad). Que no lo logre indica que **para capas no lineales es difícil aprender la identidad**.

### 1.3 La idea: aprendizaje residual

En lugar de pedirle a un grupo de capas que aprenda la transformación completa $H(x)$, ResNet les pide aprender solo la **diferencia** o **residuo**:

$$F(x) = H(x) - x \quad\Longrightarrow\quad H(x) = F(x) + x$$

La entrada $x$ se suma a la salida por un **atajo** (*shortcut* o *skip connection*) que no tiene parámetros:

$$y = F(x, \{W_i\}) + x$$

![Bloque plano frente a bloque residual](figuras/plano_vs_residual.png)

*Figura 1. Bloque plano (VGG) y bloque residual (ResNet). Las capas del bloque residual solo aprenden la corrección $F(x)$.*

Esto tiene dos ventajas:

1. **La identidad es fácil.** Si un bloque no aporta, basta con que sus pesos lleven $F(x)$ a cero, lo cual es mucho más fácil que aprender a copiar la entrada.
2. **El gradiente fluye mejor.** Al derivar la suma, el atajo aporta un término constante: $\frac{\partial H}{\partial x} = \frac{\partial F}{\partial x} + I$. El gradiente puede llegar a las primeras capas por los atajos sin atravesar todas las convoluciones.

Con atajos, el resultado en ImageNet se invierte: ResNet-34 obtuvo 25.03 % de error top-1, mejor que ResNet-18 (27.88 %). La red más profunda ya es la mejor.

Cuando $x$ y $F(x)$ no tienen la misma forma (cambia el número de canales o el tamaño), no se pueden sumar directamente. Entonces el atajo usa una **proyección** $W_s$, que es una convolución 1×1:

$$y = F(x, \{W_i\}) + W_s\,x$$

El artículo compara tres opciones de atajo: A (identidad con relleno de ceros), B (proyección solo cuando cambian las dimensiones) y C (proyección siempre). ResNet50, 101 y 152 usan la **opción B**.

### 1.4 El bloque *bottleneck*

ResNet18 y ResNet34 usan un bloque básico de dos convoluciones 3×3. A partir de ResNet50 se usa el bloque **bottleneck** ("cuello de botella"), que tiene tres convoluciones:

| Capa | Función | Ejemplo en conv2_x |
|---|---|---|
| Conv 1×1 | **Reduce** el número de canales | 256 → 64 |
| Conv 3×3 | **Procesa** la información espacial con pocos canales | 64 → 64 |
| Conv 1×1 | **Expande** de nuevo los canales (×4) | 64 → 256 |

La convolución 3×3, que es la más costosa, trabaja con 4 veces menos canales. Así se puede hacer la red más profunda sin que el cómputo crezca demasiado. Cada convolución va seguida de BatchNormalization, y todas menos la última llevan ReLU. La última ReLU se aplica **después** de la suma.

![Bloques bottleneck con atajo identidad y con proyección](figuras/bottleneck.png)

*Figura 2. Izquierda: bloque con atajo identidad (sin parámetros). Derecha: primer bloque de una etapa, donde el atajo necesita una Conv 1×1 con paso 2 para igualar canales y tamaño.*

### 1.5 Arquitectura completa

ResNet50 tiene una convolución inicial, cuatro **etapas** de bloques bottleneck y una cabeza de clasificación:

| Etapa | Salida | Composición |
|---|---|---|
| conv1 | 112×112×64 | Conv 7×7, 64 filtros, paso 2 |
| conv2_x | 56×56×256 | MaxPool 3×3, paso 2, y **3 bloques** [1×1, 64 · 3×3, 64 · 1×1, 256] |
| conv3_x | 28×28×512 | **4 bloques** [1×1, 128 · 3×3, 128 · 1×1, 512] |
| conv4_x | 14×14×1024 | **6 bloques** [1×1, 256 · 3×3, 256 · 1×1, 1024] |
| conv5_x | 7×7×2048 | **3 bloques** [1×1, 512 · 3×3, 512 · 1×1, 2048] |
| Cabeza | 1×1×1000 | *Global Average Pooling*, densa de 1000 y softmax |

- **Cuenta de capas:** 1 (conv1) + 16 bloques × 3 convoluciones + 1 (densa) = **50**. Las convoluciones de proyección de los atajos no se cuentan.
- **Reducción de tamaño:** no hay MaxPooling entre etapas. El tamaño se reduce a la mitad con convoluciones de paso 2 en el primer bloque de conv3, conv4 y conv5.
- **Tamaño:** unos **25.6 millones de parámetros** y **3.8 mil millones de FLOPs** por imagen de 224×224. El artículo cuenta como FLOPs las multiplicaciones-sumas.

![Arquitectura de ResNet50](figuras/resnet50.png)

*Figura 3. ResNet50 completa. Cada caja de las etapas es un bloque bottleneck. Las líneas azules son atajos identidad y las rojas punteadas son atajos con proyección. Por espacio, la red se parte en dos renglones en el punto A.*

### 1.6 ResNet50 en Keras

Keras incluye ResNet50 preentrenada en ImageNet, igual que VGG16:

```python
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.applications.resnet50 import preprocess_input

base = ResNet50(include_top=False, weights='imagenet', input_shape=(224, 224, 3))
base.trainable = False
```

- **Preprocesamiento:** `resnet50.preprocess_input` usa el mismo modo que `vgg16.preprocess_input` (modo *caffe*): convierte RGB a BGR y resta la media de ImageNet, sin dividir entre 255. **No se debe usar `rescale=1./255`.**
- **Nombres de capas:** siguen las etapas de la tabla, por ejemplo `conv4_block6_out` o `conv5_block1_1_conv`. Para hacer *fine-tuning* de la última etapa se descongela desde `conv5_block1`. Conviene mantener congeladas las capas BatchNormalization, igual que hicimos con EfficientNet.

Así se escribe un bloque bottleneck con el mismo estilo del notebook de clase:

```python
def bloque_bottleneck(x, f, stride=1, nombre='b'):
    """Bloque bottleneck de ResNet50: 1x1 (reduce) -> 3x3 -> 1x1 (expande x4) + atajo."""
    atajo = x
    y = conv_bn_relu(x, f, 1, strides=stride)       # reduce (y /2 si stride=2)
    y = conv_bn_relu(y, f, 3)                       # procesa
    y = layers.Conv2D(4 * f, 1, use_bias=False)(y)  # expande, sin ReLU
    y = layers.BatchNormalization()(y)

    if x.shape[-1] != 4 * f or stride != 1:         # opción B: proyección solo si hace falta
        atajo = layers.Conv2D(4 * f, 1, strides=stride, use_bias=False)(x)
        atajo = layers.BatchNormalization()(atajo)

    y = layers.Add(name=f'{nombre}_add')([y, atajo])  # F(x) + x
    return layers.Activation('relu')(y)
```

---

## 2. ¿Qué cambia respecto a VGG16?

VGG16 (Simonyan y Zisserman, 2014) es una red **plana**: 13 convoluciones 3×3 en cinco bloques con MaxPooling, seguidas de tres capas densas. Cada capa recibe únicamente la salida de la anterior.

![VGG16 frente a ResNet50 a la misma escala](figuras/vgg16_vs_resnet50.png)

*Figura 4. VGG16 y ResNet50 dibujadas a la misma escala. Ambas reciben 224×224 y llegan a mapas de 7×7, pero ResNet50 es mucho más profunda.*

| Aspecto | VGG16 | ResNet50 | Qué cambia |
|---|---|---|---|
| Conexiones | En serie | Con atajos: $F(x) + x$ | Es **el cambio principal**. Evita la degradación y deja pasar el gradiente |
| Capas con pesos | 16 | 50 | Más del triple de profundidad |
| Bloque básico | Convoluciones 3×3 apiladas | Bottleneck 1×1 → 3×3 → 1×1 | La 1×1 reduce el costo de la 3×3 |
| BatchNormalization | No | Después de cada convolución | Entrenamiento más estable |
| Reducción de tamaño | MaxPooling después de cada bloque | Convolución con paso 2 (y un MaxPool al inicio) | La red aprende cómo reducir |
| Cabeza | Flatten (25 088) → Dense 4096 → Dense 4096 → 1000 | GAP (2048) → Dense 1000 | Desaparecen las densas gigantes |
| Parámetros | ≈ 138 millones | ≈ 25.6 millones | Unas 5 veces menos |
| FLOPs (224×224) | 15.3 mil millones | 3.8 mil millones | Unas 4 veces menos cómputo |
| Error en ImageNet (top-1 / top-5)* | 28.07 % / 9.33 % | 22.85 % / 6.71 % | Más precisa |

\* Validación de ImageNet con 10 recortes, según la Tabla 3 de He et al. (2016).

**Dónde están los parámetros.** En VGG16, las tres capas densas suman unos **124 millones** de sus 138 millones de parámetros. La primera densa, que conecta 25 088 valores con 4096 neuronas, tiene por sí sola unos 103 millones. ResNet50 reemplaza el Flatten por **Global Average Pooling**, que promedia cada uno de los 2048 mapas en un solo número. Así la capa densa final queda con solo 2 millones de parámetros, y casi todo el modelo se dedica a convoluciones.

**Implicaciones prácticas:**
- ResNet50 ocupa menos memoria y es más rápida que VGG16, a pesar de ser más profunda.
- Como extractor de características preentrenado, suele dar mejores resultados que VGG16.
- Para *fine-tuning* se descongela por etapas (`conv5_block...`), igual que con los bloques de VGG16.
- El preprocesamiento es el mismo (`preprocess_input` en modo *caffe*).

---

## 3. ¿Qué cambia respecto al bloque multirruta de clase?

El bloque `bloque_multirruta` del notebook de manzanas procesa la entrada por **cinco rutas en paralelo**:

| Ruta | Capas | Qué capta |
|---|---|---|
| r1 | Conv 1×1 | Información puntual (color) |
| r2 | Conv 1×1 → 3×3 | Textura local |
| r3 | Conv 1×1 → 3×3 → 3×3 | Contexto medio (equivale a 5×5) |
| r4 | Conv 3×3 con dilatación 2 | Contexto amplio con el mismo costo |
| r5 | AvgPool 3×3 → Conv 1×1 | Resumen suavizado de la vecindad |

Después **concatena** las cinco salidas, las proyecta con una Conv 1×1 y BatchNorm, **suma un atajo**, aplica ReLU y termina con atención **SE** (*Squeeze-and-Excitation*).

La parte de las rutas en paralelo viene de la familia **Inception** (GoogLeNet, Szegedy et al., 2015). La parte final viene directamente de **ResNet**:

```python
# Fragmento final de bloque_multirruta (notebook de manzanas)
atajo = x
if x.shape[-1] != canales_salida:                    # = opción B de ResNet
    atajo = layers.Conv2D(canales_salida, 1, padding='same', use_bias=False)(x)
    atajo = layers.BatchNormalization()(atajo)

salida = layers.Add(name=f'{nombre}_residual')([fusion, atajo])   # = F(x) + x
salida = layers.Activation('relu')(salida)
return se_block(salida)
```

![Bloque multirruta frente a bloque bottleneck](figuras/multirruta_vs_bottleneck.png)

*Figura 5. Los recuadros verdes marcan la parte que ambos bloques comparten: proyección 1×1 con BN, suma con el atajo y ReLU.*

| Aspecto | Bloque multirruta (clase) | Bottleneck (ResNet50) |
|---|---|---|
| Rutas | 5 en paralelo | 1 |
| Cómo combina dentro del bloque | **Concatena** las rutas | No hay nada que combinar |
| Conexión residual | Sí: `Add` con atajo (proyección 1×1 si cambian canales) | Sí: `Add` con atajo (proyección 1×1 si cambian canales o tamaño) |
| Escalas por bloque | Varias a la vez (1×1, 3×3, ≈5×5, dilatada, pooling) | Una (3×3). El campo receptivo crece al apilar bloques |
| Papel de la Conv 1×1 final | Fusionar las 5 rutas y ajustar canales para poder sumar | Expandir los canales ×4 para poder sumar |
| Atención | Bloque SE al final | No tiene |
| Estrategia | Red más **ancha**, con pocos bloques | Red más **profunda**, con 16 bloques sencillos |
| Pensado para | Lesiones de tamaños muy distintos en una red pequeña entrenada desde cero | Redes muy profundas entrenadas en ImageNet |

**En resumen:** el bloque de clase **ya es un bloque residual**. Usa la misma idea de ResNet (sumar la entrada a la salida y proyectar con 1×1 cuando no coinciden los canales), pero cambia lo que hay **dentro** de $F(x)$. En ResNet, $F(x)$ es una sola ruta bottleneck, y la red gana capacidad apilando muchos bloques. En el multirruta, $F(x)$ son cinco rutas de distinta escala concatenadas, y la red gana capacidad haciendo cada bloque más ancho. El bloque SE también se ha combinado con ResNet: en su artículo original, Hu et al. (2018) lo agregaron a ResNet50 (SE-ResNet-50) y mejoró su precisión.

---

## 4. Conclusión

- **Qué es ResNet50:** una CNN de 50 capas formada por 16 bloques bottleneck con conexiones residuales $y = F(x) + x$. Tiene unos 25.6 millones de parámetros y ganó ILSVRC 2015.
- **Qué cambia frente a VGG16:** se agregan atajos que resuelven el problema de degradación, se usa BatchNormalization en cada convolución, se reduce el tamaño con convoluciones de paso 2 y las densas gigantes se reemplazan por Global Average Pooling. El resultado es una red tres veces más profunda, cinco veces más ligera y más precisa.
- **Qué cambia frente al bloque multirruta:** los dos son bloques residuales. ResNet apuesta por la profundidad, con una sola ruta que se suma al atajo. El multirruta apuesta por la anchura, con cinco rutas de distinta escala que se concatenan antes de sumar el atajo, y además agrega atención SE.

---

## Referencias

1. He, K., Zhang, X., Ren, S., y Sun, J. (2016). Deep residual learning for image recognition. *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 770–778. arXiv:1512.03385.
2. Simonyan, K., y Zisserman, A. (2015). Very deep convolutional networks for large-scale image recognition. *International Conference on Learning Representations (ICLR)*. arXiv:1409.1556.
3. Szegedy, C., Liu, W., Jia, Y., et al. (2015). Going deeper with convolutions. *CVPR*, 1–9.
4. Ioffe, S., y Szegedy, C. (2015). Batch normalization: Accelerating deep network training by reducing internal covariate shift. *International Conference on Machine Learning (ICML)*, 448–456.
5. Hu, J., Shen, L., y Sun, G. (2018). Squeeze-and-excitation networks. *CVPR*, 7132–7141.
6. Keras. *ResNet and ResNetV2*. Documentación de `keras.applications`. https://keras.io/api/applications/resnet/

*Las figuras se hicieron con TikZ y las piezas 3D de PlotNeuralNet (H. Iqbal, licencia MIT).*
