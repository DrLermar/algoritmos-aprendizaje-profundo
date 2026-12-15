"""
Réplica en Python del sistema difuso 'Invernadero2.fis' (MATLAB Fuzzy Logic Toolbox).

Tipo: Mamdani
  AND = min, OR = max, Implicación = min, Agregación = max, Defuzzificación = centroide
Entradas : temperatura, CantidiadLuz, Humedad, hora
Salidas  : ventilador, resistencias, percianas, luces, humificador

Se implementa desde cero con NumPy para reproducir el comportamiento de evalfis
de MATLAB (101 puntos de muestreo por salida, reglas con antecedentes "don't care"
(0) y salidas sin consecuente (0)).

Uso:
    python invernadero_fuzzy.py              # ejemplos + gráficas
    from invernadero_fuzzy import evalfis
    evalfis([25, 6000, 40, 12])
"""

import os

import numpy as np

# ----------------------------------------------------------------------------
# Funciones de pertenencia (equivalentes a trimf y trapmf de MATLAB)
# ----------------------------------------------------------------------------

def trimf(x, params):
    a, b, c = params
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    # flanco de subida
    if a != b:
        idx = (a < x) & (x < b)
        y[idx] = (x[idx] - a) / (b - a)
    # flanco de bajada
    if b != c:
        idx = (b < x) & (x < c)
        y[idx] = (c - x[idx]) / (c - b)
    y[x == b] = 1.0
    return y


def trapmf(x, params):
    a, b, c, d = params
    x = np.asarray(x, dtype=float)
    y1 = np.zeros_like(x)
    y2 = np.zeros_like(x)
    # lado izquierdo
    y1[x >= b] = 1.0
    if a != b:
        idx = (a <= x) & (x < b)
        y1[idx] = (x[idx] - a) / (b - a)
    # lado derecho
    y2[x <= c] = 1.0
    if c != d:
        idx = (c < x) & (x <= d)
        y2[idx] = (d - x[idx]) / (d - c)
    return np.minimum(y1, y2)


MF_TYPES = {"trimf": trimf, "trapmf": trapmf}

# ----------------------------------------------------------------------------
# Definición del sistema (copiada del archivo .fis)
# ----------------------------------------------------------------------------

INPUTS = [
    {
        "name": "temperatura",
        "range": (0, 50),
        "mfs": [
            ("Mfrio",    "trapmf", [-11.3, -1.25, 2.71164021164021, 9.99]),
            ("frio",     "trimf",  [6.01851851851852, 10, 16.9]),
            ("normal",   "trimf",  [12.6322751322751, 18.6322751322751, 22.6322751322751]),
            ("caliente", "trimf",  [19.5, 23.6, 28.505291005291]),
            ("Mcaliente","trapmf", [25.5, 30.0925925925926, 50.1, 59.4]),
        ],
    },
    {
        "name": "CantidiadLuz",
        "range": (0, 12000),
        "mfs": [
            ("Mpoca",  "trimf",  [0, 1410, 3000]),
            ("poca",   "trimf",  [2460, 3825.39682539683, 5350]),
            ("normal", "trimf",  [4560, 5825.39682539683, 7220]),
            ("mucha",  "trapmf", [6620, 7890, 12015.873015873, 12900]),
        ],
    },
    {
        "name": "Humedad",
        "range": (0, 100),
        "mfs": [
            ("poca",   "trapmf", [-36, -4, 24.2063492063492, 49.9]),
            ("normal", "trimf",  [25.3, 49.3386243386243, 73.9]),
            ("mucha",  "trapmf", [49.6, 75.2645502645503, 104, 136]),
        ],
    },
    {
        "name": "hora",
        "range": (0, 24),
        "mfs": [
            ("mañana", "trapmf", [-8.64, -0.96, 4.15873015873016, 8.35]),
            ("dia",    "trimf",  [5.62, 11.7, 17.4285714285714]),
            ("noche",  "trapmf", [15.4, 18.5714285714286, 25, 32.6]),
        ],
    },
]

OUTPUTS = [
    {
        "name": "ventilador",
        "range": (0, 5),
        "mfs": [
            ("off",   "trimf", [-2.2, 0.0463, 0.191798941798942]),
            ("medio", "trimf", [2.35, 2.53306878306878, 2.72]),
            ("on",    "trimf", [4.80820105820106, 5, 7]),
        ],
    },
    {
        "name": "resistencias",
        "range": (0, 5),
        "mfs": [
            ("off",   "trimf", [-2, 0, 0.152116402116402]),
            ("medio", "trimf", [2.32, 2.5, 2.69179894179894]),
            ("on",    "trimf", [4.87433862433862, 5, 7]),
        ],
    },
    {
        "name": "percianas",
        "range": (0, 5),
        "mfs": [
            ("cierra", "trimf", [-2, 0, 0.152116402116402]),
            ("medio",  "trimf", [2.35, 2.48015873015873, 2.59]),
            ("abre",   "trimf", [4.86111111111111, 5, 7]),
        ],
    },
    {
        "name": "luces",
        "range": (0, 5),
        "mfs": [
            ("off",   "trimf", [-2, 0, 0.125661375661376]),
            ("medio", "trimf", [2.37, 2.5, 2.63888888888889]),
            ("on",    "trimf", [4.87433862433862, 5, 7]),
        ],
    },
    {
        "name": "humificador",
        "range": (0, 5),
        "mfs": [
            ("off", "trimf", [-2, 0, 0.1653]),
            ("on",  "trimf", [4.835, 5, 7]),
        ],
    },
]

