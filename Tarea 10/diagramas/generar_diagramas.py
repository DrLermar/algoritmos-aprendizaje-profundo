"""
generar_diagramas.py
Diagramas para la investigacion "ResNet50: que cambia".
Las figuras 3D usan las piezas de PlotNeuralNet (carpeta layers/, licencia MIT:
ver LICENSE_PlotNeuralNet). Las figuras de bloques son TikZ en 2D.

Uso (dentro de esta carpeta):
    python generar_diagramas.py
    for f in plano_vs_residual bottleneck resnet50 vgg16_vs_resnet50 multirruta_vs_bottleneck; do pdflatex $f.tex; done
"""

COLORES = r"""
\def\ConvColor{rgb:yellow,5;red,2.5;white,5}
\def\ConvReluColor{rgb:yellow,5;red,5;white,5}
\def\PoolColor{rgb:red,1;black,0.3}
\def\FcColor{rgb:blue,5;red,2.5;white,5}
\def\SoftmaxColor{rgb:magenta,5;black,7}
\def\InColor{rgb:black,1;white,6}
\colorlet{PoolC}{rgb:red,1;black,0.3}
\colorlet{ResColor}{blue!45!black}
\colorlet{ProyColor}{red!70!black}
\colorlet{MultiColor}{green!25!white}
\colorlet{MultiBandColor}{green!50!black}
"""

CABECERA_3D = r"""\documentclass[border=12pt, tikz]{standalone}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{import}
\subimport{layers/}{init}
\usetikzlibrary{positioning,3d,calc}
""" + COLORES + r"""
\begin{document}
\begin{tikzpicture}
\tikzstyle{connection}=[ultra thick,draw=\edgecolor,opacity=0.7,-{Stealth[length=3mm]}]
\tikzstyle{atajo}=[ultra thick,draw=ResColor,-{Stealth[length=3mm]},rounded corners=4pt]
\tikzstyle{atajoproy}=[ultra thick,draw=ProyColor,dashed,-{Stealth[length=3mm]},rounded corners=4pt]
\tikzstyle{suma}=[circle,draw=black,fill=white,inner sep=0pt,minimum size=6.5mm,font=\Large\bfseries,thick]
\tikzstyle{etqcap}=[anchor=north, font=\huge\bfseries, align=center, text width=5.2cm]
\tikzstyle{etqsub}=[anchor=north, font=\LARGE, align=center, text width=5.2cm]
\tikzstyle{conector}=[circle, draw=\edgecolor, ultra thick, fill=white, font=\LARGE\bfseries, minimum size=9mm, inner sep=0pt]
\tikzstyle{nota}=[anchor=north west, font=\LARGE\itshape, align=left]
\tikzstyle{titulo}=[anchor=west, font=\Huge\bfseries]
\tikzstyle{resumen}=[anchor=west, font=\LARGE]
"""

CABECERA_2D = r"""\documentclass[border=10pt, tikz]{standalone}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath}
\usetikzlibrary{positioning,calc,fit,backgrounds,arrows.meta,decorations.pathreplacing}
""" + COLORES + r"""
\begin{document}
\begin{tikzpicture}[
  node distance=5mm and 6mm,
  capa/.style={draw, rounded corners=2pt, fill=\ConvReluColor, minimum width=3.9cm,
               minimum height=8mm, align=center, font=\small},
  capab/.style={capa, fill=\ConvColor},
  pool/.style={capa, fill=PoolC!45, },
  op/.style={draw, rounded corners=2pt, fill=MultiColor, minimum width=3.9cm,
             minimum height=7mm, align=center, font=\small},
  dato/.style={align=center, font=\small\itshape},
  suma/.style={circle, draw, fill=white, inner sep=0pt, minimum size=6mm, font=\large},
  flecha/.style={-{Stealth[length=2.6mm]}, thick},
  atajo/.style={-{Stealth[length=2.6mm]}, very thick, draw=ResColor, rounded corners=6pt},
  atajoproy/.style={-{Stealth[length=2.6mm]}, very thick, draw=ProyColor, rounded corners=6pt},
  titulo/.style={font=\large\bfseries, align=center},
  subt/.style={font=\small, align=center, text=black!70},
  nota/.style={font=\small\itshape, align=left, text=black!75},
  etq/.style={font=\footnotesize, align=left},
]
"""

