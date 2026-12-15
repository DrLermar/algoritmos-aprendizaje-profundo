# Algoritmos de Aprendizaje Profundo

Actividades del curso **Algoritmos de Aprendizaje Profundo**, Posgrado en Ingeniería Agrícola y Uso Integral del Agua (IAUIA), Universidad Autónoma Chapingo. Agosto–diciembre de 2026.

- **Profesor:** Dr. Juan Carlos Olguín Rojas
- **Alumno:** David Lerma-Ramírez

## Bitácora del curso

La [**Bitácora de Algoritmos de Aprendizaje Profundo**](Guia%20de%20aprendizaje/Bitacora_Algoritmos_Aprendizaje_Profundo.pdf) reúne las 24 clases, las 10 tareas y el trabajo final en una guía para volver a estudiar la materia. Cada tarea está desarrollada en el capítulo de su tema, y cada código tiene un botón para abrirlo en Google Colab. Las fuentes en LaTeX están en [`Guia de aprendizaje/`](Guia%20de%20aprendizaje).

## Tareas

| Tarea | Tema | Carpeta | Colab | En la bitácora |
|:---:|---|---|:---:|:---:|
| 1 | Perceptrón que aprende la función NAND, calculado en Excel | [Tarea 1](Tarea%201) | — | Sec. 2.4 |
| 2 | Cálculo a mano de un perceptrón multicapa con retropropagación | [Tarea 2](Tarea%202) | — | Sec. 4.4 |
| 3 | Red neuronal XOR entrenada en Keras e implementada con amplificadores operacionales | [Tarea 3](Tarea%203) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/main/Tarea%203/Tarea3_Algoritmos_AP.ipynb) | Sec. 5.8 |
| 4 | Neurona NAND armada en protoboard, con video del circuito | [Tarea 4](Tarea%204) | — | Sec. 5.9 |
| 5 | Controlador neuronal de navegación de un robot agrícola (576 estados) | [Tarea 5](Tarea%205) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/main/Tarea%205/control_inteligente_navegacion.ipynb) | Sec. 6.5 |
| 6 | Controlador difuso de iluminación con MATLAB, Simulink y Arduino | [Tarea 6](Tarea%206) | — | Sec. 7.5 |
| 7 | Control difuso de un invernadero: de MATLAB a Python | [Tarea 7](Tarea%207/invernadero-fuzzy) | — | Sec. 7.6 |
| 8 | Control neuronal de un invernadero hidropónico | [Tarea 8](Tarea%208) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DrLermar/algoritmos-aprendizaje-profundo/blob/main/Tarea%208/red_invernadero.ipynb) | Sec. 8.3 |
| 9 | Optimizadores en redes neuronales y aprendizaje profundo | [Tarea 9](Tarea%209) | — | Sec. 11.3 y Apéndice C |
| 10 | Modelo residual ResNet50: qué cambia frente a VGG16 y la red multirruta | [Tarea 10](Tarea%2010) | — | Sec. 13.5 y Apéndice D |

## Trabajo final

**Clasificación de enfermedades del fruto de aguacate sin fuga de datos.** Compara la CNN de Campos-Ferreira y González-Camacho (2021) con VGG16, EfficientNetB0 y una arquitectura híbrida, usando una partición agrupada por fotografía. Los notebooks, los resultados y el reporte están en [`Trabajo final/`](Trabajo%20final); el reporte en PDF es [`Trabajo final/Reporte Final/main.pdf`](Trabajo%20final/Reporte%20Final/main.pdf). En la bitácora es el capítulo 15.

## Códigos vistos en clase

| Carpeta | Contenido |
|---|---|
| [`Codigos_de_clase/`](Codigos_de_clase) | Notebooks de las sesiones, nombrados por número de clase, con su botón de Colab |
| [`CIFAR/`](CIFAR) | Red convolucional para CIFAR-10 |
| [`Controles difusos/`](Controles%20difusos) | Control difuso en Python y el sistema `Invernadero2.fis` |
| [`Ejemplo de Visión por computadora/`](Ejemplo%20de%20Visi%C3%B3n%20por%20computadora) | Introducción a OpenCV |

Los notebooks guardan sus salidas, así que se pueden leer sin ejecutarlos. Algunos necesitan datos que no están en el repositorio (por ejemplo, `housing.csv` o los conjuntos de perros y gatos y de manzanas); en el README de `Codigos_de_clase/` se indica cuáles.
