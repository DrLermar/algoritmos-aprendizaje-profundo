# Optimizadores en redes neuronales y aprendizaje profundo

## 1. ¿Qué es un optimizador?

Entrenar una red neuronal significa encontrar los valores de sus pesos $\theta$ (pesos y sesgos de todas las capas) que hacen mínima una **función de pérdida** $L(\theta)$, por ejemplo la entropía cruzada en clasificación de imágenes. Una red moderna tiene millones de parámetros, y la función de pérdida no es convexa, así que no hay una fórmula cerrada para el mínimo. El mínimo se busca de forma **iterativa**.

Un **optimizador** es el algoritmo que decide **cómo se actualizan los pesos en cada paso del entrenamiento** a partir del gradiente de la pérdida. El gradiente $\nabla_\theta L$ se calcula con *backpropagation* y dice hacia dónde crece la pérdida. El optimizador decide:

- **Dirección:** se mueve en contra del gradiente, pero puede suavizarlo con el historial (momento).
- **Tamaño del paso:** la tasa de aprendizaje $\eta$, que puede ser fija o adaptarse para cada peso.
- **Regularización:** por ejemplo, si aplica *weight decay* (reducir los pesos poco a poco).

La regla general de casi todos es:

$$\theta_{t} = \theta_{t-1} - \eta \cdot (\text{dirección calculada a partir de } g_t \text{ y del historial})$$

En Keras el optimizador se indica al compilar el modelo:

```python
import keras
opt = keras.optimizers.Adam(learning_rate=1e-3)
model.compile(optimizer=opt, loss="categorical_crossentropy", metrics=["accuracy"])
```

## 2. Importancia del optimizador

1. **Determina si la red aprende o no.** Con un optimizador o una tasa de aprendizaje mal elegidos, la pérdida puede divergir (explotar a `NaN`), oscilar o quedarse estancada.
2. **Velocidad de convergencia.** Los optimizadores con momento o con tasas adaptativas pueden necesitar muchas menos épocas, lo que ahorra horas de GPU.
3. **Calidad de la solución y generalización.** El optimizador influye en *a qué* mínimo se llega. Mínimos "planos" suelen generalizar mejor que los "afilados". Por ejemplo, en CNN para imágenes, SGD con momento suele generalizar un poco mejor que Adam (Wilson et al., 2017).
4. **Manejo de problemas típicos de la superficie de pérdida:** mesetas, puntos silla, barrancos (dimensiones con curvatura muy distinta), gradientes ruidosos por usar mini-lotes y gradientes dispersos.
5. **Uso de memoria.** Adam guarda dos números extra por cada peso (es decir, el triple de memoria que los pesos solos). Optimizadores como Adafactor o Lion reducen esa carga, lo cual importa en modelos grandes.
6. **Estabilidad en el ajuste fino (*fine-tuning*).** Al reentrenar un modelo preentrenado (VGG16, EfficientNet), un paso demasiado grande destruye lo aprendido en ImageNet.

## 3. Clasificaciones de los optimizadores

No existe una clasificación única. Las más usadas son las siguientes.

### 3.1 Por el orden de la información que usan

| Tipo | Qué usa | Ejemplos | Comentario |
|---|---|---|---|
| **Primer orden** | Solo el gradiente $\nabla L$ | SGD, Adam, RMSprop… | Son los que se usan en *deep learning*; todos los de Keras son de este tipo. |
| **Segundo orden** | Gradiente y la matriz Hessiana $\nabla^2 L$ (curvatura) o una aproximación | Newton, Gauss-Newton, L-BFGS, Shampoo | Convergen en menos pasos, pero la Hessiana de una red con $n$ parámetros mide $n \times n$: impráctico para millones de pesos. |

### 3.2 Por la cantidad de datos usada en cada paso

| Variante | Gradiente calculado con | Características |
|---|---|---|
| **Descenso de gradiente por lotes (*batch*)** | Todo el conjunto de entrenamiento | Gradiente exacto pero lento; no cabe en memoria con muchas imágenes. |
| **Estocástico (SGD puro)** | Un solo ejemplo | Muy ruidoso, pero barato por paso. |
| **Mini-lote (*mini-batch*)** | Un lote de $B$ ejemplos (p. ej. 32) | Lo que se usa en la práctica; en Keras es el `batch_size` de `fit()`. |

### 3.3 Por cómo manejan la tasa de aprendizaje

- **Tasa de aprendizaje global fija:** SGD, SGD con momento y Nesterov. El mismo $\eta$ para todos los pesos (puede variar con el tiempo mediante un *schedule*).
- **Tasa de aprendizaje adaptativa por parámetro:** Adagrad, RMSprop, Adadelta, Adam y derivados. Cada peso recibe un paso distinto según la historia de sus gradientes.

### 3.4 Por familias (la clasificación más práctica)