PIE = r"""
\end{tikzpicture}
\end{document}
"""

S = 0.2          # escala de PlotNeuralNet (las alturas, anchos y profundidades se multiplican por 0.2)
YB = -6.2        # linea base de las etiquetas de la red 3D


# --------------------------------------------------------------------------- piezas 3D
PROF = 0.6   # profundidad de las cajas = PROF * alto (asi no se encimen tanto)


def caja(nombre, x, anchos, alto, relleno, banda=None, xlabels=None, zlabel='', opacidad=0.75, y=0.0):
    """Caja 3D de PlotNeuralNet con su cara oeste en (x, y, 0)."""
    # pgfmath falla con arreglos de 1 elemento, por eso se agrega siempre un "" de relleno
    xl = ','.join('"%s"' % t for t in (xlabels or [''] * len(anchos))) + ',""'
    w = ','.join(str(a) for a in anchos)
    prof = round(alto * PROF, 1)
    if banda:
        return (r'\pic[shift={(0,0,0)}] at (%s,%s,0) {RightBandedBox={name=%s, caption=, xlabel={{%s}}, '
                r'zlabel=%s, fill=%s, bandfill=%s, opacity=%s, height=%s, width={%s}, depth=%s}};' %
                (x, y, nombre, xl, zlabel, relleno, banda, opacidad, alto, w, prof)) + '\n'
    return (r'\pic[shift={(0,0,0)}] at (%s,%s,0) {Box={name=%s, caption=, xlabel={{%s}}, zlabel=%s, '
            r'fill=%s, opacity=%s, height=%s, width={%s}, depth=%s}};' %
            (x, y, nombre, xl, zlabel, relleno, opacidad, alto, w, prof)) + '\n'


def vector(nombre, x, prof, relleno, zlabel='', y=0.0):
    """Vector (caja delgada y alargada en profundidad)."""
    return (r'\pic[shift={(0,0,0)}] at (%s,%s,0) {Box={name=%s, caption=, xlabel={{"",""}}, zlabel=%s, '
            r'fill=%s, opacity=0.8, height=2, width={2}, depth=%s}};' %
            (x, y, nombre, zlabel, relleno, prof)) + '\n'


def flecha(a, b):
    return r'\draw[connection] (%s) -- (%s);' % (a, b) + '\n'


def etiqueta(x, titulo, sub='', y=None):
    y = YB if y is None else y
    t = r'\node[etqcap] at (%s,%s) {%s};' % (x, y, titulo) + '\n'
    if sub:
        t += r'\node[etqsub] at (%s,%s) {%s};' % (x, y - 1.0, sub) + '\n'
    return t


def ancho(anchos):
    return sum(anchos) * S


def conector(nombre, x, y, letra):
    return r'\node[conector] (%s) at (%s,%s,0) {%s};' % (nombre, x, y, letra) + '\n'


# --------------------------------------------------------------------------- ResNet50 3D
ETAPAS_RESNET = [
    # nombre,    bloques, canales (f, 4f), tamano, alto, anchos (1x1, 3x3, 1x1)
    ('conv2\\_x', 3, (64, 256), 56, 30, (1.0, 1.0, 2.6)),
    ('conv3\\_x', 4, (128, 512), 28, 23, (1.3, 1.3, 3.2)),
    ('conv4\\_x', 6, (256, 1024), 14, 16, (1.6, 1.6, 3.8)),
    ('conv5\\_x', 3, (512, 2048), 7, 10, (1.9, 1.9, 4.4)),
]
GAP_BLOQUES = 1.5


