# Control difuso de un invernadero: de MATLAB a Python

Este repositorio replica en **Python** el sistema de lógica difusa `Invernadero2.fis`, creado con el *Fuzzy Logic Toolbox* de MATLAB. El sistema decide cómo accionar cinco actuadores de un invernadero (ventilador, resistencias calefactoras, persianas, luces y humidificador) a partir de cuatro lecturas: temperatura, cantidad de luz, humedad y hora del día.

La implementación principal (`invernadero_fuzzy.py`) está escrita desde cero con NumPy para que se vea cada paso del razonamiento difuso y para reproducir el comportamiento de `evalfis` de MATLAB. Como referencia también se incluye un ejemplo con la librería **scikit-fuzzy**.

![Proceso de inferencia Mamdani](img/diagrama_mamdani.png)

---

## Contenido

1. [Estructura del repositorio](#estructura-del-repositorio)
2. [¿Qué es un sistema de lógica difusa?](#qué-es-un-sistema-de-lógica-difusa)
3. [El sistema difuso del invernadero](#el-sistema-difuso-del-invernadero)
4. [Cómo funciona la inferencia Mamdani paso a paso](#cómo-funciona-la-inferencia-mamdani-paso-a-paso)
5. [Cómo se implementa un sistema difuso en Python](#cómo-se-implementa-un-sistema-difuso-en-python)
6. [Resultados](#resultados)
7. [Alternativa con scikit-fuzzy](#alternativa-con-scikit-fuzzy)
8. [Observaciones sobre el diseño](#observaciones-sobre-el-diseño)
9. [Instalación y ejecución](#instalación-y-ejecución)

---

## Estructura del repositorio

```
├── Invernadero2.fis        # Sistema original de MATLAB
├── invernadero_fuzzy.py    # Réplica en Python (NumPy), implementación principal
├── ejemplo_skfuzzy.py      # Ejemplo alternativo con scikit-fuzzy
├── requirements.txt
├── img/                    # Gráficas usadas en este documento
└── README.md
```

---

## ¿Qué es un sistema de lógica difusa?

En la lógica clásica una afirmación es verdadera (1) o falsa (0): una temperatura de 21 °C es "caliente" o no lo es. La **lógica difusa** permite grados intermedios: 21 °C puede ser *normal* con grado 0.4 y *caliente* con grado 0.37 al mismo tiempo. Esto permite escribir el control en reglas parecidas al lenguaje humano, como:

> **SI** la temperatura es *caliente* **Y** es de *día* **ENTONCES** el ventilador está *encendido*.

Un sistema difuso tiene cuatro elementos:

| Elemento | Descripción |
|---|---|
| **Variables lingüísticas** | Entradas y salidas con un rango numérico (universo de discurso). |
| **Funciones de pertenencia (MF)** | Curvas que indican con qué grado μ ∈ [0, 1] un valor pertenece a un conjunto como *frío* o *caliente*. |
| **Base de reglas** | Reglas SI–ENTONCES que relacionan los conjuntos de entrada con los de salida. |
| **Motor de inferencia** | Combina las reglas y convierte el resultado difuso en un número concreto. |

Las dos funciones de pertenencia que usa este sistema son la **triangular** (`trimf`) y la **trapezoidal** (`trapmf`):

$$
\text{trimf}(x; a,b,c) = \max\left(\min\left(\frac{x-a}{b-a},\ \frac{c-x}{c-b}\right),\ 0\right)
$$

$$
\text{trapmf}(x; a,b,c,d) = \max\left(\min\left(\frac{x-a}{b-a},\ 1,\ \frac{d-x}{d-c}\right),\ 0\right)
$$

---

## El sistema difuso del invernadero

### Configuración general

| Parámetro | Valor |
|---|---|
| Tipo | Mamdani |
| Operador AND | `min` |
| Operador OR | `max` |
| Implicación | `min` |
| Agregación | `max` |
| Defuzzificación | `centroid` (centroide) |
| Entradas / salidas / reglas | 4 / 5 / 30 |

### Entradas

| Variable | Rango | Conjuntos difusos (tipo y parámetros) |
|---|---|---|
| **temperatura** (°C) | 0 – 50 | `Mfrio` trap [-11.3, -1.25, 2.71, 9.99] · `frio` tri [6.02, 10, 16.9] · `normal` tri [12.63, 18.63, 22.63] · `caliente` tri [19.5, 23.6, 28.51] · `Mcaliente` trap [25.5, 30.09, 50.1, 59.4] |
| **CantidiadLuz** (lux) | 0 – 12000 | `Mpoca` tri [0, 1410, 3000] · `poca` tri [2460, 3825, 5350] · `normal` tri [4560, 5825, 7220] · `mucha` trap [6620, 7890, 12016, 12900] |
| **Humedad** (%) | 0 – 100 | `poca` trap [-36, -4, 24.2, 49.9] · `normal` tri [25.3, 49.3, 73.9] · `mucha` trap [49.6, 75.3, 104, 136] |
| **hora** (h) | 0 – 24 | `mañana` trap [-8.64, -0.96, 4.16, 8.35] · `dia` tri [5.62, 11.7, 17.43] · `noche` trap [15.4, 18.57, 25, 32.6] |

![Funciones de pertenencia de las entradas](img/mf_entradas.png)

### Salidas

Las cinco salidas usan una escala de **0 a 5**, donde 0 es apagado o cerrado, 2.5 es la posición media y 5 es encendido o abierto.

| Variable | Conjuntos difusos |
|---|---|
| **ventilador** | `off` · `medio` · `on` |
| **resistencias** | `off` · `medio` · `on` |
| **percianas** | `cierra` · `medio` · `abre` |
| **luces** | `off` · `medio` · `on` |
| **humificador** | `off` · `on` |

![Funciones de pertenencia de las salidas](img/mf_salidas.png)

Las funciones de salida son triángulos muy angostos centrados en 0, 2.5 y 5. En la práctica funcionan casi como valores fijos ("singletons"), así que la salida final es aproximadamente un **promedio ponderado** de 0, 2.5 y 5 según la fuerza de cada regla activada.

### Base de reglas

Las 30 reglas se dividen en tres grupos independientes, cada uno controla actuadores distintos.

**Grupo 1: luz y hora → persianas / luces** (reglas 1–12)

| Luz \ Hora | mañana | día | noche |
|---|---|---|---|
| **Mpoca** | cierra / off | **abre / on** | cierra / off |
| **poca** | cierra / off | **abre / on** | cierra / off |
| **normal** | cierra / off | medio / off | cierra / off |
| **mucha** | cierra / off | cierra / off | cierra / off |

En resumen: si es de día y falta luz, se abren las persianas y se encienden las luces. Con luz normal las persianas quedan a la mitad, y con mucha luz o fuera del horario de día todo se cierra y se apaga.

**Grupo 2: humedad → ventilador / humidificador** (reglas 13–15)

| Humedad | Ventilador | Humidificador |
|---|---|---|
| poca | off | **on** |
| normal | off | off |
| mucha | **on** | off |

**Grupo 3: temperatura y hora → ventilador / resistencias** (reglas 16–30)

| Temperatura \ Hora | mañana | día | noche |
|---|---|---|---|
| **Mfrio** | off / **on** | off / **on** | off / **on** |
| **frio** | off / off | off / medio | off / off |
| **normal** | medio / off | medio / off | medio / off |
| **caliente** | **on** / off | **on** / off | **on** / off |
| **Mcaliente** | **on** / off | **on** / off | **on** / off |

*(cada celda indica ventilador / resistencias)*

---

## Cómo funciona la inferencia Mamdani paso a paso

Para ilustrarlo se usa la entrada **temperatura = 24 °C, luz = 3800 lux, humedad = 80 %, hora = 12 h**.

### 1. Fuzzificación

Cada valor de entrada se evalúa en todas sus funciones de pertenencia para obtener su grado μ:

![Ejemplo de fuzzificación](img/ejemplo_fuzzificacion.png)

| Entrada | Grados distintos de cero |
|---|---|
| temperatura = 24 | caliente = 0.918 |
| luz = 3800 | poca = 0.981 |
| humedad = 80 | mucha = 1.000 |
| hora = 12 | día = 0.948 |

### 2. Evaluación de reglas

La **fuerza de disparo** *w* de cada regla es el `min` de los grados de sus antecedentes, porque se usa el operador AND. Las condiciones marcadas con 0 en el `.fis` significan "no importa" y se ignoran. Con esta entrada se activan tres reglas:

| Regla | Condición | *w* | Consecuencia |
|---|---|---|---|
| R5 | luz *poca* Y hora *día* | min(0.981, 0.948) = **0.948** | persianas *abre*, luces *on* |
| R15 | humedad *mucha* | **1.000** | ventilador *on*, humidificador *off* |
| R26 | temperatura *caliente* Y hora *día* | min(0.918, 0.948) = **0.918** | ventilador *on*, resistencias *off* |

### 3. Implicación y agregación

Cada regla "recorta" la función de pertenencia de su salida a la altura *w* (implicación `min`). Después, para cada salida, se combinan todas las formas recortadas tomando el máximo punto a punto (agregación `max`).

### 4. Defuzzificación por centroide

La forma agregada se convierte en un número calculando su centro de gravedad sobre 101 puntos del rango de salida, igual que MATLAB:

$$
y^{*} = \frac{\sum_i x_i\,\mu_{agg}(x_i)}{\sum_i \mu_{agg}(x_i)}
$$

![Agregación y defuzzificación](img/ejemplo_agregacion.png)

**Resultado:** ventilador = 4.95 (encendido), resistencias = 0.04 (apagadas), persianas = 4.97 (abiertas), luces = 4.97 (encendidas), humidificador = 0.04 (apagado).

> Los valores "encendido" dan ≈ 4.95 y no 5 porque el triángulo `on` termina en 7, fuera del rango [0, 5]; solo queda dentro su mitad izquierda, cuyo centroide es un poco menor que 5. Por la misma razón, "apagado" da ≈ 0.04.

---

## Cómo se implementa un sistema difuso en Python

El archivo `invernadero_fuzzy.py` implementa cada etapa del proceso como una función.

### 1. Funciones de pertenencia

```python
def trimf(x, params):
    a, b, c = params
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    if a != b:                                  # flanco de subida
        idx = (a < x) & (x < b)
        y[idx] = (x[idx] - a) / (b - a)
    if b != c:                                  # flanco de bajada
        idx = (b < x) & (x < c)
        y[idx] = (c - x[idx]) / (c - b)
    y[x == b] = 1.0
    return y
```

`trapmf` sigue la misma idea con cuatro parámetros. Los casos `a == b` o `c == d` se manejan aparte para no dividir entre cero, igual que en MATLAB.

### 2. Definición del sistema

Las variables se guardan como diccionarios copiados directamente del `.fis`:

```python
INPUTS = [
    {
        "name": "temperatura",
        "range": (0, 50),
        "mfs": [
            ("Mfrio",    "trapmf", [-11.3, -1.25, 2.71164021164021, 9.99]),
            ("frio",     "trimf",  [6.01851851851852, 10, 16.9]),
            # ...
        ],
    },
    # CantidiadLuz, Humedad, hora ...
]
```

Las reglas conservan **el mismo formato numérico de MATLAB**, así que se pueden copiar casi sin cambios desde la sección `[Rules]` del `.fis`:

```python
# [antecedentes], [consecuentes], peso, conexión (1 = AND, 2 = OR)
RULES = [
    ([0, 1, 0, 1], [0, 0, 1, 1, 0], 1, 1),  # luz Mpoca Y mañana -> persianas cierra, luces off
    ([0, 1, 0, 2], [0, 0, 3, 3, 0], 1, 1),  # luz Mpoca Y día    -> persianas abre,   luces on
    # ...
]
```

### 3. Fuzzificación y fuerza de disparo

```python
def firing_strengths(degrees):
    strengths = []
    for antecedents, _, weight, connection in RULES:
        vals = []
        for i, idx in enumerate(antecedents):
            if idx == 0:
                continue                         # "no importa"
            mu = degrees[i][abs(idx) - 1]
            vals.append(1 - mu if idx < 0 else mu)   # índice negativo = NOT
        w = min(vals) if connection == 1 else max(vals)
        strengths.append(w * weight)
    return strengths
```

### 4. Implicación, agregación y defuzzificación

```python
x = np.linspace(lo, hi, 101)                     # 101 puntos, como evalfis
agg = np.zeros_like(x)
for r, (_, consequents, _, _) in enumerate(RULES):
    idx = consequents[o]
    if idx == 0 or w[r] == 0:
        continue
    mu = mf_eval(out["mfs"][idx - 1], x)
    agg = np.maximum(agg, np.minimum(w[r], mu))  # implicación min + agregación max

salida = (x * agg).sum() / agg.sum()             # centroide
```

Si ninguna regla afecta a una salida, se devuelve el punto medio de su rango, que es lo mismo que hace MATLAB.

### 5. Uso

```python
from invernadero_fuzzy import evalfis

evalfis([24, 3800, 80, 12])
# {'ventilador': 4.95, 'resistencias': 0.04, 'percianas': 4.97,
#  'luces': 4.97, 'humificador': 0.04}

# También se pueden obtener los pasos intermedios:
salidas, detalles = evalfis([24, 3800, 80, 12], return_details=True)
detalles["grados"]    # fuzzificación
detalles["disparo"]   # fuerza de cada una de las 30 reglas
detalles["agregado"]  # forma agregada de cada salida
```

### Equivalencias MATLAB ↔ Python

| MATLAB | Python (este repositorio) |
|---|---|
| `fis = readfis('Invernadero2')` | `INPUTS`, `OUTPUTS`, `RULES` |
| `evalfis(fis, [24 3800 80 12])` | `evalfis([24, 3800, 80, 12])` |
| `plotmf(fis, 'input', 1)` | `plot_mfs()` |
| `gensurf(fis, [1 3], 1)` | `plot_surface(0, 2, "ventilador")` |

---

## Resultados

### Casos de prueba

| Temp. | Luz | Hum. | Hora | Ventilador | Resistencias | Persianas | Luces | Humidificador |
|---|---|---|---|---|---|---|---|---|
| 5 | 1000 | 20 | 7 | 0.05 | **4.96** | 2.06 | 2.19 | **4.96** |
| 18 | 5800 | 50 | 12 | 1.48 | 0.04 | 2.47 | 0.03 | 0.04 |
| 24 | 3800 | 80 | 12 | **4.95** | 0.04 | **4.97** | **4.97** | 0.04 |
| 35 | 9000 | 30 | 14 | 2.18 | 0.04 | 0.04 | 0.04 | 3.69 |
| 12 | 500 | 60 | 21 | 1.91 | 0.04 | 0.05 | 0.04 | 0.05 |

### Superficies de control

Las superficies muestran cómo cambia una salida al variar dos entradas, con las otras dos fijas (equivalen a `gensurf` de MATLAB).

| | |
|---|---|
| ![Superficie ventilador](img/superficie_ventilador.png) | ![Superficie resistencias](img/superficie_resistencias.png) |
| ![Superficie persianas](img/superficie_percianas.png) | ![Superficie luces](img/superficie_luces.png) |

---

## Alternativa con scikit-fuzzy

[scikit-fuzzy](https://pythonhosted.org/scikit-fuzzy/) es la librería más usada para lógica difusa en Python. Permite definir el sistema con una sintaxis más declarativa. El archivo `ejemplo_skfuzzy.py` modela la salida **ventilador** de esta forma:

```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

temperatura = ctrl.Antecedent(np.linspace(0, 50, 501), "temperatura")
humedad     = ctrl.Antecedent(np.linspace(0, 100, 501), "humedad")
hora        = ctrl.Antecedent(np.linspace(0, 24, 241), "hora")
ventilador  = ctrl.Consequent(np.linspace(0, 5, 101), "ventilador")

temperatura["caliente"] = fuzz.trimf(temperatura.universe, [19.5, 23.6, 28.505])
humedad["mucha"]        = fuzz.trapmf(humedad.universe, [49.6, 75.26, 104, 136])
ventilador["on"]        = fuzz.trimf(ventilador.universe, [4.808, 5, 7])
# ... resto de conjuntos

cualquier_hora = hora["manana"] | hora["dia"] | hora["noche"]
reglas = [
    ctrl.Rule(humedad["mucha"], ventilador["on"]),
    ctrl.Rule(temperatura["caliente"] & cualquier_hora, ventilador["on"]),
    # ...
]

sim = ctrl.ControlSystemSimulation(ctrl.ControlSystem(reglas))
sim.input["temperatura"] = 24
sim.input["humedad"] = 80
sim.input["hora"] = 12
sim.compute()
print(sim.output["ventilador"])
```

Comparación de la salida *ventilador*:

| Entrada | scikit-fuzzy | NumPy (este repo) |
|---|---|---|
| [24, 3800, 80, 12] | 4.9350 | 4.9518 |
| [18, 5800, 50, 12] | 1.5995 | 1.4788 |
| [35, 9000, 30, 14] | 2.1796 | 2.1790 |

Las pequeñas diferencias se deben a la defuzzificación. scikit-fuzzy calcula el centroide integrando la forma agregada por segmentos lineales, mientras que `evalfis` de MATLAB, igual que la implementación de este repositorio, usa una suma discreta sobre 101 puntos. Con funciones de salida tan angostas como estas, esa diferencia se nota más. Por eso la versión con NumPy es la que debe coincidir con MATLAB.

| | Implementación propia (NumPy) | scikit-fuzzy |
|---|---|---|
| Dependencias | Solo NumPy | scikit-fuzzy, networkx |
| Fidelidad con MATLAB | Reproduce `evalfis` | Muy cercana, pero con otro cálculo del centroide |
| Reglas | Mismo formato numérico del `.fis` | Sintaxis declarativa (`&`, `\|`, `~`) |
| Uso didáctico | Se ve cada paso del algoritmo | El motor queda oculto |

---

## Observaciones sobre el diseño

- **El ventilador recibe reglas de dos grupos.** La humedad y la temperatura opinan sobre el ventilador por separado, y cuando se contradicen el centroide queda en medio. Por ejemplo, con 35 °C y 30 % de humedad la temperatura pide *on*, la humedad pide *off*, y el resultado es ≈ 2.2. Se ve claramente en la superficie del ventilador.
- **La hora solo cambia el resultado con temperatura *frio*.** Para las demás temperaturas las tres reglas (mañana, día, noche) tienen la misma salida, así que equivalen a una sola regla. Con *frio*, las resistencias quedan a la mitad de día pero **apagadas en la mañana y la noche**, que es justo cuando suele hacer más frío; conviene revisar si es intencional.
- **Las transiciones entre horarios dan valores intermedios.** A las 7 h la hora es en parte *mañana* y en parte *día*, así que las persianas quedan en ≈ 2.06 en lugar de abrir o cerrar del todo.
- **Funciones de salida tipo singleton.** Como los triángulos de salida son muy angostos, el sistema se comporta casi como un Sugeno de orden cero con salidas 0, 2.5 y 5.

---

## Instalación y ejecución

```bash
git clone https://github.com/DrLermar/algoritmos-aprendizaje-profundo.git
cd "algoritmos-aprendizaje-profundo/Tarea 7/invernadero-fuzzy"
pip install -r requirements.txt

python invernadero_fuzzy.py    # tabla de ejemplos + gráficas en img/
python ejemplo_skfuzzy.py      # comparación con scikit-fuzzy (opcional)
```

Para validar contra MATLAB:

```matlab
fis = readfis('Invernadero2');
evalfis(fis, [24 3800 80 12])
```

Los valores deben coincidir con los de `evalfis` en Python, salvo diferencias mínimas en los últimos decimales.