| Familia | Idea central | Optimizadores |
|---|---|---|
| **Descenso de gradiente clásico** | Moverse en contra del gradiente | SGD |
| **Basados en momento** | Acumular "velocidad" para atravesar barrancos y ruido | Momentum, Nesterov |
| **Adaptativos** | Dividir entre una medida del tamaño histórico del gradiente | Adagrad, RMSprop, Adadelta |
| **Familia Adam** (momento + adaptativo) | Combinar las dos ideas anteriores | Adam, AMSGrad, AdamW, Adamax, Nadam |
| **Para escala grande / memoria eficiente** | Lotes enormes o modelos gigantes | LAMB, Adafactor, Lion |
| **Basados en signo** | Usar solo el signo del momento | Lion |
| **Basados en ortogonalización de matrices** | Tratar cada capa como matriz, no como vector | Muon |
| **Aprendizaje en línea con datos dispersos** | Regularización L1 para obtener pesos exactamente cero | FTRL |

## 4. Reglas para elegir un optimizador

No hay un optimizador que sea el mejor en todos los problemas (teorema *no free lunch*). Estas son reglas prácticas respaldadas por la literatura y la experiencia de la comunidad:

| Caso de estudio | Recomendación | Por qué |
|---|---|---|
| **Primer prototipo / no sabes qué usar** | **Adam**, $\eta = 10^{-3}$ | Funciona razonablemente bien "de fábrica" en casi cualquier problema y es poco sensible a los hiperparámetros. |
| **Transfer learning y fine-tuning de CNN preentrenadas** (VGG16, ResNet, EfficientNet) | Fase 1 (base congelada): **Adam** $10^{-3}$. Fase 2 (descongelar): **Adam** o **SGD + momento** con $\eta$ entre $10^{-5}$ y $10^{-4}$ | Un paso pequeño evita destruir los pesos aprendidos en ImageNet. |
| **CNN entrenada desde cero para clasificar imágenes** (con suficientes datos y tiempo) | **SGD + momento 0.9** (o Nesterov) con *schedule* (escalonado, coseno) | Suele generalizar mejor que los adaptativos; es la receta de ResNet. Necesita más ajuste de $\eta$. |
| **Transformers, Vision Transformers, modelos de lenguaje** | **AdamW** con *warmup* y decaimiento coseno | Estándar de facto; el *weight decay* desacoplado regulariza mejor que L2 dentro de Adam. |
| **Quieres regularización por *weight decay* con un optimizador adaptativo** | **AdamW** en vez de Adam + L2 | En Adam la penalización L2 queda escalada por la tasa adaptativa y pierde efecto. |
| **Datos dispersos** (NLP con *embeddings*, sistemas de recomendación, texto con *bag-of-words*) | **Adagrad**, **FTRL**, o Adam | Dan pasos grandes a las características que aparecen poco. FTRL además genera modelos dispersos. |
| **Redes recurrentes (RNN, LSTM, GRU)** | **RMSprop** o **Adam** | Manejan bien gradientes con escalas muy variables; usar *gradient clipping* (`clipnorm`). |
| **Lotes muy grandes** (miles de ejemplos, muchas GPU) | **LAMB** | La escala por capa mantiene estable el entrenamiento cuando se sube mucho el *batch size*. |
| **Memoria de GPU limitada / modelos enormes** | **Adafactor** o **Lion** | Adafactor guarda momentos factorizados; Lion guarda solo un momento. |
| **Entrenamiento de LLM o Transformers grandes buscando eficiencia** | **Muon** (capas ocultas) + AdamW (resto) | Resultados recientes muestran convergencia más rápida por cómputo. |
| **El entrenamiento diverge (`NaN`) o es inestable** | Bajar $\eta$, usar `clipnorm`, cambiar a Adam/AdamW, o subir $\epsilon$ | Los adaptativos normalizan el tamaño del paso. |
| **Usas precisión mixta (`mixed_float16`)** | Cualquiera, envuelto por `LossScaleOptimizer` (Keras lo hace automáticamente en `fit`) | Evita que los gradientes pequeños se vuelvan cero en `float16`. |

**Reglas generales:**

1. **La tasa de aprendizaje importa más que el optimizador.** Antes de cambiar de optimizador, prueba varias $\eta$ (por ejemplo $10^{-2}, 10^{-3}, 10^{-4}$).
2. **Usa *schedules*** (`keras.optimizers.schedules.CosineDecay`, `ExponentialDecay`) o el callback `ReduceLROnPlateau`.
3. **Compara en igualdad de condiciones:** misma partición, misma semilla, mismo número de épocas y *early stopping* con el mismo criterio.
4. **Valores por defecto razonables:** momento $0.9$; $\beta_1 = 0.9$, $\beta_2 = 0.999$ en Adam; $\epsilon$ entre $10^{-8}$ y $10^{-7}$.
5. **Si la pérdida de entrenamiento baja pero la de validación sube**, el problema es sobreajuste (más datos, aumento de datos, *dropout*, *weight decay*), no del optimizador.

---

## 5. Optimizadores

**Notación usada en todas las ecuaciones**

| Símbolo | Significado |
|---|---|
| $\theta_t$ | Vector de parámetros (pesos y sesgos) después del paso $t$ |
| $t$ | Número de paso o iteración (un mini-lote procesado) |
| $L(\theta)$ | Función de pérdida |
| $g_t = \nabla_\theta L(\theta_{t-1})$ | Gradiente de la pérdida respecto a los parámetros, calculado en el mini-lote del paso $t$ |
| $\eta$ | Tasa de aprendizaje (`learning_rate` en Keras) |
| $\epsilon$ | Constante muy pequeña para no dividir entre cero (`epsilon`) |