def resnet50_cuerpo(p='r', y=0.0, x0=0.0, yb=None, corte=None, dy=17.0, detalle=True):
    """
    Devuelve (codigo TikZ, x final, y final).
    p: prefijo para nombres unicos. corte: indice de etapa tras la cual se parte en dos renglones.
    detalle: si es False, solo pone el nombre de cada etapa.
    """
    yb = YB if yb is None else yb
    y0 = y
    t = ''
    x = x0

    ybr = [yb]   # linea de etiquetas del renglon actual

    def et(xc, tit, sub):
        return etiqueta(xc, tit, sub if detalle else '', y=ybr[0])

    t += caja(p + 'in', x, [1], 44, r'\InColor', zlabel='224', y=y)
    t += et(x + 0.1, 'Entrada', r'224$\times$224$\times$3')
    x += 3.2
    t += caja(p + 'c1', x, [3], 40, r'\ConvColor', banda=r'\ConvReluColor', zlabel='112', y=y)
    t += flecha(p + 'in-east', p + 'c1-west')
    t += et(x + 0.3, 'conv1', r'7$\times$7, 64, /2\\112$\times$112')
    x += 3 * S + 2.6
    t += caja(p + 'mp', x, [1.2], 30, r'\PoolColor', opacidad=0.5, y=y)
    t += flecha(p + 'c1-east', p + 'mp-west')
    t += et(x + 0.1, 'MaxPool', r'3$\times$3, /2\\56$\times$56')
    prev = p + 'mp-east'
    psal = (x + 1.2 * S + 0.9, y)       # punto de donde sale el atajo
    x += 1.2 * S + 2.4
    for k, (nom, nb, (f, f4), tam, alto, an) in enumerate(ETAPAS_RESNET):
        xs = x
        for b in range(nb):
            n = '%ss%db%d' % (p, k, b)
            ytop = y + alto * S / 2 + 0.8
            t += caja(n, x, list(an), alto, r'\ConvColor', banda=r'\ConvReluColor',
                      zlabel=str(tam) if b == 0 else '', y=y)
            xe = x + ancho(an)
            xsum = xe + GAP_BLOQUES * 0.5
            sname = '%ssum%d%d' % (p, k, b)
            t += r'\node[suma] (%s) at (%s,%s,0) {$+$};' % (sname, xsum, y) + '\n'
            t += r'\draw[connection] (%s) -- (%s-west);' % (prev, n) + '\n'
            t += r'\draw[connection] (%s-east) -- (%s);' % (n, sname) + '\n'
            estilo = 'atajoproy' if b == 0 else 'atajo'
            t += (r'\draw[%s] (%s,%s,0) -- (%s,%s,0) -- (%s,%s,0) -- (%s.north);' %
                  (estilo, psal[0], psal[1], psal[0], ytop, xsum, ytop, sname)) + '\n'
            prev = sname + '.east'
            psal = (xsum + 0.45, y)
            x = xsum + GAP_BLOQUES * 0.5 + 0.2
        xm = (xs + x - 0.2) / 2
        t += et(xm, nom, '%d bloques\\\\%d$\\times$%d$\\times$%d' % (nb, tam, tam, f4))
        x += 0.5
        if corte is not None and k == corte:
            t += conector(p + 'cA', x + 0.3, y, 'A')
            t += r'\draw[connection] (%s) -- (%s.west);' % (prev, p + 'cA') + '\n'
            y -= dy
            ybr[0] = y - 4.2
            x = x0 + 0.5
            t += conector(p + 'cB', x, y, 'A')
            prev = p + 'cB.east'
            psal = (x + 0.9, y)
            x += 2.2
    t += vector(p + 'gap', x, 34, r'\FcColor', zlabel='2048', y=y)
    t += flecha(prev, p + 'gap-west')
    t += et(x + 0.2, 'GAP', r'vector\\de 2048')
    x += 2 * S + 4.4
    t += vector(p + 'fc', x, 16, r'\SoftmaxColor', zlabel='1000', y=y)
    t += flecha(p + 'gap-east', p + 'fc-west')
    t += et(x + 0.2, 'FC + Softmax', r'1000 clases')
    return t, x + 0.4, y


def leyenda(x, y, items, paso=1.2):
    t = ''
    for i, (tipo, color, texto) in enumerate(items):
        yy = y - i * paso
        if tipo == 'caja':
            t += r'\path[fill=%s, draw=black!60] (%s,%s) rectangle ++(0.8,0.6);' % (color, x, yy) + '\n'
        elif tipo == 'linea':
            t += r'\draw[atajo] (%s,%s) -- ++(1.0,0);' % (x - 0.1, yy + 0.3) + '\n'
        elif tipo == 'lineap':
            t += r'\draw[atajoproy] (%s,%s) -- ++(1.0,0);' % (x - 0.1, yy + 0.3) + '\n'
        elif tipo == 'suma':
            t += r'\node[suma] at (%s,%s) {$+$};' % (x + 0.4, yy + 0.3) + '\n'
        t += r'\node[anchor=west, font=\LARGE] at (%s,%s) {%s};' % (x + 1.3, yy + 0.3, texto) + '\n'
    return t


