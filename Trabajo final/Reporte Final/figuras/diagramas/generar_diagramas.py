"""
generar_diagramas.py
Genera los diagramas de arquitectura del articulo en TikZ, con las piezas 3D de PlotNeuralNet
(carpeta layers/, licencia MIT: ver LICENSE_PlotNeuralNet).

Uso (dentro de esta carpeta):
    python generar_diagramas.py
    for f in vgg16 cnn_articulo efficientnet hibrido; do pdflatex $f.tex; done

Salida: vgg16.pdf, cnn_articulo.pdf, efficientnet.pdf, hibrido.pdf
En el articulo:  \\includegraphics[width=\\linewidth]{diagramas/vgg16.pdf}
"""

CABECERA = r"""\documentclass[border=12pt, tikz]{standalone}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{import}
\subimport{layers/}{init}
\usetikzlibrary{positioning,3d,calc}

% Colores
\def\ConvColor{rgb:yellow,5;red,2.5;white,5}
\def\ConvReluColor{rgb:yellow,5;red,5;white,5}
\def\TrainColor{rgb:blue,2;green,3;white,5}
\def\TrainReluColor{rgb:blue,3;green,4;white,2}
\def\PoolColor{rgb:red,1;black,0.3}
\def\FcColor{rgb:blue,5;red,2.5;white,5}
\def\SoftmaxColor{rgb:magenta,5;black,7}
\def\VecColor{rgb:blue,2;black,1;white,4}

\begin{document}
\begin{tikzpicture}
\tikzstyle{connection}=[ultra thick,every node/.style={sloped,allow upside down},draw=\edgecolor,opacity=0.7]
\tikzstyle{rama}=[ultra thick,draw=\edgecolor,opacity=0.7,-{Stealth[length=4mm]}]
\tikzstyle{etq}=[anchor=north, font=\Large\bfseries, align=center, text width=3.6cm]
\tikzstyle{nota}=[anchor=west, font=\Large\itshape]
"""
PIE = r"""
\end{tikzpicture}
\end{document}
"""

YB = -6.0   # linea base de las etiquetas de cada figura


def etiqueta(nombre, texto, yb=None):
    yb = YB if yb is None else yb
    return '\n\\node[etq] at (' + nombre + '-anchor |- 0,' + str(yb) + ') {' + texto + '};'


def caja(nombre, a, xlabels, zlabel, anchos, alto, prof, relleno, banda=None, desp='(0,0,0)', texto='',
         opacidad=0.7, yb=None):
    """Una caja 3D de PlotNeuralNet. Con 'banda' se dibuja con franja (capa + activacion)."""
    etiquetas = [str(x) if str(x) != '' else ' ' for x in xlabels]
    if len(etiquetas) == 1:            # PlotNeuralNet necesita al menos 2 elementos en la lista
        etiquetas.append('dummy')
    xl = ', '.join('"' + x + '"' for x in etiquetas)
    an = ', '.join(str(w) for w in anchos)
    tipo = 'RightBandedBox' if banda else 'Box'
    extra = ', bandfill=' + banda if banda else ''
    s = ('\n\\pic[shift={' + desp + '}] at ' + a + '\n    {' + tipo + '={name=' + nombre + ', caption={}, xlabel={{' + xl +
         '}}, zlabel=' + str(zlabel) + ',\n        fill=' + relleno + extra + ', opacity=' + str(opacidad) +
         ', height=' + str(alto) + ', width={' + an + '}, depth=' + str(prof) + '}};')
    if texto:
        s += etiqueta(nombre, texto, yb)
    return s


def bola(nombre, a, desp, logo, texto, yb=None):
    s = ('\n\\pic[shift={' + desp + '}] at ' + a + ' {Ball={name=' + nombre +
         ', fill=\\VecColor, opacity=0.6, radius=2.4, logo=' + logo + ', caption={}}};')
    return s + etiqueta(nombre, texto, yb)


def flecha(a, b):
    return '\n\\draw [connection] (' + a + '-east) -- node {\\midarrow} (' + b + '-west);'


def leyenda(x, y, items):
    s = ''
    for i, (color, texto) in enumerate(items):
        yy = y - i * 1.0
        s += ('\n\\fill[fill=' + color + ', draw=black] (' + str(x) + ',' + str(yy) + ') rectangle ++(0.7,0.55);'
              '\n\\node[anchor=west, font=\\Large] at (' + str(x + 0.9) + ',' + str(yy + 0.27) + ') {' + texto + '};')
    return s


def nota(x, y, texto):
    return '\n\\node[nota] at (' + str(x) + ',' + str(y) + ') {' + texto + '};'