Todas las operaciones entre vectores ($g_t^2$, $\sqrt{\cdot}$, divisiones, $\max$) se hacen **elemento por elemento**, es decir, cada peso por separado.

---

### 5.1 SGD (descenso de gradiente estocástico)

**Origen.** La idea del descenso de gradiente se remonta a Augustin-Louis Cauchy (1847). La versión estocástica proviene del método de aproximación estocástica de **Herbert Robbins y Sutton Monro (1951)**, que demostraron que se puede llegar al óptimo usando estimaciones ruidosas del gradiente. Se volvió el método estándar para redes neuronales con la popularización de *backpropagation* por **Rumelhart, Hinton y Williams (1986)**.

**Ecuación**

$$\theta_t = \theta_{t-1} - \eta\, g_t$$

**Símbolos**
- $\theta_{t-1}$, $\theta_t$: pesos antes y después del paso.
- $\eta$: tasa de aprendizaje; controla qué tan grande es el paso (en Keras, por defecto 0.01).
- $g_t$: gradiente del mini-lote actual; el signo menos indica que se avanza "cuesta abajo".

**Cuándo se usa.** Como base teórica, en problemas simples y convexos, y (casi siempre combinado con momento) para entrenar CNN desde cero. Sin momento converge lento y oscila en barrancos, por lo que hoy rara vez se usa "puro".

`keras.optimizers.SGD(learning_rate=0.01)`

---

### 5.2 SGD con Momentum

**Origen.** Propuesto por **Boris Polyak (1964)** como el método de la "bola pesada" (*heavy ball*): una bola que rueda colina abajo acumula inercia. Se aplicó a redes neuronales desde **Rumelhart, Hinton y Williams (1986)**.

**Ecuación**

$$v_t = \mu\, v_{t-1} - \eta\, g_t$$
$$\theta_t = \theta_{t-1} + v_t$$

**Símbolos**
- $v_t$: "velocidad", promedio con decaimiento exponencial de los pasos anteriores; empieza en $v_0 = 0$.
- $\mu$: coeficiente de momento (`momentum`, típicamente 0.9). Indica cuánta inercia se conserva del paso anterior.
- $\eta$, $g_t$, $\theta_t$: como en SGD.

**Cuándo se usa.** Cuando la superficie de pérdida tiene barrancos (mucha curvatura en una dirección y poca en otra): el momento amortigua las oscilaciones y acelera en la dirección consistente. Es la receta clásica para entrenar CNN de visión (AlexNet, VGG, ResNet) desde cero, junto con un *schedule* de $\eta$.

`keras.optimizers.SGD(learning_rate=0.01, momentum=0.9)`

---

### 5.3 Momentum de Nesterov (NAG, *Nesterov Accelerated Gradient*)

**Origen.** **Yurii Nesterov (1983)** lo propuso para optimización convexa, demostrando una tasa de convergencia óptima $O(1/t^2)$. **Sutskever, Martens, Dahl y Hinton (2013)** mostraron su utilidad para entrenar redes profundas.

**Ecuación** (forma que implementa Keras)

$$v_t = \mu\, v_{t-1} - \eta\, g_t$$
$$\theta_t = \theta_{t-1} + \mu\, v_t - \eta\, g_t$$

**Símbolos**
- $v_t$, $\mu$, $\eta$, $g_t$: como en Momentum.
- El término $\mu\, v_t$ es un paso "anticipado": se corrige con el gradiente como si se mirara un poco hacia adelante, en el punto donde la inercia va a llevar los pesos.

**Cuándo se usa.** Mismos casos que Momentum. Suele reaccionar más rápido cuando hay que "frenar" (cuando la velocidad acumulada se pasaría del mínimo) y converge algo mejor. Recomendable como opción por defecto si se usa SGD.

`keras.optimizers.SGD(learning_rate=0.01, momentum=0.9, nesterov=True)`

---

### 5.4 Adagrad (*Adaptive Gradient*)

**Origen.** **John Duchi, Elad Hazan y Yoram Singer (2011)**, *Journal of Machine Learning Research*. Fue el primer método popular con tasa de aprendizaje adaptativa por parámetro, pensado para aprendizaje en línea con datos dispersos. Google lo usó para entrenar *embeddings* de palabras a gran escala.

**Ecuación**

$$G_t = G_{t-1} + g_t^2$$
$$\theta_t = \theta_{t-1} - \frac{\eta}{\sqrt{G_t} + \epsilon}\, g_t$$

**Símbolos**
- $G_t$: acumulador con la **suma** de todos los gradientes al cuadrado desde el inicio, uno por cada peso (en Keras empieza en 0.1, `initial_accumulator_value`).
- $\frac{\eta}{\sqrt{G_t}+\epsilon}$: tasa de aprendizaje efectiva de cada peso. Los pesos con gradientes grandes o frecuentes dan pasos pequeños; los poco actualizados, pasos grandes.
- $\eta$, $\epsilon$, $g_t$: notación general.

**Cuándo se usa.** Con características dispersas: procesamiento de texto, *embeddings*, sistemas de recomendación, publicidad. Su desventaja es que $G_t$ solo crece, así que la tasa efectiva tiende a cero y el entrenamiento se detiene antes de tiempo en redes profundas. Por eso se crearon RMSprop y Adadelta.

