"""Arcilla: una valvula de compuerta industrial en un solo material mate. La luz hace todo el trabajo."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
nueva("AgX", "AgX - Medium High Contrast", muestras=128, mundo="#DDE6F0", fuerza=.10, rebotes=8)
arc = mat("arcilla", (.55, .50, .46), .85); arc.node_tree.nodes["Principled BSDF"].inputs["Diffuse Roughness"].default_value = .5
ciclorama(mat("fondo", (.27, .245, .225), .95), 8, 2.2, 4, 1.0, -4)
# metros: brida de 0.40, eje del tubo a 0.30
Z = .30
def brida(x, r=.2, n=8):
    cil("brida", r, .035, arc, (x, 0, Z), (0, 90, 0), .004, lados=96)
    cil("cara", r*.62, .012, arc, (x + math.copysign(.0225, x), 0, Z), (0, 90, 0), .003, lados=96)
    for k in range(n):
        a = 2*math.pi*(k + .5)/n; y, z = r*.79*math.cos(a), Z + r*.79*math.sin(a)
        cil("tuerca", .019, .02, arc, (x - math.copysign(.027, x), y, z), (0, 90, 0), .0025, lados=6)
        cil("perno", .0095, .075, arc, (x - math.copysign(.005, x), y, z), (0, 90, 0), .002, lados=24)
torno("tubo", [(0, -.28), (.115, -.28), (.115, -.17), (.15, -.10), (.158, 0), (.15, .10), (.115, .17), (.115, .28), (0, .28)], arc, (0, 0, Z), (0, 90, 0), suave=50)
brida(-.28); brida(.28)
# cuerpo vertical, bonete, prensaestopas y vastago
torno("bonete", [(0, 0), (.125, 0), (.122, .10), (.118, .165), (.165, .17), (.168, .174), (.168, .196), (.164, .2), (.168, .204), (.168, .226), (.165, .23), (.10, .235), (.078, .27), (.06, .35), (.055, .37), (.075, .372), (.078, .376), (.078, .395), (.075, .4), (.034, .402), (.034, .43), (.0, .43)], arc, (0, 0, Z), suave=35)
for k in range(10):
    a = 2*math.pi*k/10; cil("tuerca", .015, .018, arc, (.147*math.cos(a), .147*math.sin(a), Z + .239), bisel=.002, lados=6)
for s in (-1, 1): caja("yugo", (.022, .036, .20), arc, (s*.062, 0, Z + .49), (0, -s*6, 0), .004)
cil("puente", .05, .03, arc, (0, 0, Z + .6), bisel=.004, lados=64); cil("vastago", .0135, .42, arc, (0, 0, Z + .62), bisel=.003)
# volante
V = Z + .66
toro("volante", .165, .0145, arc, (0, 0, V + .012), b=32)
torno("maza", [(0, -.022), (.034, -.022), (.036, -.018), (.032, .02), (.028, .024), (0, .024)], arc, (0, 0, V))
for k in range(5):
    a = 72*k + 10; tubo("rayo", [(.025, 0, 0), (.07, 0, .004), (.12, 0, .014), (.163, 0, .012)], .0095, arc, (0, 0, V), (0, 0, a), radios=[1.25, 1.05, .9, 1])
# soportes
for x in (-.14, .14): caja("pata", (.05, .20, .19), arc, (x, 0, .105), bisel=.006); caja("zapata", (.10, .28, .022), arc, (x, 0, .011), bisel=.004)
area("principal", (-1.9, -.55, 1.5), (0, 0, .45), 150, (.7, .7), K=5000)
area("contra", (1.3, 1.3, 1.3), (0, 0, .55), 30, (.3, 1.4), K=6800)
camara((2.10, -3.45, 1.75), (0.0, 0, .47), 72)
render("arcilla")
