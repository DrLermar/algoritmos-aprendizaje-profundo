# Bitácora de Algoritmos de Aprendizaje Profundo

Guía de aprendizaje del curso *Algoritmos de Aprendizaje Profundo* (Posgrado en Ingeniería Agrícola y Uso Integral del Agua, Universidad Autónoma Chapingo, agosto–diciembre de 2026). Reúne las 24 clases, las 10 tareas y el trabajo final, con enlaces a Google Colab para cada código. Cada tarea está desarrollada dentro del capítulo de su tema (planteamiento, procedimiento, resultados y conclusión); las Tareas 9 y 10 tienen además su texto completo en un apéndice.

📄 **PDF:** [`Bitacora_Algoritmos_Aprendizaje_Profundo.pdf`](Bitacora_Algoritmos_Aprendizaje_Profundo.pdf)

## Contenido

| Parte | Capítulos |
|---|---|
| I. Fundamentos | 1. IA, aprendizaje automático y profundo · 2. El perceptrón (Tarea 1) · 3. Aprendizaje supervisado *off-line* · 4. Perceptrón multicapa y retropropagación (Tarea 2) |
| II. Hardware y control inteligente | 5. Redes neuronales en hardware analógico (Tareas 3 y 4) · 6. Controladores neuronales para sistemas binarios (Tarea 5) · 7. Lógica difusa y control difuso (Tareas 6 y 7) · 8. Control neuronal de un invernadero (Tarea 8) |
| III. Visión por computadora y CNN | 9. La imagen digital · 10. Redes convolucionales · 11. Regularización, optimizadores y métricas (Tarea 9) · 12. Transferencia y ajuste fino · 13. ResNet, EfficientNet y la red multirruta (Tarea 10) |
| IV. Investigación | 14. Diseño de experimentos y artículo científico · 15. Trabajo final: enfermedades del aguacate |
| Apéndices | A. Índice de códigos · B. Recetario de Keras · C. Tarea 9 completa · D. Tarea 10 completa · E. Glosario |

## Compilar

```bash
pdflatex main.tex
pdflatex main.tex      # segunda pasada para el índice y las referencias cruzadas
```

Requiere una distribución de LaTeX con `babel` en español, `tikz`, `pgfplots`, `circuitikz` y `tcolorbox` (incluidos en TeX Live completo, MiKTeX y Overleaf). Los capítulos están en `capitulos/` y las figuras tomadas de las tareas, en `figuras/` (los diagramas de la Tarea 10 se incluyen como PDF vectorial). Los demás diagramas están dibujados en TikZ dentro de cada capítulo.

Para agregar los logos a la portada, coloca `logo_uach.png` y `logo_iauia.png` en `figuras/` y quita el comentario de las dos líneas `\includegraphics` de `capitulos/00_portada.tex`.