`keras.optimizers.Adagrad(learning_rate=0.001)`

---

### 5.5 RMSprop (*Root Mean Square Propagation*)

**Origen.** Propuesto por **Geoffrey Hinton** (con Tijmen Tieleman) en la lección 6e de su curso de Coursera *Neural Networks for Machine Learning* (2012). Nunca se publicó como artículo formal y aun así se volvió uno de los optimizadores más usados.

**Ecuación**

$$E[g^2]_t = \rho\, E[g^2]_{t-1} + (1-\rho)\, g_t^2$$
$$\theta_t = \theta_{t-1} - \frac{\eta}{\sqrt{E[g^2]_t} + \epsilon}\, g_t$$

**Símbolos**
- $E[g^2]_t$: **promedio móvil exponencial** de los gradientes al cuadrado (en lugar de la suma de Adagrad), así que "olvida" la historia antigua.
- $\rho$: factor de decaimiento (`rho`, 0.9 en Keras); cuánto pesa la historia frente al gradiente actual.
- $\sqrt{E[g^2]_t}$: la raíz del promedio de los cuadrados (*RMS*), que da nombre al método.
- $\eta$, $\epsilon$, $g_t$: notación general.

**Cuándo se usa.** Redes recurrentes (RNN, LSTM), aprendizaje por refuerzo (fue el optimizador del DQN de DeepMind) y problemas donde los gradientes cambian mucho de escala con el tiempo (objetivos no estacionarios). Keras también permite agregarle momento (`momentum`).

`keras.optimizers.RMSprop(learning_rate=0.001, rho=0.9)`

---

### 5.6 Adadelta

**Origen.** **Matthew Zeiler (2012)**, *ADADELTA: An Adaptive Learning Rate Method* (arXiv), durante su doctorado en NYU y una pasantía en Google. Corrige el problema de Adagrad de que la tasa se desvanece, y busca eliminar la necesidad de elegir $\eta$.

**Ecuación**

$$E[g^2]_t = \rho\, E[g^2]_{t-1} + (1-\rho)\, g_t^2$$
$$\Delta\theta_t = -\frac{\sqrt{E[\Delta\theta^2]_{t-1} + \epsilon}}{\sqrt{E[g^2]_t + \epsilon}}\; g_t$$
$$E[\Delta\theta^2]_t = \rho\, E[\Delta\theta^2]_{t-1} + (1-\rho)\, \Delta\theta_t^2$$
$$\theta_t = \theta_{t-1} + \eta\,\Delta\theta_t$$

**Símbolos**
- $E[g^2]_t$: promedio móvil de los gradientes al cuadrado (igual que en RMSprop).
- $E[\Delta\theta^2]_t$: promedio móvil de los **cambios de los pesos** al cuadrado.
- $\Delta\theta_t$: cambio aplicado a los pesos en el paso $t$. El cociente de las dos raíces RMS sustituye a la tasa de aprendizaje y hace que las unidades del paso coincidan con las de los pesos.
- $\rho$: factor de decaimiento (`rho`, 0.95 en Keras).
- $\eta$: en el artículo original vale 1 (no hay tasa de aprendizaje). Keras lo conserva como multiplicador (`learning_rate`, 0.001 por defecto), por lo que con Keras conviene subirlo (p. ej. a 1.0).

**Cuándo se usa.** Cuando se quiere evitar ajustar la tasa de aprendizaje, o en problemas donde Adagrad se detiene demasiado pronto. Hoy se usa poco porque Adam suele converger mejor, pero es un paso histórico importante.

`keras.optimizers.Adadelta(learning_rate=1.0, rho=0.95)`

---

### 5.7 Adam (*Adaptive Moment Estimation*) y AMSGrad

**Origen.** **Diederik P. Kingma (Universidad de Ámsterdam) y Jimmy Lei Ba (Universidad de Toronto)**, publicado en arXiv en 2014 y presentado en **ICLR 2015**. Combina la idea del momento con la de RMSprop. Es uno de los artículos más citados de la historia del aprendizaje automático. La variante **AMSGrad** es de **Reddi, Kale y Kumar (ICLR 2018)**, quienes mostraron casos en los que Adam no converge y propusieron la corrección.

**Ecuación**

$$m_t = \beta_1\, m_{t-1} + (1-\beta_1)\, g_t$$
$$v_t = \beta_2\, v_{t-1} + (1-\beta_2)\, g_t^2$$
$$\hat m_t = \frac{m_t}{1-\beta_1^{\,t}} \qquad \hat v_t = \frac{v_t}{1-\beta_2^{\,t}}$$
$$\theta_t = \theta_{t-1} - \eta\, \frac{\hat m_t}{\sqrt{\hat v_t} + \epsilon}$$

AMSGrad sustituye $\hat v_t$ por su máximo histórico: $\hat v_t^{\max} = \max(\hat v_{t-1}^{\max}, \hat v_t)$.

**Símbolos**
- $m_t$: **primer momento**, promedio móvil de los gradientes (equivale al momento; indica la dirección).
- $v_t$: **segundo momento**, promedio móvil de los gradientes al cuadrado (como RMSprop; indica la escala).
- $\beta_1$: decaimiento del primer momento (`beta_1`, 0.9).
- $\beta_2$: decaimiento del segundo momento (`beta_2`, 0.999).
- $\hat m_t$, $\hat v_t$: momentos con **corrección de sesgo**. Como $m_0 = v_0 = 0$, los primeros promedios quedan sesgados hacia cero; dividir entre $1-\beta^t$ lo corrige. $\beta^t$ es $\beta$ elevado a la potencia $t$.
- $\eta$: tasa de aprendizaje (0.001); $\epsilon$: $10^{-7}$ en Keras.