def escribir(nombre, cuerpo):
    with open(nombre + '.tex', 'w', encoding='utf-8') as f:
        f.write(CABECERA + cuerpo + PIE)
    print('escrito', nombre + '.tex')


X = r'$\times$'
ENYE = r'Ro\~na'
SALIDA = (r'\SoftmaxColor', 'Salida: Sano, ' + ENYE + ', Antracnosis')


# ----------------------------------------------------------------------------------------------
# 1. VGG16 con ajuste fino
# ----------------------------------------------------------------------------------------------
def vgg16():
    global YB
    YB = -6.6
    s = caja('b1', '(0,0,0)', [64, 64], 224, [3, 3], 40, 40, r'\ConvColor', r'\ConvReluColor', texto='Bloque 1')
    s += caja('p1', '(b1-east)', [''], '', [1], 32, 32, r'\PoolColor', opacidad=0.5)
    s += caja('b2', '(p1-east)', [128, 128], 112, [3.5, 3.5], 32, 32, r'\ConvColor', r'\ConvReluColor', '(1.8,0,0)', 'Bloque 2')
    s += flecha('p1', 'b2')
    s += caja('p2', '(b2-east)', [''], '', [1], 25, 25, r'\PoolColor', opacidad=0.5)
    s += caja('b3', '(p2-east)', [256, 256, 256], 56, [4, 4, 4], 25, 25, r'\ConvColor', r'\ConvReluColor', '(1.8,0,0)', 'Bloque 3')
    s += flecha('p2', 'b3')
    s += caja('p3', '(b3-east)', [''], '', [1], 16, 16, r'\PoolColor', opacidad=0.5)
    s += caja('b4', '(p3-east)', [512, 512, 512], 28, [4.5, 4.5, 4.5], 16, 16, r'\ConvColor', r'\ConvReluColor', '(1.8,0,0)', 'Bloque 4')
    s += flecha('p3', 'b4')
    s += caja('p4', '(b4-east)', [''], '', [1], 10, 10, r'\PoolColor', opacidad=0.5)
    s += caja('b5', '(p4-east)', [512, 512, 512], 14, [4.5, 4.5, 4.5], 10, 10, r'\TrainColor', r'\TrainReluColor', '(1.8,0,0)', 'Bloque 5')
    s += flecha('p4', 'b5')
    s += caja('p5', '(b5-east)', [''], 7, [1], 6, 6, r'\PoolColor', opacidad=0.5)
    s += caja('fc', '(p5-east)', [''], 256, [1.5], 1.5, 22, r'\FcColor', desp='(2.6,0,0)', texto='Dense 256\\\\Dropout 0.5')
    s += flecha('p5', 'fc')
    s += caja('sm', '(fc-east)', [''], 3, [1.5], 1.5, 5, r'\SoftmaxColor', desp='(2.6,0,0)', texto='Softmax')
    s += flecha('fc', 'sm')
    s += leyenda(0, -9.5, [(r'\ConvReluColor', 'Convoluci\\\'on 3' + X + '3 + ReLU (congelada)'),
                           (r'\TrainReluColor', 'Convoluci\\\'on 3' + X + '3 + ReLU (ajuste fino, fase 2)'),
                           (r'\PoolColor', 'Max pooling 2' + X + '2'),
                           (r'\FcColor', 'Capa densa nueva (Flatten de 7' + X + '7' + X + '512)'),
                           SALIDA])
    escribir('vgg16', s)


