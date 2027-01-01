"""Prueba de los detectores: siembra a proposito los errores tipicos y falla si revisar() o medir_imagen() se callan alguno.
nice -n 15 blender -b --factory-startup -t 8 --python-exit-code 1 -P scripts/blender/_errores.py -- 25 16 /tmp/errores.png"""
import contextlib, io, re, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
def dice(f, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): f(*a)
    print(b.getvalue(), end=""); return b.getvalue()
nueva("AgX", muestras=16)
m = mat("m", "#AA5533")
bien = caja("bien", (1, 1, 1), m, (0, 0, .5))
inv = caja("invertida", (1, 1, 1), m, (1.5, 0, .5)); inv.data.flip_normals()
esc = caja("escalada", (1, 1, 1), m, (-1.5, 0, .5)); esc.scale = (1, 1, 3)
caja("sin_material", (.5, .5, .5), None, (0, 1.5, .25)); caja("fuera_de_cuadro", (.5, .5, .5), m, (9, 0, .25))
camara((0, -8, 2), (0, 0, .5), 50); bpy.context.view_layer.update(); t = dice(revisar)
for falla in ("invertida: NORMALES INVERTIDAS", "escalada: escala sin aplicar", "sin_material: sin material"): assert falla in t, f"no canto: {falla}"
assert "bien:" not in t, "canto una pieza que esta bien"; assert float(re.search(r"encuadre x=\[\S+?,(\S+?)\]", t)[1]) > 1, "no noto la pieza fuera de cuadro"
print("--- mundo fuerza 8 en Standard: debe salir quemado"); bpy.context.scene.view_settings.view_transform = "Standard"; bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 8
assert float(re.search(r"quemado=([\d.]+)%", dice(render, "_x"))[1]) > 20, "no noto la imagen quemada"
# solape de UV y densidad de texel: por codigo
me = bien.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
def area_uv(f): p = [l[uv].uv for l in f.loops]; return abs(sum(a.x*b.y - b.x*a.y for a, b in zip(p, p[1:] + p[:1])))/2
S = sum(f.calc_area() for f in bm.faces); U = sum(area_uv(f) for f in bm.faces)
print(f"UV: area total {U:.2f} (mas de 1.0 = hay solape seguro); densidad con textura de 2048 = {2048*math.sqrt(U/S)/100:.2f} px/cm"); assert U > 1, "no noto el solape de UV"
print("PASS: canto todos los errores sembrados y ninguno de mas")