**Cuándo se usa.** Es el optimizador por defecto en la mayoría de los proyectos: prototipos, *transfer learning*, GAN, autoencoders, RNN, clasificación de imágenes con modelos preentrenados. Converge rápido y tolera bien los hiperparámetros por defecto. En CNN entrenadas desde cero a veces generaliza un poco peor que SGD con momento.

`keras.optimizers.Adam(learning_rate=0.001, beta_1=0.9, beta_2=0.999, amsgrad=False)`

---

### 5.8 AdamW (Adam con *weight decay* desacoplado)

**Origen.** **Ilya Loshchilov y Frank Hutter (Universidad de Friburgo)**, *Decoupled Weight Decay Regularization*, arXiv 2017 y **ICLR 2019**. Mostraron que en Adam la regularización L2 no equivale al *weight decay*, porque queda dividida entre $\sqrt{\hat v_t}$. La solución es aplicar el decaimiento directo sobre los pesos.

**Ecuación**

$$m_t,\ v_t,\ \hat m_t,\ \hat v_t \quad \text{igual que en Adam}$$
$$\theta_t = \theta_{t-1} - \eta\left(\frac{\hat m_t}{\sqrt{\hat v_t} + \epsilon} + \lambda\, \theta_{t-1}\right)$$

**Símbolos**
- $\lambda$: coeficiente de *weight decay* (`weight_decay`, 0.004 en Keras). En cada paso reduce los pesos una fracción proporcional a su tamaño, lo que regulariza y evita pesos muy grandes.
- $\lambda\,\theta_{t-1}$: término de decaimiento, **separado** (desacoplado) del paso adaptativo.
- Resto de símbolos: como en Adam.

**Cuándo se usa.** Es el estándar para Transformers, Vision Transformers (ViT), BERT, GPT y modelos de lenguaje, normalmente con *warmup* y decaimiento coseno. También es buena opción en CNN cuando se quiere regularización con un optimizador adaptativo.

`keras.optimizers.AdamW(learning_rate=0.001, weight_decay=0.004)`

---

### 5.9 Adamax

**Origen.** Propuesto en el **mismo artículo de Adam (Kingma y Ba, 2015)**, en la sección de extensiones. Generaliza el segundo momento de la norma $L^2$ a la norma $L^p$ y toma el límite $p \to \infty$, que es la norma infinito (el máximo).

**Ecuación**

$$m_t = \beta_1\, m_{t-1} + (1-\beta_1)\, g_t$$
$$u_t = \max(\beta_2\, u_{t-1},\ |g_t|)$$
$$\theta_t = \theta_{t-1} - \frac{\eta}{1-\beta_1^{\,t}}\; \frac{m_t}{u_t + \epsilon}$$

**Símbolos**
- $m_t$, $\beta_1$: primer momento, igual que en Adam.
- $u_t$: norma infinito ponderada: el **máximo** entre el valor anterior con decaimiento y el valor absoluto del gradiente actual. No necesita corrección de sesgo.
- $\beta_2$: decaimiento de $u_t$ (0.999).
- $\frac{\eta}{1-\beta_1^t}$: tasa de aprendizaje con la corrección de sesgo del primer momento.

**Cuándo se usa.** Cuando hay gradientes con valores atípicos o muy ruidosos, ya que el máximo es más estable que el promedio de cuadrados. También en modelos con *embeddings* y datos dispersos. En la práctica se usa menos que Adam.

`keras.optimizers.Adamax(learning_rate=0.001, beta_1=0.9, beta_2=0.999)`

---

### 5.10 Nadam (*Nesterov-accelerated Adam*)

**Origen.** **Timothy Dozat (Universidad de Stanford)**, *Incorporating Nesterov Momentum into Adam*, ICLR 2016 (workshop). Sustituye el momento clásico de Adam por el momento de Nesterov.

**Ecuación**

$$m_t,\ v_t,\ \hat m_t,\ \hat v_t \quad \text{igual que en Adam}$$
$$\theta_t = \theta_{t-1} - \frac{\eta}{\sqrt{\hat v_t} + \epsilon}\left(\beta_1\, \hat m_t + \frac{(1-\beta_1)\, g_t}{1-\beta_1^{\,t}}\right)$$

**Símbolos**
- $\beta_1 \hat m_t$: parte "anticipada" del momento (la idea de Nesterov: usar ya el momento del siguiente paso).
- $\frac{(1-\beta_1) g_t}{1-\beta_1^t}$: contribución del gradiente actual con corrección de sesgo.
- Resto de símbolos: como en Adam. (Keras usa además un calendario de momento $\mu_t$ que varía ligeramente con $t$; la ecuación de arriba es la forma simplificada.)

**Cuándo se usa.** Los mismos casos que Adam; a veces converge un poco más rápido, sobre todo en RNN y en problemas con superficies de pérdida suaves. Es una buena alternativa para comparar con Adam en experimentos.