# ----------------------------------------------------------------------------------------------
# 2. CNN del articulo original
# ----------------------------------------------------------------------------------------------
def cnn_articulo():
    global YB
    YB = -6.6
    filtros = [8, 16, 32, 64, 64]
    conv_tam = [298, 147, 71, 33, 14]
    pool_tam = [149, 73, 35, 16, 7]
    altos = [40, 30, 22, 15, 9]
    anchos = [2.2, 2.4, 2.6, 3, 3]
    s, previo = '', None
    for i in range(5):
        c, p = 'c' + str(i + 1), 'p' + str(i + 1)
        a = '(0,0,0)' if previo is None else '(' + previo + '-east)'
        s += caja(c, a, [filtros[i]], conv_tam[i], [anchos[i]], altos[i], altos[i], r'\ConvColor', r'\ConvReluColor',
                  '(0,0,0)' if previo is None else '(1.8,0,0)', 'Conv ' + str(i + 1))
        if previo:
            s += flecha(previo, c)
        s += caja(p, '(' + c + '-east)', [''], pool_tam[i], [1], altos[i] * 0.75, altos[i] * 0.75, r'\PoolColor', opacidad=0.5)
        previo = p
    s += caja('fl', '(' + previo + '-east)', [''], 3136, [1.2], 1.2, 30, r'\VecColor', desp='(2.6,0,0)', texto='Flatten')
    s += flecha(previo, 'fl')
    s += caja('d1', '(fl-east)', [''], 128, [1.5], 1.5, 16, r'\FcColor', desp='(2.4,0,0)', texto='Dense 128\\\\Dropout 0.3')
    s += flecha('fl', 'd1')
    s += caja('d2', '(d1-east)', [''], 32, [1.5], 1.5, 8, r'\FcColor', desp='(2.4,0,0)', texto='Dense 32')
    s += flecha('d1', 'd2')
    s += caja('sm', '(d2-east)', [''], 3, [1.5], 1.5, 4, r'\SoftmaxColor', desp='(2.4,0,0)', texto='Softmax')
    s += flecha('d2', 'sm')
    s += leyenda(0, -9.5, [(r'\ConvReluColor', 'Convoluci\\\'on 3' + X + '3 sin relleno + ReLU (filtros debajo de cada caja)'),
                           (r'\PoolColor', 'Max pooling 2' + X + '2'),
                           (r'\FcColor', 'Capa densa + ReLU'),
                           SALIDA])
    s += nota(0, -13.6, 'Entrada 300' + X + '300' + X + '3. Filtros 16, 32 y 64 de las capas intermedias supuestos: el art\\\'iculo solo indica 8 y 64.')
    escribir('cnn_articulo', s)


# ----------------------------------------------------------------------------------------------
# 3. EfficientNetB0 con ajuste fino (por etapas)
# ----------------------------------------------------------------------------------------------
ETAPAS = [  # nombre, canales, tamano, repeticiones, kernel, expansion, se ajusta en la fase 2
    ('E1', 16, 112, 1, 3, 1, False),
    ('E2', 24, 56, 2, 3, 6, False),
    ('E3', 40, 28, 2, 5, 6, False),
    ('E4', 80, 14, 3, 3, 6, False),
    ('E5', 112, 14, 3, 5, 6, False),
    ('E6', 192, 7, 4, 5, 6, True),
    ('E7', 320, 7, 1, 3, 6, True),
]
ALTO = {112: 26, 56: 20, 28: 15, 14: 11, 7: 7}


def efficientnet():
    global YB
    YB = -5.0
    s = caja('stem', '(0,0,0)', [32], 112, [1.5], ALTO[112], ALTO[112], r'\ConvColor', r'\ConvReluColor',
             texto='Stem\\\\Conv 3' + X + '3')
    previo = 'stem'
    for n, c, t, r, k, e, ft in ETAPAS:
        relleno, banda = (r'\TrainColor', r'\TrainReluColor') if ft else (r'\ConvColor', r'\ConvReluColor')
        s += caja(n, '(' + previo + '-east)', [c], t, [min(1.2 + c / 70, 5)], ALTO[t], ALTO[t], relleno, banda, '(2.6,0,0)',
                  n + '\\\\MBConv' + str(e) + '\\\\' + str(k) + X + str(k) + ', ' + X + str(r))
        s += flecha(previo, n)
        previo = n
    s += caja('top', '(' + previo + '-east)', [1280], 7, [5], ALTO[7], ALTO[7], r'\TrainColor', r'\TrainReluColor', '(2.6,0,0)',
              'Conv 1' + X + '1')
    s += flecha(previo, 'top')
    s += caja('gap', '(top-east)', [''], 1280, [1.2], 1.2, 20, r'\VecColor', desp='(2.6,0,0)', texto='GAP\\\\Dropout 0.3')
    s += flecha('top', 'gap')
    s += caja('sm', '(gap-east)', [''], 3, [1.5], 1.5, 4, r'\SoftmaxColor', desp='(2.6,0,0)', texto='Softmax')
    s += flecha('gap', 'sm')
    s += leyenda(0, -9.5, [(r'\ConvReluColor', 'Congelada en ambas fases'),
                           (r'\TrainReluColor', 'Se ajusta en la fase 2 (desde block6a, sin BatchNorm)'),
                           (r'\VecColor', 'Global average pooling (vector)'),
                           SALIDA])
    s += nota(0, -13.6, 'MBConv$e$, $k\\times k$, $\\times r$: bloque invertido con expansi\\\'on $e$, convoluci\\\'on de profundidad $k\\times k$ y atenci\\\'on SE, repetido $r$ veces.')
    escribir('efficientnet', s)


