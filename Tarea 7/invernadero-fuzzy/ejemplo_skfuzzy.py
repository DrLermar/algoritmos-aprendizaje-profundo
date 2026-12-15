"""
Ejemplo alternativo usando la librería scikit-fuzzy (pip install scikit-fuzzy).

Para mantenerlo corto, solo se modela la salida 'ventilador', que depende de
temperatura, humedad y hora. Se compara contra la implementación propia
de invernadero_fuzzy.py.
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

from invernadero_fuzzy import evalfis

# 1. Universos de discurso (variables lingüísticas)
temperatura = ctrl.Antecedent(np.linspace(0, 50, 501), "temperatura")
humedad = ctrl.Antecedent(np.linspace(0, 100, 501), "humedad")
hora = ctrl.Antecedent(np.linspace(0, 24, 241), "hora")
ventilador = ctrl.Consequent(np.linspace(0, 5, 101), "ventilador")  # centroide por defecto

# 2. Funciones de pertenencia (mismos parámetros que el .fis)
temperatura["Mfrio"] = fuzz.trapmf(temperatura.universe, [-11.3, -1.25, 2.71164021164021, 9.99])
temperatura["frio"] = fuzz.trimf(temperatura.universe, [6.01851851851852, 10, 16.9])
temperatura["normal"] = fuzz.trimf(temperatura.universe, [12.6322751322751, 18.6322751322751, 22.6322751322751])
temperatura["caliente"] = fuzz.trimf(temperatura.universe, [19.5, 23.6, 28.505291005291])
temperatura["Mcaliente"] = fuzz.trapmf(temperatura.universe, [25.5, 30.0925925925926, 50.1, 59.4])

humedad["poca"] = fuzz.trapmf(humedad.universe, [-36, -4, 24.2063492063492, 49.9])
humedad["normal"] = fuzz.trimf(humedad.universe, [25.3, 49.3386243386243, 73.9])
humedad["mucha"] = fuzz.trapmf(humedad.universe, [49.6, 75.2645502645503, 104, 136])

hora["manana"] = fuzz.trapmf(hora.universe, [-8.64, -0.96, 4.15873015873016, 8.35])
hora["dia"] = fuzz.trimf(hora.universe, [5.62, 11.7, 17.4285714285714])
hora["noche"] = fuzz.trapmf(hora.universe, [15.4, 18.5714285714286, 25, 32.6])

ventilador["off"] = fuzz.trimf(ventilador.universe, [-2.2, 0.0463, 0.191798941798942])
ventilador["medio"] = fuzz.trimf(ventilador.universe, [2.35, 2.53306878306878, 2.72])
ventilador["on"] = fuzz.trimf(ventilador.universe, [4.80820105820106, 5, 7])

# 3. Reglas (las del .fis que afectan al ventilador).
#    En el .fis cada temperatura aparece 3 veces (una por hora) con la misma salida;
#    eso equivale a una sola regla con "cualquier hora".
cualquier_hora = hora["manana"] | hora["dia"] | hora["noche"]
reglas = [
    ctrl.Rule(humedad["poca"], ventilador["off"]),
    ctrl.Rule(humedad["normal"], ventilador["off"]),
    ctrl.Rule(humedad["mucha"], ventilador["on"]),
    ctrl.Rule(temperatura["Mfrio"] & cualquier_hora, ventilador["off"]),
    ctrl.Rule(temperatura["frio"] & cualquier_hora, ventilador["off"]),
    ctrl.Rule(temperatura["normal"] & cualquier_hora, ventilador["medio"]),
    ctrl.Rule(temperatura["caliente"] & cualquier_hora, ventilador["on"]),
    ctrl.Rule(temperatura["Mcaliente"] & cualquier_hora, ventilador["on"]),
]

# 4. Sistema de control y simulación
sistema = ctrl.ControlSystem(reglas)
sim = ctrl.ControlSystemSimulation(sistema)

if __name__ == "__main__":
    print(f"{'entrada':<22} {'scikit-fuzzy':>12} {'NumPy propio':>13}")
    for caso in [[24, 3800, 80, 12], [18, 5800, 50, 12], [35, 9000, 30, 14]]:
        sim.input["temperatura"] = caso[0]
        sim.input["humedad"] = caso[2]
        sim.input["hora"] = caso[3]
        sim.compute()
        print(f"{str(caso):<22} {sim.output['ventilador']:>12.4f} {evalfis(caso)['ventilador']:>13.4f}")

    ventilador.view(sim=sim)  # gráfica de la salida agregada
