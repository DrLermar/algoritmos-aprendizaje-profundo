# Controlador difuso de iluminación adaptativa con MATLAB, Simulink y Arduino

## 1. Resumen

Se diseñó e implementó un controlador de lógica difusa que ajusta el brillo de un LED según dos variables medidas con sensores: la **luz ambiente** (fotorresistencia LDR) y la **distancia a una persona** (sensor ultrasónico HC-SR04). El controlador se diseñó con el Fuzzy Logic Designer de MATLAB, se integró en un modelo de Simulink con el bloque *Fuzzy Logic Controller* y se ejecutó en un Arduino Uno mediante el Simulink Support Package for Arduino Hardware.

El sistema funciona como una lámpara de pasillo inteligente:

- Si está oscuro y hay alguien cerca, el LED brilla con intensidad alta.
- Si hay suficiente luz ambiente, el LED se mantiene bajo o apagado.
- Si no hay nadie cerca, el LED queda apagado o muy tenue para ahorrar energía.

El diseño se hizo primero con un sistema tipo **Mamdani**. Como el código generado excedía la memoria RAM del Arduino Uno, el sistema implementado en la placa es su equivalente tipo **Sugeno**.

## 2. Objetivo

Diseñar e implementar un controlador basado en lógica difusa en MATLAB/Simulink y Arduino que utilice al menos dos sensores para controlar un actuador, y validar su funcionamiento con pruebas experimentales.

## 3. Materiales

| Componente | Cantidad | Función |
|---|---|---|
| Arduino Uno (genérico, chip CH340) | 1 | Adquisición de datos y ejecución del controlador |
| Fotorresistencia (LDR) | 1 | Sensor de luz ambiente |
| Sensor ultrasónico HC-SR04 | 1 | Sensor de distancia |
| LED | 1 | Actuador (brillo controlado por PWM) |
| Resistencia de 10 kΩ | 1 | Divisor de voltaje con la LDR |
| Resistencia de 220 Ω | 1 | Limitación de corriente del LED |
| Protoboard y cables | — | Conexiones |
| MATLAB R2025a | — | Fuzzy Logic Toolbox, Simulink, Simulink Support Package for Arduino Hardware, MATLAB Support Package for Arduino Hardware |

## 4. Conexiones

| Componente | Conexión |
|---|---|
| LDR | Un extremo a 5V; el otro a A0 y, desde ese punto, una resistencia de 10 kΩ a GND |
| HC-SR04 | VCC → 5V, GND → GND, Trig → D7, Echo → D8 |
| LED | Ánodo (pata larga) → D6 (PWM); cátodo → resistencia de 220 Ω → GND |

Con la LDR conectada como divisor de voltaje, a mayor luz ambiente corresponde un mayor voltaje en A0. El HC-SR04 no requiere resistencias adicionales con el Arduino Uno, porque ambos trabajan a 5 V.

![Diagrama del circuito](figuras/12_circuito_tinkercad.png)

*Figura 1. Diagrama de conexiones.*

![Circuito real](figuras/13_circuito_real.jpeg)

*Figura 2. Circuito armado en protoboard.*

## 5. Integración de Arduino con MATLAB y Simulink

1. Se instalaron los paquetes **Simulink Support Package for Arduino Hardware** y **MATLAB Support Package for Arduino Hardware**, y se verificó que estuviera instalado **Fuzzy Logic Toolbox**.
2. Se configuró el hardware con `arduinosetup`: conexión USB, placa Uno, puerto COM y la librería *Ultrasonic*.
3. Se comprobó la comunicación desde MATLAB con el objeto `arduino` y, después, desde Simulink con un modelo de prueba que hace parpadear el LED del pin 13.

Durante la integración se presentaron y resolvieron estos problemas:

- **Conflicto con un paquete antiguo.** El comando `arduino(...)` devolvía *"Too many input arguments"*. Con `which arduino -all` se encontró una versión *legacy* del paquete de soporte que tenía prioridad sobre la oficial. Se quitó del path, se desinstaló el complemento *Legacy MATLAB and Simulink Support for Arduino* y se movió su carpeta fuera de `Documents\MATLAB`.
- **Modo de ejecución.** En el modo **Connected IO**, el bloque *Ultrasonic Sensor* siempre entregaba 0. Por eso, el modelo se ejecuta en **External mode** (*Monitor & Tune*): el modelo se compila y corre dentro del Arduino, y Simulink recibe los datos en tiempo real para mostrarlos en los Scopes y Displays.

## 6. Caracterización de los sensores

### 6.1 LDR