def resnet50():
    t, xf, yf = resnet50_cuerpo(corte=1, dy=15.0)
    yl = yf - 4.2 - 4.0
    t += leyenda(0, yl, [
        ('caja', r'\ConvReluColor', r'Convolución + BatchNorm + ReLU (franja = activación)'),
        ('caja', r'\PoolColor', 'MaxPooling'),
        ('suma', None, r'Suma residual $F(x)+x$, seguida de ReLU'),
    ])
    t += leyenda(17.5, yl, [
        ('linea', None, r'Atajo identidad (sin parámetros)'),
        ('lineap', None, r'Atajo con proyección Conv 1$\times$1 + BN'),
        ('caja', r'\FcColor', r'Global Average Pooling'),
    ])
    t += (r'\node[nota, text width=34cm] at (0,%s) {Cada caja de las etapas conv2--conv5 es un bloque '
          r'\textit{bottleneck}: Conv 1$\times$1 (reduce) $\rightarrow$ 3$\times$3 $\rightarrow$ 1$\times$1 '
          r'(expande $\times$4). El primer bloque de cada etapa usa el atajo con proyección; en conv3, conv4 y conv5 '
          r'además reduce el tamaño a la mitad (/2). Capas con pesos: 1 + 16$\times$3 + 1 = 50. '
          r'Parámetros: $\approx$25.6 millones.};' % (yl - 4.0)) + '\n'
    return CABECERA_3D + t + PIE


# --------------------------------------------------------------------------- VGG16 3D
def vgg16_cuerpo(p='v', y=0.0, x0=0.0, yb=None):
    yb = YB if yb is None else yb
    t = ''
    x = x0
    t += caja(p + 'in', x, [1], 44, r'\InColor', zlabel='224', y=y)
    t += etiqueta(x + 0.1, 'Entrada', '', y=yb)
    prev = p + 'in-east'
    x += 3.2
    bloques = [  # filtros, convs, tamano, alto, ancho por conv, alto del pool siguiente
        (64, 2, 224, 44, 2.0, 40),
        (128, 2, 112, 40, 2.6, 30),
        (256, 3, 56, 30, 3.2, 23),
        (512, 3, 28, 23, 3.8, 16),
        (512, 3, 14, 16, 3.8, 10),
    ]
    for i, (f, nc, tam, alto, w, altop) in enumerate(bloques):
        n = '%sb%d' % (p, i)
        t += caja(n, x, [w] * nc, alto, r'\ConvColor', banda=r'\ConvReluColor', zlabel=str(tam), y=y)
        t += flecha(prev, n + '-west')
        xe = x + w * nc * S
        t += caja(n + 'p', xe, [1.0], altop, r'\PoolColor', opacidad=0.5, y=y)
        t += etiqueta((x + xe) / 2 + 0.1, 'Bloque %d' % (i + 1), '', y=yb)
        prev = n + 'p-east'
        x = xe + 1.0 * S + 2.6
    t += vector(p + 'fl', x, 44, r'\FcColor', zlabel='25088', y=y)
    t += flecha(prev, p + 'fl-west')
    t += etiqueta(x + 0.2, 'Flatten', '', y=yb)
    x += 2 * S + 3.0
    t += vector(p + 'd1', x, 30, r'\FcColor', zlabel='4096', y=y)
    t += flecha(p + 'fl-east', p + 'd1-west')
    x0d = x
    x += 2 * S + 2.0
    t += vector(p + 'd2', x, 30, r'\FcColor', zlabel='4096', y=y)
    t += flecha(p + 'd1-east', p + 'd2-west')
    t += etiqueta((x0d + x) / 2 + 0.2, 'Dense 4096 $\\times$2', '', y=yb)
    x += 2 * S + 5.0
    t += vector(p + 'fc', x, 16, r'\SoftmaxColor', zlabel='1000', y=y)
    t += flecha(p + 'd2-east', p + 'fc-west')
    t += etiqueta(x + 0.2, 'FC + Softmax', '', y=yb)
    return t, x + 0.4


