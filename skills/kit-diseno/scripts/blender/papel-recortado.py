"""Papel recortado: 8 cartulinas de 0.6 mm separadas 8-14 mm en una caja de 30 x 20 cm. La sombra suave entre capas ES el estilo."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
random.seed(11)
nueva("Standard", exp=0.0, muestras=160, mundo="#FFFFFF", fuerza=.34, rebotes=8)
def papel(n, c): return relieve(mat(n, c, .95, Specular_IOR_Level=.2), 900, .35, .0003, 6, estira=(1, 1, 1))
U = .01      # trabajo en cm
def capa(n, pts, c, y, huecos=(), g=.06): return placa(n, [(x*U, z*U) for x, z in pts], g*U, papel(n, c), (0, y*U, 0), (90, 0, 0), .00012, 1, [[(x*U, z*U) for x, z in h] for h in huecos])
def cerro(f, n=160, x0=-17, x1=17, z=-12): return [(x0 + (x1-x0)*i/n, f(x0 + (x1-x0)*i/n)) for i in range(n + 1)] + [(x1, z), (x0, z)]
def bosque(n, base, arboles, c, y):
    """Cerro y pinos por separado, los pinos 0.8 mm adelante (coplanares = manchas negras): unirlos en un contorno lo cruza consigo mismo y el relleno se rompe."""
    capa(n, cerro(base), c, y)
    for i, (cx, h) in enumerate(arboles):
        b = base(cx) - .15; w = h*.30; t = .045*h
        lado = [(t, 0), (t, .14*h), (w, .14*h), (w*.52, .40*h), (w*.80, .40*h), (w*.38, .66*h), (w*.56, .66*h)]
        capa(n + "_pino", [(cx + a, b + z) for a, z in lado] + [(cx, b + h)] + [(cx - a, b + z) for a, z in lado[::-1]], c, y - .08 - .07*(i % 2))
n1 = lambda x, s, f: noise.noise((x*f, s, 0))
plano("fondo", .5, .4, papel("cielo", "#F9D9A8"), (0, .075, 0), (90, 0, 0))
capa("halo", arco(5.6, 0, 360, 96, (2.6, 2.6)), "#F8C17C", 6.4); capa("sol", arco(4.0, 0, 360, 96, (2.6, 2.6)), "#EF7B45", 5.6)
pico = lambda x, c, h, w: max(0, h*(1 - abs(x - c)/w))
capa("m1", cerro(lambda x: -1.6 + max(pico(x, -7.5, 5.6, 7), pico(x, .5, 3.2, 6), pico(x, 9.5, 5.0, 7)) + .25*n1(x, 2, 1.6)), "#E39A7B", 4.4)
capa("m2", cerro(lambda x: -3.0 + max(pico(x, -12, 5, 7), pico(x, -2.6, 4.0, 7), pico(x, 6, 3.4, 6), pico(x, 14, 5, 6)) + .25*n1(x, 5, 1.4)), "#C06C6E", 3.3)
b3 = lambda x: -3.7 + 1.0*math.sin(x*.34 + 1) + .3*n1(x, 8, .9); bosque("m3", b3, [(x + random.uniform(-.25, .25), random.uniform(1.3, 2.3)) for x in (-14, -12.6, -11.5, -8.6, -7.6, -2.2, -1.1, 5.6, 6.7, 7.7, 11.3, 12.5, 13.7)], "#7E4A6B", 2.2)
b4 = lambda x: -5.7 + .9*math.sin(x*.30 - 1.2) + .3*n1(x, 3, .8); bosque("m4", b4, [(x + random.uniform(-.2, .2), random.uniform(2.2, 3.6)) for x in (-13.6, -11.8, -10.2, -5.0, 1.6, 3.2, 9.4, 11.2, 13)], "#4B3A64", 1.1)
b5 = lambda x: -7.9 + .010*x*x + .25*n1(x, 1, .7); bosque("m5", b5, [(-12.4, 6.2), (-9.4, 4.4), (9.2, 4.8), (12.2, 6.8)], "#2B2A4C", 0)
# venado: una hoja mas, sobre la loma del frente
v = [(-1.5, 0), (-1.42, 1.1), (-1.62, 1.75), (-1.5, 2.3), (-1.72, 2.55), (-1.45, 2.62), (.55, 2.55), (.95, 3.2), (1.08, 3.75), (.80, 3.92), (1.12, 4.0), (1.02, 4.5), (.62, 4.85), (.56, 5.4), (.68, 5.42), (.76, 4.95), (1.02, 4.72), (1.0, 5.3), (1.12, 5.32), (1.16, 4.62), (1.22, 4.1), (1.42, 4.05), (1.98, 3.72), (1.92, 3.5), (1.5, 3.46), (1.36, 2.9), (1.18, 2.1), (.98, 1.6), (1.0, 0), (.80, 0), (.74, 1.35), (.5, 1.6), (-.7, 1.55), (-1.1, 1.3), (-1.24, 0)]
capa("venado", [(x*.82 - 1.5, z*.82 - 7.95) for x, z in v], "#2B2A4C", -.05)
for x, z, t in ((-7.6, 6.6, 1.0), (-5.3, 7.4, .72), (-9.4, 7.7, .6)):
    capa("ave", [(x + t*a, z + t*b) for a, b in ((-1.3, .45), (-.55, .42), (0, 0), (.55, .42), (1.3, .45), (.5, .16), (0, -.34), (-.5, .16))], "#7E4A6B", 5.2)
capa("marco", [(-17.5, -12.5), (17.5, -12.5), (17.5, 12.5), (-17.5, 12.5)], "#F4EBDD", -1.4, [[(x, z) for x, z in rect(26.5, 17.0, 1.4, 12)][::-1]], .12)
area("principal", (-.95, -1.25, 1.35), (0, .02, 0), 27, (.30, .30), K=6000)
camara((0, -1.05, .0), (0, 0, 0), 118)
render("papel-recortado")