# Formato idéntico al de MATLAB:
# [antecedentes (4 entradas)], [consecuentes (5 salidas)], peso, conexión (1=AND, 2=OR)
# 0 = "no importa" en antecedentes / "sin efecto" en consecuentes.
# Un índice negativo significaría NOT (no se usa aquí, pero está soportado).
RULES = [
    ([0, 1, 0, 1], [0, 0, 1, 1, 0], 1, 1),
    ([0, 1, 0, 2], [0, 0, 3, 3, 0], 1, 1),
    ([0, 1, 0, 3], [0, 0, 1, 1, 0], 1, 1),
    ([0, 2, 0, 1], [0, 0, 1, 1, 0], 1, 1),
    ([0, 2, 0, 2], [0, 0, 3, 3, 0], 1, 1),
    ([0, 2, 0, 3], [0, 0, 1, 1, 0], 1, 1),
    ([0, 3, 0, 1], [0, 0, 1, 1, 0], 1, 1),
    ([0, 3, 0, 2], [0, 0, 2, 1, 0], 1, 1),
    ([0, 3, 0, 3], [0, 0, 1, 1, 0], 1, 1),
    ([0, 4, 0, 1], [0, 0, 1, 1, 0], 1, 1),
    ([0, 4, 0, 2], [0, 0, 1, 1, 0], 1, 1),
    ([0, 4, 0, 3], [0, 0, 1, 1, 0], 1, 1),
    ([0, 0, 1, 0], [1, 0, 0, 0, 2], 1, 1),
    ([0, 0, 2, 0], [1, 0, 0, 0, 1], 1, 1),
    ([0, 0, 3, 0], [3, 0, 0, 0, 1], 1, 1),
    ([1, 0, 0, 1], [1, 3, 0, 0, 0], 1, 1),
    ([1, 0, 0, 2], [1, 3, 0, 0, 0], 1, 1),
    ([1, 0, 0, 3], [1, 3, 0, 0, 0], 1, 1),
    ([2, 0, 0, 1], [1, 1, 0, 0, 0], 1, 1),
    ([2, 0, 0, 2], [1, 2, 0, 0, 0], 1, 1),
    ([2, 0, 0, 3], [1, 1, 0, 0, 0], 1, 1),
    ([3, 0, 0, 1], [2, 1, 0, 0, 0], 1, 1),
    ([3, 0, 0, 2], [2, 1, 0, 0, 0], 1, 1),
    ([3, 0, 0, 3], [2, 1, 0, 0, 0], 1, 1),
    ([4, 0, 0, 1], [3, 1, 0, 0, 0], 1, 1),
    ([4, 0, 0, 2], [3, 1, 0, 0, 0], 1, 1),
    ([4, 0, 0, 3], [3, 1, 0, 0, 0], 1, 1),
    ([5, 0, 0, 1], [3, 1, 0, 0, 0], 1, 1),
    ([5, 0, 0, 2], [3, 1, 0, 0, 0], 1, 1),
    ([5, 0, 0, 3], [3, 1, 0, 0, 0], 1, 1),
]

N_POINTS = 101  # NumSamplePoints por defecto en evalfis de MATLAB

# ----------------------------------------------------------------------------
# Motor de inferencia Mamdani
# ----------------------------------------------------------------------------

def mf_eval(mf, x):
    _, kind, params = mf
    return MF_TYPES[kind](x, params)


def fuzzify(inputs):
    """Grado de pertenencia de cada entrada a cada uno de sus conjuntos."""
    degrees = []
    for value, var in zip(inputs, INPUTS):
        degrees.append([float(mf_eval(mf, np.array([value]))[0]) for mf in var["mfs"]])
    return degrees


def firing_strengths(degrees):
    """Fuerza de disparo de cada regla (AND=min, OR=max, con peso)."""
    strengths = []
    for antecedents, _, weight, connection in RULES:
        vals = []
        for i, idx in enumerate(antecedents):
            if idx == 0:
                continue  # "no importa"
            mu = degrees[i][abs(idx) - 1]
            vals.append(1 - mu if idx < 0 else mu)
        if not vals:
            w = 0.0
        elif connection == 1:
            w = min(vals)
        else:
            w = max(vals)
        strengths.append(w * weight)
    return strengths