`keras.optimizers.Nadam(learning_rate=0.001, beta_1=0.9, beta_2=0.999)`

---

### 5.11 FTRL (*Follow The Regularized Leader*)

**Origen.** Viene de la teoría de aprendizaje en línea. La versión práctica (FTRL-Proximal) es de **H. Brendan McMahan y colaboradores en Google**, *Ad Click Prediction: a View from the Trenches*, KDD 2013. Se usó para predecir clics en anuncios con miles de millones de características.

**Ecuación** (para cada peso por separado)

$$n_t = n_{t-1} + g_t^2$$
$$\sigma_t = \frac{\sqrt{n_t} - \sqrt{n_{t-1}}}{\eta}$$
$$z_t = z_{t-1} + g_t - \sigma_t\, \theta_{t-1}$$
$$\theta_t = \begin{cases} 0 & \text{si } |z_t| \le \lambda_1 \\[4pt] -\dfrac{z_t - \operatorname{sign}(z_t)\,\lambda_1}{\dfrac{\beta + \sqrt{n_t}}{\eta} + 2\lambda_2} & \text{en otro caso} \end{cases}$$

**Símbolos**
- $n_t$: suma acumulada de gradientes al cuadrado (como en Adagrad).
- $\sigma_t$: cambio en la tasa de aprendizaje entre un paso y otro.
- $z_t$: acumulador de los gradientes corregidos; resume la historia del peso.
- $\lambda_1$: regularización L1 (`l1_regularization_strength`). Si $|z_t|$ no la supera, el peso se vuelve **exactamente cero**: así se obtienen modelos dispersos.
- $\lambda_2$: regularización L2 (`l2_regularization_strength`).
- $\beta$: constante de suavizado (`beta`).
- $\operatorname{sign}(z_t)$: signo de $z_t$ ($+1$ o $-1$).

**Cuándo se usa.** Modelos lineales o "anchos" con muchísimas características dispersas: predicción de clics (CTR), publicidad, recomendación (por ejemplo, la parte "wide" de los modelos *Wide & Deep*). Casi no se usa para CNN de imágenes.

`keras.optimizers.Ftrl(learning_rate=0.001, l1_regularization_strength=0.0, l2_regularization_strength=0.0)`

---

### 5.12 Lion (*EvoLved Sign Momentum*)

**Origen.** **Xiangning Chen y colaboradores (Google Brain / UCLA)**, *Symbolic Discovery of Optimization Algorithms*, NeurIPS 2023. Fue **descubierto mediante búsqueda automática de programas**: un algoritmo evolutivo exploró fórmulas de optimizadores y encontró esta regla sencilla.

**Ecuación**

$$c_t = \beta_1\, m_{t-1} + (1-\beta_1)\, g_t$$
$$\theta_t = \theta_{t-1} - \eta\left(\operatorname{sign}(c_t) + \lambda\, \theta_{t-1}\right)$$
$$m_t = \beta_2\, m_{t-1} + (1-\beta_2)\, g_t$$

**Símbolos**
- $c_t$: interpolación entre el momento anterior y el gradiente actual, usada solo para decidir la dirección.
- $\operatorname{sign}(c_t)$: función signo; cada peso se mueve exactamente $\pm\eta$, todos con la misma magnitud.
- $m_t$: momento que se guarda para el siguiente paso.
- $\beta_1$ (0.9) y $\beta_2$ (0.99): coeficientes de interpolación y de decaimiento del momento.
- $\lambda$: *weight decay* desacoplado (como en AdamW).

**Cuándo se usa.** Entrenamiento de modelos grandes (ViT, modelos de difusión, modelos de lenguaje) cuando se quiere ahorrar memoria: solo guarda un momento por peso, la mitad que Adam. Requiere una $\eta$ de 3 a 10 veces **menor** que AdamW y un $\lambda$ mayor. Funciona mejor con lotes grandes.

`keras.optimizers.Lion(learning_rate=1e-4, beta_1=0.9, beta_2=0.99)`

---

### 5.13 LAMB (*Layer-wise Adaptive Moments for Batch training*)

**Origen.** **Yang You y colaboradores (Google / UC Berkeley)**, *Large Batch Optimization for Deep Learning: Training BERT in 76 minutes*, ICLR 2020. Generaliza la idea de LARS (que el mismo autor propuso para CNN) al optimizador Adam, para entrenar con lotes de decenas de miles de ejemplos.

**Ecuación**

$$m_t,\ v_t,\ \hat m_t,\ \hat v_t \quad \text{igual que en Adam}$$
$$r_t = \frac{\hat m_t}{\sqrt{\hat v_t} + \epsilon} + \lambda\, \theta_{t-1}$$
$$\theta_t^{(l)} = \theta_{t-1}^{(l)} - \eta\, \frac{\phi\!\left(\|\theta_{t-1}^{(l)}\|\right)}{\|r_t^{(l)}\|}\; r_t^{(l)}$$

**Símbolos**
- $r_t$: paso de AdamW (dirección adaptativa más *weight decay* $\lambda$).
- $(l)$: indica que la operación se hace **por capa**: cada capa $l$ tiene su propio factor.
- $\|\cdot\|$: norma euclidiana (L2) de los pesos de la capa o de su paso.
- $\frac{\|\theta^{(l)}\|}{\|r^{(l)}\|}$: *trust ratio* (razón de confianza). Hace que el paso de cada capa sea proporcional al tamaño de sus pesos, así ninguna capa recibe un paso desproporcionado.
- $\phi$: función de escalado (normalmente la identidad o un recorte).