La lectura del pin A0 (0–1023) se convierte a porcentaje de luz con una ganancia de `100/1023`. Valores medidos:

| Condición | Luz medida (%) |
|---|---|
| LDR tapada con el dedo | 20–35 |
| Luz normal del cuarto | ≈ 69 |
| Lámpara del celular sobre la LDR | ≈ 80–88 |

### 6.2 Sensor ultrasónico

El bloque *Ultrasonic Sensor* entrega la distancia en **metros**. Cuando no hay un objeto dentro del rango, o el eco no regresa, entrega valores inválidos (0 o ≈ 22 m). Esas lecturas hacían que el controlador interpretara que una persona aparecía y desaparecía constantemente, así que fue necesario acondicionar la señal (sección 7).

## 7. Acondicionamiento de la señal de distancia

Se agregó un bloque **MATLAB Function** entre el sensor ultrasónico y el controlador. El bloque hace lo siguiente:

1. Convierte la distancia de metros a centímetros.
2. Acepta como válidas solo las lecturas entre 2 y 200 cm.
3. Si una lectura es inválida, **conserva la última lectura válida**.
4. Solo después de más de 5 lecturas inválidas seguidas (0.5 s con un periodo de muestreo de 0.1 s) asume que no hay nadie cerca y entrega 200 cm.

```matlab
function d_cm = limpiar_distancia(d_m)
persistent ultima fallas
if isempty(ultima)
    ultima = 200;
    fallas = 0;
end
d = d_m * 100;
if d >= 2 && d <= 200
    ultima = d;          % lectura válida
    fallas = 0;
else
    fallas = fallas + 1;
    if fallas > 5        % 0.5 s sin lecturas válidas = no hay nadie
        ultima = 200;
    end
end
d_cm = ultima;
end
```

Las variables `persistent` conservan su valor entre una ejecución del bloque y la siguiente. Eso permite recordar la última distancia válida y contar las fallas consecutivas.

## 8. Diseño del controlador difuso

### 8.1 Variables lingüísticas y funciones de membresía

Los rangos y las funciones de membresía se definieron a partir de las mediciones de la sección 6.

**Entrada 1: Luz (0–100 %)**

| Conjunto | Tipo | Parámetros |
|---|---|---|
| Oscura | Trapezoidal (trapmf) | [0 0 30 45] |
| Media | Triangular (trimf) | [35 55 75] |
| Brillante | Trapezoidal (trapmf) | [65 80 100 100] |

**Entrada 2: Distancia (0–200 cm)**

| Conjunto | Tipo | Parámetros |
|---|---|---|
| Cerca | Trapezoidal (trapmf) | [0 0 20 50] |
| Media | Triangular (trimf) | [30 75 120] |
| Lejos | Trapezoidal (trapmf) | [90 150 200 200] |

**Salida: Brillo PWM (0–255), diseño Mamdani**

| Conjunto | Tipo | Parámetros |
|---|---|---|
| Apagado | Trapezoidal (trapmf) | [0 0 10 50] |
| Bajo | Triangular (trimf) | [20 70 120] |
| Medio | Triangular (trimf) | [90 140 190] |
| Alto | Trapezoidal (trapmf) | [160 210 255 255] |

![Estructura del sistema difuso](figuras/01_estructura_fis.png)

*Figura 3. Estructura del sistema de inferencia difusa: 2 entradas, 1 salida y 9 reglas.*

![Funciones de membresía de la luz](figuras/02_mf_luz.png)

*Figura 4. Funciones de membresía de la entrada Luz.*

![Funciones de membresía de la distancia](figuras/03_mf_distancia.png)

*Figura 5. Funciones de membresía de la entrada Distancia.*

![Funciones de membresía del brillo](figuras/04_mf_brillo_mamdani.png)

*Figura 6. Funciones de membresía de la salida Brillo (diseño Mamdani).*

### 8.2 Base de reglas

Se definieron 9 reglas, una por cada combinación de las entradas:

| Luz \ Distancia | Cerca | Media | Lejos |
|---|---|---|---|
| **Oscura** | Alto | Medio | Bajo |
| **Media** | Medio | Bajo | Apagado |
| **Brillante** | Bajo* | Apagado | Apagado |

\* En el sistema implementado (Sugeno), la regla *Brillante y Cerca* se cambió de **Bajo** a **Apagado**. Con la lámpara encendida, el LED a bajo brillo no se distinguía, y no tiene sentido encender una lámpara cuando ya hay mucha luz.