def evalfis(inputs, return_details=False):
    """
    Evalúa el sistema para una entrada [temperatura, luz, humedad, hora].
    Devuelve un dict {nombre_salida: valor_defuzzificado}.
    """
    inputs = list(inputs)
    # MATLAB recorta las entradas al rango de cada variable
    inputs = [float(np.clip(v, *var["range"])) for v, var in zip(inputs, INPUTS)]

    degrees = fuzzify(inputs)
    w = firing_strengths(degrees)

    results = {}
    aggregated = {}
    for o, out in enumerate(OUTPUTS):
        lo, hi = out["range"]
        x = np.linspace(lo, hi, N_POINTS)
        agg = np.zeros_like(x)
        for r, (_, consequents, _, _) in enumerate(RULES):
            idx = consequents[o]
            if idx == 0 or w[r] == 0:
                continue
            mu = mf_eval(out["mfs"][abs(idx) - 1], x)
            if idx < 0:
                mu = 1 - mu
            agg = np.maximum(agg, np.minimum(w[r], mu))  # implicación min, agregación max
        area = agg.sum()
        # Si ninguna regla dispara, MATLAB devuelve el punto medio del rango
        results[out["name"]] = float((x * agg).sum() / area) if area > 0 else (lo + hi) / 2
        aggregated[out["name"]] = (x, agg)

    if return_details:
        return results, {"grados": degrees, "disparo": w, "agregado": aggregated}
    return results


# ----------------------------------------------------------------------------
# Gráficas (equivalente a plotmf / ruleview / gensurf)
# ----------------------------------------------------------------------------

def plot_mfs():
    import matplotlib.pyplot as plt
    vars_ = INPUTS + OUTPUTS
    fig, axes = plt.subplots(3, 3, figsize=(15, 10))
    for ax, var in zip(axes.flat, vars_):
        lo, hi = var["range"]
        x = np.linspace(lo, hi, 1000)
        for mf in var["mfs"]:
            ax.plot(x, mf_eval(mf, x), label=mf[0])
        ax.set_title(var["name"])
        ax.set_ylim(-0.05, 1.05)
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)
    plt.tight_layout()
    os.makedirs("img", exist_ok=True)
    plt.savefig("img/funciones_pertenencia.png", dpi=120)
    plt.show()


def plot_surface(in_x=0, in_y=2, output="ventilador", fixed=(25, 6000, 50, 12), n=30):
    """Superficie de control como gensurf de MATLAB."""
    import matplotlib.pyplot as plt
    xs = np.linspace(*INPUTS[in_x]["range"], n)
    ys = np.linspace(*INPUTS[in_y]["range"], n)
    X, Y = np.meshgrid(xs, ys)
    Z = np.zeros_like(X)
    base = list(fixed)
    for i in range(n):
        for j in range(n):
            v = base.copy()
            v[in_x], v[in_y] = X[i, j], Y[i, j]
            Z[i, j] = evalfis(v)[output]
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(projection="3d")
    ax.plot_surface(X, Y, Z, cmap="viridis")
    ax.set_xlabel(INPUTS[in_x]["name"])
    ax.set_ylabel(INPUTS[in_y]["name"])
    ax.set_zlabel(output)
    os.makedirs("img", exist_ok=True)
    plt.savefig(f"img/superficie_{output}.png", dpi=120)
    plt.show()


# ----------------------------------------------------------------------------
# Ejemplo de uso
# ----------------------------------------------------------------------------

if __name__ == "__main__":
    casos = [
        # temperatura, luz, humedad, hora
        [5,  1000, 20, 7],    # mañana fría, oscura y seca
        [18, 5800, 50, 12],   # mediodía normal
        [24, 3800, 80, 12],   # día caliente, poca luz, húmedo
        [35, 9000, 30, 14],   # día muy caliente y soleado
        [12, 500,  60, 21],   # noche fresca
    ]
    print(f"{'temp':>5} {'luz':>6} {'hum':>4} {'hora':>5} | "
          + " ".join(f"{o['name']:>12}" for o in OUTPUTS))
    print("-" * 95)
    for c in casos:
        r = evalfis(c)
        print(f"{c[0]:>5} {c[1]:>6} {c[2]:>4} {c[3]:>5} | "
              + " ".join(f"{r[o['name']]:>12.4f}" for o in OUTPUTS))

    try:
        plot_mfs()
        plot_surface(0, 2, "ventilador")
        plot_surface(0, 3, "resistencias")
        plot_surface(1, 3, "percianas")
    except ImportError:
        print("\nInstala matplotlib para ver las gráficas: pip install matplotlib")