**Cuándo se usa.** Entrenamiento distribuido con lotes muy grandes (muchas GPU o TPU), como el preentrenamiento de BERT. En proyectos con una sola GPU y lotes de 16 a 64 imágenes no aporta ventaja.

`keras.optimizers.Lamb(learning_rate=0.001)`

---

### 5.14 Adafactor

**Origen.** **Noam Shazeer y Mitchell Stern (Google Brain)**, *Adafactor: Adaptive Learning Rates with Sublinear Memory Cost*, ICML 2018. Se diseñó para entrenar Transformers grandes (fue el optimizador de T5) sin la memoria que requiere Adam.

**Ecuación** (para una matriz de pesos $W \in \mathbb{R}^{n \times m}$)

$$R_t = \hat\beta_{2t}\, R_{t-1} + (1-\hat\beta_{2t})\,(G_t^2 + \epsilon_1)\, \mathbf{1}_m$$
$$C_t = \hat\beta_{2t}\, C_{t-1} + (1-\hat\beta_{2t})\, \mathbf{1}_n^\top (G_t^2 + \epsilon_1)$$
$$\hat V_t = \frac{R_t\, C_t}{\mathbf{1}_n^\top R_t} \qquad U_t = \frac{G_t}{\sqrt{\hat V_t}} \qquad \hat U_t = \frac{U_t}{\max\!\left(1,\ \mathrm{RMS}(U_t)/d\right)}$$
$$\alpha_t = \max\!\left(\epsilon_2,\ \mathrm{RMS}(W_{t-1})\right)\rho_t \qquad W_t = W_{t-1} - \alpha_t\, \hat U_t \qquad \hat\beta_{2t} = 1 - t^{-0.8}$$

**Símbolos**
- $G_t$: gradiente en forma de matriz ($n \times m$, igual que la capa).
- $R_t$ (vector de $n$) y $C_t$ (vector de $m$): promedios móviles por **fila** y por **columna** de $G_t^2$. Guardar $n + m$ números en vez de $n \cdot m$ es lo que ahorra memoria.
- $\mathbf{1}_m$, $\mathbf{1}_n$: vectores de unos (sirven para sumar por filas o columnas).
- $\hat V_t$: reconstrucción aproximada (factorizada, de rango 1) del segundo momento completo.
- $U_t$: paso normalizado; $\hat U_t$: paso con **recorte** si su RMS supera el umbral $d$ (`clip_threshold`, 1.0).
- $\mathrm{RMS}(x) = \sqrt{\tfrac{1}{N}\sum x_i^2}$: raíz cuadrática media.
- $\alpha_t$: tamaño de paso **relativo** a la escala de los pesos; $\rho_t$ es la tasa de aprendizaje base.
- $\hat\beta_{2t}$: decaimiento que aumenta con $t$ (`beta_2_decay = -0.8` en Keras).
- $\epsilon_1$ ($10^{-30}$) y $\epsilon_2$ ($10^{-3}$): constantes de estabilidad.

**Cuándo se usa.** Modelos muy grandes (Transformers, T5, modelos de traducción) cuando la memoria de la GPU o TPU es el límite. En CNN pequeñas el ahorro no es relevante.

`keras.optimizers.Adafactor(learning_rate=0.001)`

---

### 5.15 Muon (*MomentUm Orthogonalized by Newton-Schulz*)

**Origen.** Propuesto por **Keller Jordan y colaboradores en 2024**, publicado inicialmente en un blog, y demostrado en las competencias de velocidad de entrenamiento de NanoGPT y CIFAR-10. En 2025 **Moonshot AI** (*Muon is Scalable for LLM Training*) lo escaló a modelos de lenguaje grandes. Keras lo incorporó en sus versiones 3.x recientes.

**Ecuación** (para cada matriz de pesos 2D)

$$B_t = \mu\, B_{t-1} + G_t$$
$$O_t = \mathrm{NS}_k\!\left(G_t + \mu\, B_t\right) \approx U V^\top$$
$$W_t = W_{t-1} - \eta\,\left(s\, O_t + \lambda\, W_{t-1}\right)$$

Iteración de Newton-Schulz (se repite $k$ veces, partiendo de $X$ normalizada):

$$X \leftarrow a\,X + b\,(X X^\top)\,X + c\,(X X^\top)^2\,X$$

**Símbolos**
- $G_t$: gradiente de la capa en forma de matriz.
- $B_t$: momento acumulado; $\mu$: coeficiente de momento (`momentum`, 0.95). $G_t + \mu B_t$ es la versión Nesterov (`nesterov=True`).
- $\mathrm{NS}_k$: $k$ iteraciones de Newton-Schulz (`ns_steps`, 5). Aproximan la **ortogonalización** de la matriz: si $M = U \Sigma V^\top$ (descomposición SVD), el resultado se acerca a $U V^\top$, es decir, todos los valores singulares se vuelven $\approx 1$. Así el paso no queda dominado por unas pocas direcciones.
- $a = 3.4445$, $b = -4.775$, $c = 2.0315$: coeficientes del polinomio de Newton-Schulz (`muon_a`, `muon_b`, `muon_c`).
- $s$: factor de escala que depende de las dimensiones de la matriz (en Keras se controla con `rms_rate`).
- $\lambda$: *weight decay* (`weight_decay`).
- Las variables que no son matrices 2D (sesgos, *embeddings*, capa de salida, las indicadas en `exclude_layers`) se actualizan con **AdamW**.