Las reglas usan el operador AND (mínimo). La lista completa de reglas, tal como la exporta MATLAB, está en `figuras/reglas.txt`.

![Fuzzy Logic Designer](figuras/09_Fuzzy%20Logic%20Designer.png)

*Figura 7. Sistema difuso en el Fuzzy Logic Designer.*

![Inferencia de reglas](figuras/10_Rule%20Inference.png)

*Figura 8. Inferencia de reglas para un caso particular.*

### 8.3 Superficies de control

La superficie de control muestra la salida del controlador para todas las combinaciones de entrada. El brillo es máximo con poca luz y una persona cerca, y disminuye conforme aumenta la luz ambiente o la distancia. Los escalones planos se deben a las zonas planas de las funciones trapezoidales.

![Superficie de control Mamdani](figuras/05_superficie_mamdani.png)

*Figura 9. Superficie de control del diseño Mamdani.*

![Superficie de control Sugeno](figuras/06_superficie_sugeno.png)

*Figura 10. Superficie de control del sistema Sugeno implementado en el Arduino.*

## 9. Implementación en Simulink

El modelo `control_fuzzy.slx` tiene esta estructura:

```
Analog Input (A0) → Data Type Conversion (double) → Gain (100/1023) ──┐
                                                                      Mux → Fuzzy Logic Controller → PWM (pin 6)
Ultrasonic Sensor (Trig 7, Echo 8) → MATLAB Function (limpiar) ───────┘
```

| Parámetro | Valor |
|---|---|
| Placa | Arduino Uno |
| Puerto | COM8 |
| Solver | Fixed-step, paso de 0.1 s |
| Tiempo de simulación | inf |
| Modo de ejecución | External mode (*Monitor & Tune*) |
| Sistema difuso | `fis_luz_sugeno.fis` |

Las señales de luz, distancia y brillo se envían a un Scope de 3 entradas y a Displays para monitorearlas en tiempo real.

![Modelo de Simulink](figuras/07_modelo_simulink.png)

*Figura 11. Modelo de Simulink del controlador.*

## 10. Restricción de memoria y conversión a Sugeno

Al compilar el modelo con el sistema Mamdani, el código generado usaba el **83.4 % de la memoria de programa** y el **262.1 % de la memoria de datos (RAM)** del Arduino Uno, que solo tiene 2 KB de RAM. Para defuzzificar por centroide, el método Mamdani necesita guardar en memoria la forma discretizada de la salida (101 puntos), y eso no cabe en el Uno.

![Error de memoria](figuras/11_error_memoria_mamdani.png)

*Figura 12. Error de memoria al compilar el sistema Mamdani para el Arduino Uno.*

Por eso se convirtió el sistema a **Sugeno** con `convertToSugeno`. El sistema Sugeno conserva las mismas entradas, funciones de membresía y reglas. La diferencia es que cada conjunto de salida se representa con un valor constante (el centroide de la función Mamdani correspondiente), y la salida final se calcula como un promedio ponderado. Esto elimina los arreglos de discretización y permite que el controlador quepa en el Arduino Uno.

| Conjunto de salida | Valor constante (PWM) |
|---|---|
| Apagado | 0 (ajustado manualmente; el centroide original era ≈ 16.5) |
| Bajo | ≈ 70.0 |
| Medio | ≈ 140.0 |
| Alto | ≈ 219.2 |

Los valores exactos están en `figuras/salidas_sugeno.csv`. Al comparar las Figuras 9 y 10, se ve que la forma general de la superficie se conserva.

## 11. Resultados experimentales

### 11.1 Casos de prueba simulados

Salida de los dos sistemas para combinaciones representativas de las entradas (valores completos en `figuras/casos_prueba.csv`):

| Escenario | Luz (%) | Distancia (cm) | Brillo Mamdani | Brillo Sugeno |
|---|---|---|---|---|
| LDR tapada, persona cerca | 25 | 15 | 219.2 | 219.2 |
| LDR tapada, sin persona | 25 | 180 | 70.0 | 70.0 |
| Luz del cuarto, persona cerca | 69 | 15 | 106.9 | 74.1 |
| Luz del cuarto, sin persona | 69 | 180 | 21.5 | 0.0 |
| Lámpara, persona cerca | 85 | 15 | 70.0 | 0.0 |
| Lámpara, sin persona | 85 | 180 | 16.5 | 0.0 |
| Luz media, distancia media | 50 | 75 | 70.0 | 70.0 |

Las diferencias entre ambas columnas se deben a los dos ajustes hechos solo en el sistema Sugeno: el valor de *Apagado* igual a 0 y la regla *Brillante y Cerca → Apagado*.

