"""Bauhaus / geometria pura: cinco solidos, tres primarios, una luz dura. Composicion en diagonal sobre tarimas."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
nueva("Standard", exp=0.0, muestras=128, mundo="#F4EEDF", fuerza=.38, rebotes=6)
p = lambda n, c, r=.55: mat(n, c, r)
crema, rojo, azul, ama, negro, blanco, gris = p("crema", "#E9DFC8", .9), p("rojo", "#C8281E"), p("azul", "#1D4E9E"), p("amarillo", "#F0B414"), p("negro", "#191919", .5), p("blanco", "#F2EEE4", .7), p("gris", "#8E8C86", .8)
plano("piso", 30, 30, crema); plano("pared", 30, 12, crema, (0, 1.6, 6), (90, 0, 0))
# modulo = 0.5 m. Todo tamano es multiplo de 0.25
caja("tarima1", (3.0, 1.5, .25), blanco, (.25, .25, .125), bisel=.004); caja("tarima2", (1.5, 1.0, .25), gris, (1.0, .5, .375), bisel=.004)
cil("disco", 1.25, .08, rojo, (-.25, 1.3, 1.75), (90, 0, 0), .004, lados=192)                 # plano que ancla el fondo
esf("esfera", .5, azul, (-.75, -.05, .75), sub=128)
torno("cono", [(0, 0), (.5, 0), (0, 1.5)], ama, (1.15, .5, .5), lados=192, suave=30)
cil("columna", .125, 2.5, negro, (.25, .75, 1.5), bisel=.004, lados=96)
caja("cubo", (.5, .5, .5), rojo, (1.75, -.35, .25), (0, 0, 30), .004)
placa("arco", arco(.75, 0, 180) + arco(.5, 180, 0), .25, blanco, (-1.75, .6, 0), (90, 0, 0), .003)
placa("cuarto", [(0, 0)] + arco(.75, 0, 90), .12, azul, (1.15, 1.2, 2.0), (90, 0, 0), .003)
caja("barra", (2.5, .1, .1), negro, (.55, .62, 2.80), (0, -18, 0), .003)
esf("punto", .14, ama, (.25 + 1.18*math.cos(R(18)) + .32, .62, 2.80 + 1.18*math.sin(R(18)) + .22), sub=64)
for k in range(5): caja("liston", (.05, .5, .05), negro, (-1.55 + k*.125, -.75, .025), bisel=.002)
sol(38, 222, 2.3, .6)
camara((-.9, -12.5, 2.6), (.14, .4, 1.62), 76)
render("bauhaus")