# ----------------------------------------------------------------------------------------------
# 4. Hibrido VGG16 + EfficientNetB0 (fusion de caracteristicas)
# ----------------------------------------------------------------------------------------------
def hibrido():
    global YB
    YB = 3.4              # etiquetas de la rama VGG16 arriba de las cajas
    yb_eff = -12.0        # etiquetas de la rama EfficientNetB0 abajo
    yb_mid = -7.6
    s = caja('ent', '(0,-4.5,0)', [3], 224, [1], 16, 16, r'\VecColor', texto='Entrada\\\\0--255', opacidad=0.4, yb=yb_mid)

    # Rama VGG16 (arriba)
    s += caja('v14', '(ent-east)', [512], 14, [4], 13, 13, r'\ConvColor', r'\ConvReluColor', '(4.5,4.5,0)',
              'VGG16\\\\bloques 1--4')
    s += '\n\\draw [rama] (ent-east) -- ++(1.8,0) |- (v14-west);'
    s += caja('v5', '(v14-east)', [512], 7, [4], 8, 8, r'\TrainColor', r'\TrainReluColor', '(2.6,0,0)', 'Bloque 5')
    s += flecha('v14', 'v5')
    s += caja('gv', '(v5-east)', [''], 512, [1], 1, 14, r'\VecColor', desp='(2.6,0,0)', texto='GAP\\\\(512)')
    s += flecha('v5', 'gv')
    s += caja('pv', '(gv-east)', [''], 128, [1.5], 1.5, 8, r'\FcColor', desp='(2.6,0,0)', texto='Dense 128\\\\+ BN')
    s += flecha('gv', 'pv')

    # Rama EfficientNetB0 (abajo)
    s += caja('e15', '(ent-east)', [112], 14, [3], 13, 13, r'\ConvColor', r'\ConvReluColor', '(4.5,-4.5,0)',
              'EfficientNetB0\\\\stem a E5', yb=yb_eff)
    s += '\n\\draw [rama] (ent-east) -- ++(1.8,0) |- (e15-west);'
    s += caja('e67', '(e15-east)', [1280], 7, [5], 8, 8, r'\TrainColor', r'\TrainReluColor', '(2.6,0,0)',
              'E6, E7\\\\y top', yb=yb_eff)
    s += flecha('e15', 'e67')
    s += caja('ge', '(e67-east)', [''], 1280, [1], 1, 20, r'\VecColor', desp='(2.6,0,0)', texto='GAP\\\\(1280)', yb=yb_eff)
    s += flecha('e67', 'ge')
    s += caja('pe', '(ge-east)', [''], 128, [1.5], 1.5, 8, r'\FcColor', desp='(2.6,0,0)', texto='Dense 128\\\\+ BN', yb=yb_eff)
    s += flecha('ge', 'pe')
    # alinear horizontalmente el final de ambas ramas
    s += '\n\\coordinate (finx) at ($(pv-east)!0.5!(pe-east)$);'

    # Fusion
    s += bola('cat', '(finx)', '(4.0,0,0)', '$\\Vert$', 'Concatenar\\\\(256)', yb=yb_mid)
    s += '\n\\draw [rama] (pv-east) -| (cat-north);'
    s += '\n\\draw [rama] (pe-east) -| (cat-south);'
    s += caja('dr', '(cat-east)', [''], 256, [1.5], 1.5, 12, r'\VecColor', desp='(2.6,0,0)', texto='Dropout\\\\0.4', yb=yb_mid)
    s += flecha('cat', 'dr')
    s += caja('sm', '(dr-east)', [''], 3, [1.5], 1.5, 4, r'\SoftmaxColor', desp='(2.6,0,0)', texto='Softmax', yb=yb_mid)
    s += flecha('dr', 'sm')
    s += leyenda(0, -15.5, [(r'\ConvReluColor', 'Red preentrenada congelada en ambas fases'),
                            (r'\TrainReluColor', 'Se ajusta en la fase 2 (VGG16 desde block5\\_conv1; EfficientNetB0 desde block6a, sin BatchNorm)'),
                            (r'\VecColor', 'Pooling global, concatenaci\\\'on y dropout'),
                            (r'\FcColor', 'Proyecci\\\'on nueva a 128 valores por rama'),
                            SALIDA])
    s += nota(0, -21.0, 'La rama VGG16 incluye la capa PreprocesoVGG16 (RGB a BGR y resta de la media de ImageNet); EfficientNetB0 normaliza internamente.')
    escribir('hibrido', s)


if __name__ == '__main__':
    vgg16()
    cnn_articulo()
    efficientnet()
    hibrido()