**Cuándo se usa.** Entrenamiento de Transformers y modelos de lenguaje, y también CNN, cuando se busca convergencia más rápida por unidad de cómputo. Es muy reciente, así que conviene compararlo contra AdamW antes de adoptarlo.

`keras.optimizers.Muon(learning_rate=0.001, momentum=0.95, ns_steps=5)`

---

## 6. Tabla resumen

| Optimizador | Año | Autores | Familia | Memoria extra por peso | Uso típico |
|---|---|---|---|---|---|
| SGD | 1951 | Robbins y Monro | Clásico | 0 | Base teórica |
| Momentum | 1964 | Polyak | Momento | 1 | CNN desde cero |
| Nesterov | 1983 | Nesterov | Momento | 1 | CNN desde cero |
| Adagrad | 2011 | Duchi, Hazan, Singer | Adaptativo | 1 | Datos dispersos, NLP |
| RMSprop | 2012 | Hinton (Coursera) | Adaptativo | 1 | RNN, refuerzo |
| Adadelta | 2012 | Zeiler | Adaptativo | 2 | Sin ajuste de $\eta$ |
| Adam | 2014/15 | Kingma y Ba | Adam | 2 | Opción por defecto |
| AMSGrad | 2018 | Reddi, Kale, Kumar | Adam | 3 | Cuando Adam no converge |
| AdamW | 2017/19 | Loshchilov y Hutter | Adam | 2 | Transformers, ViT |
| Adamax | 2015 | Kingma y Ba | Adam | 2 | Gradientes ruidosos |
| Nadam | 2016 | Dozat | Adam | 2 | Alternativa a Adam |
| FTRL | 2013 | McMahan et al. | En línea | 2 | CTR, modelos lineales dispersos |
| Lion | 2023 | Chen et al. | Signo | 1 | Modelos grandes, poca memoria |
| LAMB | 2019/20 | You et al. | Escala grande | 2 | Lotes enormes (BERT) |
| Adafactor | 2018 | Shazeer y Stern | Memoria eficiente | ≈ 0 (factorizada) | Transformers gigantes (T5) |
| Muon | 2024 | Jordan et al. | Ortogonalización | 1 | LLM, convergencia rápida |

## 7. Referencias

- Robbins, H., y Monro, S. (1951). A stochastic approximation method. *The Annals of Mathematical Statistics*, 22(3), 400–407.
- Polyak, B. T. (1964). Some methods of speeding up the convergence of iteration methods. *USSR Computational Mathematics and Mathematical Physics*, 4(5), 1–17.
- Nesterov, Y. (1983). A method for solving the convex programming problem with convergence rate $O(1/k^2)$. *Doklady AN SSSR*, 269, 543–547.
- Rumelhart, D. E., Hinton, G. E., y Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323, 533–536.
- Duchi, J., Hazan, E., y Singer, Y. (2011). Adaptive subgradient methods for online learning and stochastic optimization. *JMLR*, 12, 2121–2159.
- Tieleman, T., y Hinton, G. (2012). Lecture 6.5 – RMSprop. *Coursera: Neural Networks for Machine Learning*.
- Zeiler, M. D. (2012). ADADELTA: An adaptive learning rate method. *arXiv:1212.5701*.
- McMahan, H. B., et al. (2013). Ad click prediction: a view from the trenches. *KDD 2013*.
- Sutskever, I., Martens, J., Dahl, G., y Hinton, G. (2013). On the importance of initialization and momentum in deep learning. *ICML 2013*.
- Kingma, D. P., y Ba, J. (2015). Adam: A method for stochastic optimization. *ICLR 2015* (arXiv:1412.6980).
- Dozat, T. (2016). Incorporating Nesterov momentum into Adam. *ICLR 2016 Workshop*.
- Wilson, A. C., et al. (2017). The marginal value of adaptive gradient methods in machine learning. *NeurIPS 2017*.
- Reddi, S. J., Kale, S., y Kumar, S. (2018). On the convergence of Adam and beyond. *ICLR 2018*.
- Shazeer, N., y Stern, M. (2018). Adafactor: Adaptive learning rates with sublinear memory cost. *ICML 2018*.
- Loshchilov, I., y Hutter, F. (2019). Decoupled weight decay regularization. *ICLR 2019*.
- You, Y., et al. (2020). Large batch optimization for deep learning: Training BERT in 76 minutes. *ICLR 2020*.
- Chen, X., et al. (2023). Symbolic discovery of optimization algorithms. *NeurIPS 2023*.
- Jordan, K., et al. (2024). Muon: An optimizer for hidden layers in neural networks. Blog técnico.
- Liu, J., et al. (Moonshot AI) (2025). Muon is scalable for LLM training. *arXiv:2502.16982*.
- Documentación de Keras 3: `keras.optimizers` (https://keras.io/api/optimizers/).