def vgg16_vs_resnet50():
    t = ''
    yv = 0.0
    yr = -21.0
    tv, xv = vgg16_cuerpo(y=yv, yb=yv + YB)
    tr, xr, _ = resnet50_cuerpo(y=yr, yb=yr + YB, detalle=False)
    t += r'\node[titulo] at (-1.5, 8.4) {VGG16 (2014): red plana, sin atajos};' + '\n'
    t += (r'\node[resumen] at (-1.5, 6.9) {16 capas con pesos $\cdot$ $\approx$138 M parámetros '
          r'$\cdot$ 15.3 mil millones de FLOPs $\cdot$ sin BatchNorm $\cdot$ cabeza Flatten + Dense 4096 '
          r'(la cabeza concentra $\approx$124 M parámetros)};') + '\n'
    t += tv
    t += r'\node[titulo] at (-1.5, %s) {ResNet50 (2015): bloques residuales \textit{bottleneck}};' % (yr + 8.4) + '\n'
    t += (r'\node[resumen] at (-1.5, %s) {50 capas con pesos $\cdot$ $\approx$25.6 M parámetros '
          r'$\cdot$ 3.8 mil millones de FLOPs $\cdot$ BatchNorm en cada convolución $\cdot$ cabeza GAP + FC};'
          % (yr + 6.9)) + '\n'
    t += tr
    t += (r'\node[nota] at (-1.5, %s) {Misma escala en ambas redes: las dos reciben 224$\times$224 y llegan a '
          r'mapas de 7$\times$7, pero ResNet50 tiene más del triple de capas con un quinto de los parámetros.};'
          % (yr + YB - 2.2)) + '\n'
    return CABECERA_3D + t + PIE


# --------------------------------------------------------------------------- 2D: plano vs residual
def plano_vs_residual():
    t = r"""
% ---------------- bloque plano
\node[titulo] (tA) at (0,0) {Bloque plano (VGG)};
\node[dato, below=4mm of tA] (xA) {$x$};
\node[capab, below=of xA] (a1) {Capa con pesos (Conv 3$\times$3)};
\node[pool, below=3mm of a1, fill=white] (a2) {ReLU};
\node[capab, below=3mm of a2] (a3) {Capa con pesos (Conv 3$\times$3)};
\node[pool, below=3mm of a3, fill=white] (a4) {ReLU};
\node[dato, below=of a4] (yA) {$H(x)$};
\draw[flecha] (xA) -- (a1); \draw[flecha] (a1) -- (a2); \draw[flecha] (a2) -- (a3);
\draw[flecha] (a3) -- (a4); \draw[flecha] (a4) -- (yA);
\draw[decorate, decoration={brace, amplitude=6pt, mirror}, thick]
  ([xshift=-3mm]a1.north west) -- ([xshift=-3mm]a4.south west)
  node[midway, left=8pt, etq] {las capas deben\\aprender $H(x)$\\completa};

% ---------------- bloque residual
\node[titulo] (tB) at (7.6,0) {Bloque residual (ResNet)};
\node[dato, below=4mm of tB] (xB) {$x$};
\coordinate[below=3mm of xB] (bif);
\node[capab, below=7mm of xB] (b1) {Capa con pesos (Conv 3$\times$3)};
\node[pool, below=3mm of b1, fill=white] (b2) {ReLU};
\node[capab, below=3mm of b2] (b3) {Capa con pesos (Conv 3$\times$3)};
\node[suma, below=5mm of b3] (sB) {$+$};
\node[pool, below=4mm of sB, fill=white] (b4) {ReLU};
\node[dato, below=of b4] (yB) {$H(x) = F(x) + x$};
\draw[thick] (xB) -- (bif); \draw[flecha] (bif) -- (b1); \draw[flecha] (b1) -- (b2); \draw[flecha] (b2) -- (b3);
\draw[flecha] (b3) -- (sB) node[midway, right, etq] {$F(x)$};
\draw[flecha] (sB) -- (b4); \draw[flecha] (b4) -- (yB);
\draw[atajo] (bif) -| ([xshift=9mm]b1.east) |- (sB.east)
  node[pos=0.25, right, etq, text=ResColor] {atajo\\identidad\\$x$};
\fill (bif) circle (1.3pt);
\draw[decorate, decoration={brace, amplitude=6pt, mirror}, thick]
  ([xshift=-3mm]b1.north west) -- ([xshift=-3mm]b3.south west)
  node[midway, left=8pt, etq] {sólo aprenden\\la corrección\\$F(x) = H(x) - x$};

\node[nota, text width=13.5cm, anchor=north] at (3.8,-8.6)
  {Si un bloque no aporta nada, en la red plana sus capas tienen que aprender a copiar la entrada,
   lo cual es difícil; en la red residual basta con que $F(x) \approx 0$. Además, en la retropropagación
   el gradiente pasa directo por la suma: $\partial H / \partial x = \partial F / \partial x + I$.};
"""
    return CABECERA_2D + t + PIE


