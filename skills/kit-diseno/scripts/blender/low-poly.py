"""Low-poly: valle con pinos y rio. Caras planas, paleta cerrada de 12 colores, sombra larga."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
random.seed(7)
nueva("Standard", exp=0.0, muestras=96, mundo="#9CC3DB", fuerza=.55)
cielo("#F6DDB8", "#8FC1D9", .78, 1.0)
C = dict(pasto="#7FA650", pasto2="#98B85A", tierra="#B98A56", roca="#8C8480", roca2="#A59C94", nieve="#F3F1EA", agua="#4FA3B5", pino="#2F6B4F", pino2="#3F8058", tronco="#6B4630", techo="#C4553B", muro="#EFE3CB")
M = {k: mat(k, v, .9) for k, v in C.items()}; M["agua"] = mat("agua", C["agua"], .18)
M["ventana"] = mat("ventana", "#FFD98A", .5, Emission_Color="#FFC35A", Emission_Strength=1.2)
rio = lambda y: 1.1*math.sin(y*.42) + .25*y*.3
def alto(x, y):
    d = abs(x - rio(y)); base = .22*noise.noise((x*.45, y*.45, 3)) + .06
    monte = max(0, (y - 2.2))*.55 * (.65 + .9*noise.noise((x*.38 + 5, y*.3, 1))) + max(0, abs(x) - 4.2)*.45*(1 + noise.noise((x*.5, y*.5, 9)))
    v = min(1, max(0, (d - .32)/.55)); v = v*v*(3 - 2*v)
    return -.28*(1 - v) + (base + max(0, monte))*v
# terreno en triangulos ~0.42 m con vertices movidos: el jitter quita la cuadricula
N = 34; P = []
for j in range(N):
    for i in range(N):
        x = -7 + 14*i/(N-1); y = -5 + 14*j/(N-1)
        if 0 < i < N-1 and 0 < j < N-1: x += random.uniform(-.13, .13); y += random.uniform(-.13, .13)
        P.append((x, y, alto(x, y)))
F = []
for j in range(N-1):
    for i in range(N-1):
        a = j*N + i; q = (a, a+1, a+N+1, a+N); F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (i+j) % 2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
me = bpy.data.meshes.new("terreno"); me.from_pydata(P, [], F); orden = ["pasto", "pasto2", "tierra", "roca", "roca2", "nieve"]
for k in orden: me.materials.append(M[k])
me.update()
for p in me.polygons:       # color por pendiente y altura, una cara = un color
    z, n = p.center.z, p.normal.z
    p.material_index = 5 if z > 2.15 and n > .45 else (3 if random.random() < .6 else 4) if (n < .72 or z > 1.7) else 2 if z < .0 else (0 if random.random() < .6 else 1)
_obj = bpy.data.objects.new("terreno", me); bpy.context.scene.collection.objects.link(_obj)
plano("piso_agua", 14, 14, M["agua"], (0, 2, -.13))
def pino(x, y, h):
    z = alto(x, y) - .03; cil("tronco", .045*h, .35*h, M["tronco"], (x, y, z + .17*h), lados=6)
    m = M[random.choice(("pino", "pino", "pino2"))]; g = random.uniform(0, 360)
    for k, (r, zz, hh) in enumerate(((.34, .48, .52), (.27, .80, .46), (.18, 1.10, .42))):
        cil("copa", r*h, hh*h, m, (x, y, z + zz*h), (random.uniform(-3, 3), random.uniform(-3, 3), g + 30*k), lados=7, r2=.0).data.shade_flat()
puestos = []; casa = (-1.9, .9)
while len(puestos) < 95:
    x, y = random.uniform(-6.6, 6.6), random.uniform(-2.6, 6.5); z = alto(x, y)
    if noise.noise((x*.5, y*.5, 20)) < -.12 or abs(x - rio(y)) < .75 or z > 1.75 or math.dist((x, y), casa) < 1.0 or (abs(x - casa[0] - .25*(casa[1] - y)) < .75 and y < casa[1]) or any(math.dist((x, y), q) < .42 for q in puestos): continue
    puestos.append((x, y)); pino(x, y, random.uniform(.7, 1.15))
for _ in range(26):
    y = random.uniform(-4, 4); x = rio(y) + random.choice((-1, 1))*random.uniform(.38, .8); s = random.uniform(.06, .17)
    ico("roca", s, M[random.choice(("roca", "roca2"))], (x, y, alto(x, y) + s*.3), 1, (1.2, 1, .75), (0, 0, random.uniform(0, 360)), s*.16)
# cabana: el unico rojo de la escena marca el foco
z = alto(*casa) - .02; g = R(-28); e = bpy.data.objects.new("casa", None); bpy.context.scene.collection.objects.link(e); e.location = (*casa, z); e.rotation_euler.z = g
caja("muro", (.72, .52, .42), M["muro"], (0, 0, .21), padre=e)
me = bpy.data.meshes.new("techo"); me.from_pydata([(-.44, -.36, .38), (.44, -.36, .38), (.44, .36, .38), (-.44, .36, .38), (-.44, 0, .76), (.44, 0, .76)], [], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]); me.materials.append(M["techo"]); o = bpy.data.objects.new("techo", me); bpy.context.scene.collection.objects.link(o); o.parent = e
caja("chimenea", (.1, .1, .3), M["roca"], (.2, .12, .7), padre=e); caja("puerta", (.14, .02, .26), M["tronco"], (.16, -.262, .13), padre=e); caja("ventana", (.15, .02, .13), M["ventana"], (-.15, -.262, .24), padre=e)
sol(24, 245, 3.6, 1.5, K=4300)
camara((.9, -8.6, 3.5), (-.15, 1.6, .75), 42)
render("low-poly")