### 11.2 Prueba con el hardware

Se registró una prueba de unos 90 s con el controlador corriendo en el Arduino, variando la luz sobre la LDR y la distancia de la mano al sensor ultrasónico.

![Prueba experimental](figuras/08_prueba_experimental.png)

*Figura 13. Señales de luz, distancia y brillo durante la prueba experimental.*

| Intervalo (s) | Luz (%) | Distancia (cm) | Brillo PWM | Interpretación |
|---|---|---|---|---|
| 0–11 | ≈ 68 | 200 (sin persona) | 0 | Luz suficiente y nadie cerca: LED apagado |
| 11–22 | ≈ 68 | ≈ 9 | ≈ 90 | Persona cerca con luz media-alta: brillo moderado |
| 22–28 | 53–67 (tapando la LDR) | ≈ 10 | ≈ 140 | Al bajar la luz, el brillo sube al nivel *Medio* |
| 28–32 | ≈ 40 | 200 (se retira la mano) | ≈ 35–40 | Oscuro y sin persona: brillo bajo |
| 32–47 | ≈ 40 | ≈ 7 | ≈ 190 | Oscuro y persona cerca: brillo máximo de la prueba |
| 47–55 | ≈ 68 | ≈ 7 | ≈ 80–110 | Se destapa la LDR: el brillo baja |
| 55–78 | ≈ 80 (lámpara) | 7–40 | 0 | Mucha luz ambiente: LED apagado aunque haya persona |
| 78–84 | 62–80 (variando) | ≈ 120 | 0–45 | Persona lejos y luz alta: LED casi apagado |
| 84–89 | ≈ 67 | ≈ 40 | ≈ 70 | Persona a distancia media con luz media: brillo bajo |

Los valores medidos coinciden con los que predice el sistema Sugeno para las mismas entradas. Por ejemplo, con Luz ≈ 68 % y Distancia ≈ 9 cm el sistema calcula ≈ 89, y con Luz ≈ 40 % y Distancia ≈ 7 cm calcula ≈ 185.

Hacia los 22–24 s se observan caídas breves del brillo. Coinciden con saltos momentáneos en la lectura de distancia, por movimientos de la mano o lecturas atípicas del sensor. El bloque de acondicionamiento filtra las lecturas fallidas (fuera de rango), pero no las lecturas válidas atípicas, como el pico aislado de ≈ 110 cm cerca de los 69 s.

## 12. Conclusiones

- El controlador difuso ajusta el brillo del LED de forma coherente con las reglas diseñadas: aumenta cuando hay poca luz y una persona cerca, y lo reduce o apaga cuando hay suficiente luz o no hay nadie.
- La lógica difusa permitió expresar el comportamiento deseado con reglas lingüísticas sencillas, sin necesidad de un modelo matemático del sistema.
- Caracterizar los sensores fue indispensable para definir los rangos de las funciones de membresía y para detectar las lecturas inválidas del sensor ultrasónico.
- El acondicionamiento de la señal de distancia (retención de la última lectura válida) redujo de forma notable las variaciones bruscas en la salida del controlador.
- La memoria limitada del Arduino Uno impidió implementar el sistema Mamdani. La conversión a Sugeno resolvió el problema y conservó prácticamente el mismo comportamiento.

## 13. Trabajo futuro

- Implementar el sistema Mamdani en una placa con más memoria, como el Arduino Mega 2560 (8 KB de RAM).
- Agregar un filtro de promedio móvil a la señal de la LDR para reducir el ruido.
- Aplicar una corrección gamma a la salida PWM para que los cambios de brillo se perciban de forma más lineal.
- Probar funciones de membresía gaussianas para obtener una superficie de control más suave.
- Desplegar el modelo en modo autónomo (*Build, Deploy & Start*) para que el sistema funcione sin computadora.
- Colocar el LED de manera que su luz no incida sobre la LDR, para evitar retroalimentación no deseada.

## 14. Archivos del proyecto

| Archivo | Contenido |
|---|---|
| `fis_luz.fis` | Sistema difuso Mamdani (diseño) |
| `fis_luz_sugeno.fis` | Sistema difuso Sugeno (implementado en el Arduino) |
| `control_fuzzy.slx` | Modelo de Simulink del controlador |
| `generar_figuras.m` | Script que genera las figuras y tablas del reporte |
| `figuras/` | Figuras, reglas (`reglas.txt`), casos de prueba (`casos_prueba.csv`) y salidas Sugeno (`salidas_sugeno.csv`) |