# --------------------------------------------------------------------------- 2D: bottleneck
def bottleneck():
    t = r"""
% ---------------- bloque identidad
\node[titulo] (tA) at (0,0) {Bloque \textit{bottleneck} con atajo identidad};
\node[subt, below=1mm of tA] (sA) {(bloques 2 en adelante de cada etapa; ej. conv2\_2)};
\node[dato, below=4mm of sA] (xA) {entrada $x$: 56$\times$56$\times$256};
\coordinate[below=3mm of xA] (bA);
\node[capa, below=8mm of xA] (a1) {Conv 1$\times$1, 64 + BN + ReLU};
\node[capa, below=4mm of a1] (a2) {Conv 3$\times$3, 64 + BN + ReLU};
\node[capab, below=4mm of a2] (a3) {Conv 1$\times$1, 256 + BN};
\node[suma, below=6mm of a3] (sA2) {$+$};
\node[pool, below=4mm of sA2, fill=white, minimum width=2cm] (rA) {ReLU};
\node[dato, below=4mm of rA] (yA) {salida: 56$\times$56$\times$256};
\draw[thick] (xA) -- (bA); \draw[flecha] (bA) -- (a1); \draw[flecha] (a1) -- (a2); \draw[flecha] (a2) -- (a3);
\draw[flecha] (a3) -- (sA2); \draw[flecha] (sA2) -- (rA); \draw[flecha] (rA) -- (yA);
\fill (bA) circle (1.3pt);
\draw[atajo] (bA) -| ([xshift=9mm]a2.east) |- (sA2.east) node[pos=0.25, right, etq, text=ResColor] {identidad\\(0 parámetros)};
\node[etq, left=3mm of a1, text=black!70] {reduce\\256$\rightarrow$64};
\node[etq, left=3mm of a2, text=black!70] {procesa\\en 64 canales};
\node[etq, left=3mm of a3, text=black!70] {expande\\64$\rightarrow$256};

% ---------------- bloque con proyeccion
\node[titulo] (tB) at (9.2,0) {Bloque \textit{bottleneck} con proyección};
\node[subt, below=1mm of tB] (sB) {(primer bloque de cada etapa; ej. conv3\_1)};
\node[dato, below=4mm of sB] (xB) {entrada $x$: 56$\times$56$\times$256};
\coordinate[below=3mm of xB] (bB);
\node[capa, below=8mm of xB] (b1) {Conv 1$\times$1, 128, \textbf{/2} + BN + ReLU};
\node[capa, below=4mm of b1] (b2) {Conv 3$\times$3, 128 + BN + ReLU};
\node[capab, below=4mm of b2] (b3) {Conv 1$\times$1, 512 + BN};
\node[suma, below=6mm of b3] (sB2) {$+$};
\node[pool, below=4mm of sB2, fill=white, minimum width=2cm] (rB) {ReLU};
\node[dato, below=4mm of rB] (yB) {salida: 28$\times$28$\times$512};
\node[capab, minimum width=2.4cm, right=12mm of b2, font=\footnotesize, draw=ProyColor, very thick] (pB)
  {Conv 1$\times$1, 512,\\\textbf{/2} + BN};
\draw[thick] (xB) -- (bB); \draw[flecha] (bB) -- (b1); \draw[flecha] (b1) -- (b2); \draw[flecha] (b2) -- (b3);
\draw[flecha] (b3) -- (sB2); \draw[flecha] (sB2) -- (rB); \draw[flecha] (rB) -- (yB);
\fill (bB) circle (1.3pt);
\draw[atajoproy] (bB) -| (pB.north);
\draw[atajoproy] (pB.south) |- (sB2.east);
\node[etq, text=ProyColor, right=1mm of pB.north east, anchor=south west] {proyección:\\iguala canales\\y tamaño};

\node[nota, text width=16cm, anchor=north] at (4.6,-10.0)
  {La suma $F(x)+x$ exige que ambos tensores tengan la misma forma. Cuando la etapa cambia
   el número de canales (256$\rightarrow$512) y reduce el tamaño (56$\rightarrow$28), el atajo usa una
   Conv 1$\times$1 con paso 2 (opción B del artículo). En Keras (\texttt{tf.keras.applications.ResNet50})
   el paso 2 va en la primera 1$\times$1, como en el artículo original.};
"""
    return CABECERA_2D + t + PIE


