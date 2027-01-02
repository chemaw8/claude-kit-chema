"""Foto de producto en estudio: radio de bolsillo de plastico blanco, 148 x 82 x 41 mm."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
nueva("AgX", "AgX - Medium High Contrast", exp=0.0, muestras=160, mundo="#FFFFFF", fuerza=.05)
blanco = relieve(mat("abs_blanco", (.72, .70, .66), .38), 900, .06, .0002, rug=.05)
negro = mat("hueco", (.02, .02, .02), .6); gris = mat("gris", (.18, .18, .18), .45)
alu = relieve(mat("aluminio", (.913, .921, .925), .28, 1, Anisotropic=.5), 300, .05, .0001, rug=.06); naranja = mat("acento", "#E8501E", .35)
fondo = mat("papel", (.20, .215, .215), .9)
ciclorama(fondo, 3, .75, 1.6, .35, -1.5)
e = bpy.data.objects.new("radio", None); bpy.context.scene.collection.objects.link(e); e.location = (0, 0, .0415); e.rotation_euler = (0, 0, R(-24))
L, H, P = .148, .082, .041; f = -P/2
caja("cuerpo", (L, P, H), blanco, bisel=.0055, seg=6, padre=e)
placa("junta", rect(L + .0002, H + .0002, .0056), .0007, negro, (0, .006, 0), (90, 0, 0), padre=e)   # mismo radio que el bisel del cuerpo
# bocina: rejilla de 13 x 13 perforaciones en circulo (una malla por perforacion, datos compartidos)
ref = None
for i in range(-7, 8):
    for j in range(-7, 8):
        if i*i + j*j > 50: continue
        p = (-.035 + i*.0041, f - .00003, j*.0041)
        if ref is None: ref = o = cil("perf", .00125, .0003, negro, p, (90, 0, 0), lados=20, padre=e)
        else:
            o = bpy.data.objects.new("perf", ref.data); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = ref.rotation_euler; o.parent = e
# dial
cil("aro", .0262, .0012, gris, (.036, f - .0002, .004), (90, 0, 0), .0004, lados=128, padre=e)
cil("dial", .0245, .0042, alu, (.036, f - .0021, .004), (90, 0, 0), .0007, 4, lados=128, padre=e)
cil("dedo", .0042, .0006, gris, (.036 + .013, f - .0042, .004 + .009), (90, 0, 0), .0002, lados=48, padre=e)
caja("marca", (.0011, .0006, .0055), naranja, (.036, f - .0001, .0335), bisel=.0002, padre=e)
for k in range(9):
    a = R(-120 + k*30)
    if k != 4: caja("raya", (.0005, .0003, .0026), gris, (.036 + .0295*math.sin(a), f - .00005, .004 + .0295*math.cos(a)), (0, math.degrees(a), 0), padre=e)
for k, m in enumerate((gris, gris, naranja)): cil("boton", .0042, .004, m, (-.05 + k*.0125, 0, H/2 + .0012), bisel=.0008, lados=48, padre=e)
# luz: principal grande lateral-alta, relleno con rebote, contraluz en tira, degradado de fondo
area("principal", (-.55, -.35, .62), (0, 0, .04), 11, (.5, .5), K=5600)
area("relleno", (.75, -.55, .25), (0, 0, .04), .9, (.7, .7), K=5600)
area("contra", (.42, .42, .42), (0, 0, .05), 7, (.08, .6), K=6000)
area("fondo_luz", (0, .15, .9), (0, .75, .35), 3.2, (.5, .2), K=5600)
camara((.02, -.62, .165), (.004, 0, .037), 90, f=11, foco=(0, -.03, .04))
render("producto-estudio")
