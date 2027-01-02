"""Mide: (1) cuantos W pide una luz de area segun la distancia; (2) que hace cada transformacion de vista con valores conocidos."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
TMP = ARGS[2]; ARGS[:] = ["100", "64", TMP]
def lee(exr=False):
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load(TMP + (".exr" if exr else ".png"), check_existing=False); im.colorspace_settings.name = "Non-Color"
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def prep(exr):
    s = bpy.context.scene; s.render.image_settings.media_type = "IMAGE"; s.render.image_settings.file_format = "OPEN_EXR" if exr else "PNG"; s.render.filepath = TMP + (".exr" if exr else ".png"); return s
print("LUZ  radiancia medida sobre gris de albedo 0.18 (0.18 = expuesto)")
for nombre, f in (("area 10*d^2 W, d=1 m, 0.3 m", lambda: area("l", (0, 0, 1), (0, 0, 0), 10, (.3, .3))), ("area 10*d^2 W, d=3 m, 0.3 m", lambda: area("l", (0, 0, 3), (0, 0, 0), 90, (.3, .3))), ("area 10*d^2 W, d=1 m, 1.5 m (grande)", lambda: area("l", (0, 0, 1), (0, 0, 0), 10, (1.5, 1.5))), ("sol 3.14", lambda: sol(90, 0, math.pi)), ("mundo 1.0", None)):
    nueva("Standard", res=(32, 32), mundo="#FFFFFF", fuerza=0 if f else 1); plano("p", 20, 20, mat("g", (.18,)*3, 1, Specular_IOR_Level=0)); f and f(); camara((0, -.6, .6), (0, 0, 0), 300); prep(True); print(f"  {nombre}: {lee(True)[12:20, 12:20, 1].mean():.3f}")
print("VISTA  entrada lineal -> salida sRGB 0-255")
V = [(.02,)*3, (.18,)*3, (.5,)*3, (.8,)*3, (1,)*3, (2,)*3, (4,)*3, (16,)*3, hexa("#E4572E"), tuple(4*x for x in hexa("#E4572E")), hexa("#1D4E9E")]
for v, lk in (("Standard", "None"), ("AgX", "None"), ("AgX", "AgX - Medium High Contrast"), ("AgX", "AgX - High Contrast"), ("Filmic", "None"), ("Khronos PBR Neutral", "None")):
    s = nueva(v, lk, res=(len(V)*8, 8), mundo="#000000", fuerza=0); s.cycles.use_denoising = False
    for i, c in enumerate(V):
        m = bpy.data.materials.new("e"); N = m.node_tree.nodes; e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); m.node_tree.links.new(e.outputs[0], N["Material Output"].inputs[0]); plano("p", 1, 1, m, (i + .5 - len(V)/2, 0, 0))
    camara((0, 0, 5), (0, 0, 0), orto=len(V)); prep(False); a = lee(); o = [a[4, i*8 + 4, :3]*255 for i in range(len(V))]
    print(f"  {v}/{lk}: " + " ".join(f"{x[0]:.0f}" for x in o[:8]) + " | " + " ".join("#%02X%02X%02X" % tuple(int(round(q)) for q in x) for x in o[8:]))