# --------------------------------------------------------------------------- 2D: multirruta vs bottleneck
def multirruta_vs_bottleneck():
    t = r"""
\tikzset{ruta/.style={capa, minimum width=2.25cm, minimum height=7mm, font=\footnotesize}}
% ================= bloque multirruta (clase)
\node[titulo] (tA) at (5.2,0) {Bloque multirruta (notebook de manzanas)};
\node[subt, below=1mm of tA] (sA) {ancho: 5 rutas en paralelo que se \textbf{concatenan}};
\node[dato, below=4mm of sA] (xA) {entrada $x$};
\coordinate (aA) at ($(xA.south)+(0,-0.15)$);
\coordinate (bA) at ($(xA.south)+(0,-0.55)$);
% rutas
\node[ruta] (r1) at (0.0,-3.0) {Conv 1$\times$1};
\node[ruta] (r2a) at (2.6,-3.0) {Conv 1$\times$1};
\node[ruta, below=2mm of r2a] (r2b) {Conv 3$\times$3};
\node[ruta] (r3a) at (5.2,-3.0) {Conv 1$\times$1};
\node[ruta, below=2mm of r3a] (r3b) {Conv 3$\times$3};
\node[ruta, below=2mm of r3b] (r3c) {Conv 3$\times$3};
\node[ruta] (r4) at (7.8,-3.0) {Conv 3$\times$3\\dilatación 2};
\node[ruta, fill=PoolC!45] (r5a) at (10.4,-3.0) {AvgPool 3$\times$3};
\node[ruta, below=2mm of r5a] (r5b) {Conv 1$\times$1};
\foreach \n in {r1,r2a,r3a,r4,r5a} { \draw[flecha] (bA -| \n) -- (\n.north); }
\draw[thick] (xA.south) -- (bA);
\draw[thick] (r1.north |- bA) -- (r5a.north |- bA);
\draw[flecha] (r2a) -- (r2b); \draw[flecha] (r3a) -- (r3b); \draw[flecha] (r3b) -- (r3c); \draw[flecha] (r5a) -- (r5b);
\node[op, minimum width=12.6cm] (cat) at (5.2,-6.1) {Concatenate (5 rutas $\times$ $f$ canales)};
\foreach \n in {r1,r2b,r3c,r4,r5b} { \draw[flecha] (\n.south) -- (\n.south |- cat.north); }
\foreach \i/\t in {r1/puntual, r2b/textura 3$\times$3, r3c/contexto $\approx$5$\times$5, r4/contexto amplio, r5b/vecindad suavizada}
  { \node[etq, text=black!65, font=\scriptsize, fill=white, inner sep=1pt, anchor=north] at ($(\i.south |- r3c.south)+(0,-0.12)$) {\t}; }
\node[capab, below=6mm of cat] (pA) {Conv 1$\times$1 (proyección) + BN};
\node[suma, below=6mm of pA] (sA2) {$+$};
\node[pool, below=4mm of sA2, fill=white, minimum width=2cm] (rA) {ReLU};
\node[op, below=4mm of rA, minimum width=3.2cm] (se) {Atención SE};
\node[dato, below=4mm of se] (yA) {salida};
\draw[flecha] (cat) -- (pA); \draw[flecha] (pA) -- (sA2); \draw[flecha] (sA2) -- (rA); \draw[flecha] (rA) -- (se); \draw[flecha] (se) -- (yA);
\node[capab, minimum width=2.6cm, font=\footnotesize, draw=ProyColor, very thick] (pjA) at (11.9,-8.0)
  {Conv 1$\times$1 + BN\\(si cambian canales)};
\fill (aA) circle (1.3pt);
\draw[atajoproy] (aA) -| ([xshift=6mm]r5a.east) |- (pjA.north) ;
\draw[atajoproy] (pjA.south) |- (sA2.east);
\node[etq, text=ProyColor, font=\footnotesize] at (12.85,-4.4) {atajo};

% ================= bottleneck ResNet50
\node[titulo] (tB) at (17.2,0) {Bloque \textit{bottleneck} (ResNet50)};
\node[subt, below=1mm of tB] (sB) {profundo: 1 ruta que se \textbf{suma} al atajo};
\node[dato, below=4mm of sB] (xB) {entrada $x$};
\coordinate (bB) at ($(xB.south)+(0,-0.35)$);
\node[capa] (b1) at (17.2,-3.0) {Conv 1$\times$1 (reduce) + BN + ReLU};
\node[capa, below=3mm of b1] (b2) {Conv 3$\times$3 + BN + ReLU};
\node[capab] (b3) at (17.2,-7.1) {Conv 1$\times$1 (expande) + BN};
\node[suma] (sB2) at (sA2 -| b3) {$+$};
\node[pool, fill=white, minimum width=2cm] (rB) at (rA -| b3) {ReLU};
\node[dato] (yB) at (yA -| b3) {salida};
\draw[thick] (xB.south) -- (bB); \draw[flecha] (bB) -- (b1); \draw[flecha] (b1) -- (b2); \draw[flecha] (b2) -- (b3);
\draw[flecha] (b3) -- (sB2); \draw[flecha] (sB2) -- (rB); \draw[flecha] (rB) -- (yB);
\fill (bB) circle (1.3pt);
\draw[atajo] (bB) -| ([xshift=8mm]b1.east) |- (sB2.east) node[pos=0.25, right, etq, text=ResColor] {atajo\\(identidad o\\proyección 1$\times$1)};

% ================= parte comun
\begin{scope}[on background layer]
  \node[draw=MultiBandColor, dashed, very thick, rounded corners=6pt, fill=MultiColor!40, inner sep=6pt,
        fit=(pA) (sA2) (rA) (pjA)] (fA) {};
  \node[draw=MultiBandColor, dashed, very thick, rounded corners=6pt, fill=MultiColor!40, inner sep=6pt,
        fit=(b3) (sB2) (rB)] (fB) {};
\end{scope}
\node[etq, text=MultiBandColor, font=\small\bfseries, anchor=east] at ([xshift=-2mm]fA.west) {misma idea:\\proyección 1$\times$1,\\suma residual\\y ReLU};
\node[etq, text=MultiBandColor, font=\small\bfseries, anchor=west] at ([xshift=2mm]fB.east |- sB2) {};

\node[nota, text width=21cm, anchor=north] at (9.2,-13.2)
  {El bloque de clase toma de ResNet su parte final (recuadros verdes): reducir con una Conv 1$\times$1 + BN,
   sumar el atajo y aplicar ReLU. Lo que cambia es la parte de arriba: ResNet usa una sola ruta y gana capacidad
   apilando 16 bloques; el multirruta procesa varias escalas a la vez y agrega atención SE al final.};
"""
    return CABECERA_2D + t + PIE


FIGURAS = {
    'plano_vs_residual': plano_vs_residual,
    'bottleneck': bottleneck,
    'resnet50': resnet50,
    'vgg16_vs_resnet50': vgg16_vs_resnet50,
    'multirruta_vs_bottleneck': multirruta_vs_bottleneck,
}

if __name__ == '__main__':
    for nombre, fn in FIGURAS.items():
        with open(nombre + '.tex', 'w', encoding='utf-8') as f:
            f.write(fn())
        print('escrito', nombre + '.tex')
