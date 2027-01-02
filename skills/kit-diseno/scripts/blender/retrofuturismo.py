"""Retrofuturismo 1968: sala de la era espacial. Sillon esfera, televisor casco, ventanas ovaladas, un solo naranja."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
nueva("AgX", "AgX - Medium High Contrast", exp=.35, muestras=224, mundo="#20242E", fuerza=.10, rebotes=8)
blanco = mat("abs", "#EAEAE4", .22, Coat_Weight=.6, Coat_Roughness=.06); pared = mat("pared", "#DDDDD4", .6); nar = mat("tela_naranja", "#E2571E", .9, Sheen_Weight=.5, Sheen_Roughness=.5); narp = mat("naranja_abs", "#E4581C", .2, Coat_Weight=.6, Coat_Roughness=.05)
alf = mat("alfombra", "#7A3A22", 1.0, Sheen_Weight=.6); relieve(alf, 160, .9, .012, 4); alu = mat("aluminio", (.913, .921, .925), .22, 1); neg = mat("negro", "#17161A", .25, Coat_Weight=.5); cafe = mat("cafe", "#5B2C1C", .5)
panta = mat("pantalla", "#0A1210", .08, Coat_Weight=1.0); tibia = mat("luz_tibia", "#FFE2B8", .5, Emission_Color="#FFC98A", Emission_Strength=7); marte = relieve(mat("planeta", "#D9905A", .95), 2.2, .6, .10, 8)
plano("piso", 9, 8, alf)
# muro con tres ventanas de esquinas muy redondas: hueco + marco + exterior real
V = [(-1.75, 1.62), (0, 1.62), (1.75, 1.62)]; rr = rect(1.18, 1.5, .5, 16)
placa("pared_fondo", [(-4.5, 0), (4.5, 0), (4.5, 3.1), (-4.5, 3.1)], .30, pared, (0, 2.15, 0), (90, 0, 0), huecos=[[(x + a, z + b) for a, b in rr] for x, z in V])
for x, z in V: placa("marco", rect(1.34, 1.66, .58, 16), .16, blanco, (x, 1.99, z), (90, 0, 0), .035, 5, huecos=[rect(1.10, 1.42, .46, 16)[::-1]])
plano("pared_izq", 8, 3.1, pared, (-4.0, -1.5, 1.55), (90, 0, 90)); plano("techo", 9, 8, blanco, (0, 0, 3.1), (180, 0, 0))
for k in range(5): cil("plafon", .24, .05, tibia, (-2.8 + k*1.4, .9, 3.08), lados=64); toro("aro_plafon", .26, .035, blanco, (-2.8 + k*1.4, .9, 3.07), a=64, b=16)
# exterior: planeta, luna y estrellas
esf("planeta", 6, marte, (3.6, 42, 4.2), sub=160); esf("luna", 1.5, mat("luna", "#CFC8BE", .95), (-8.6, 40, 7.0), sub=64).visible_shadow = False; est = mat("estrella", "#FFFFFF", .5, Emission_Color="#FFFFFF", Emission_Strength=6)
random.seed(8)
for _ in range(170): ico("estrella", random.choice((.04, .06, .09)), est, (random.uniform(-26, 26), 70, random.uniform(-6, 24)), 1)
# sillon esfera: cascaron de revolucion de doble pared, con la boca inclinada hacia la camara
a0 = 52; Re, Ri = .60, .565; perf = [(Re*math.sin(R(a)), -Re*math.cos(R(a))) for a in range(0, 180 - a0 + 1, 4)]; bord = [(Re*math.sin(R(a0)), Re*math.cos(R(a0)))]; dentro = [(Ri*math.sin(R(a)), -Ri*math.cos(R(a))) for a in range(180 - a0, -1, -4)]
e = bpy.data.objects.new("sillon", None); bpy.context.scene.collection.objects.link(e); e.location = (-.95, .35, .86); e.rotation_euler = (R(72), 0, R(24))
torno("cascaron", perf + [(.60*math.sin(R(a0)) - .008, .6*math.cos(R(a0)) + .012)] + dentro, blanco, padre=e, lados=128, suave=50); torno("forro", [(r*.985, z*.985) for r, z in dentro], nar, padre=e, lados=128)
c = bpy.data.objects.new("cojines", None); bpy.context.scene.collection.objects.link(c); c.location = (-.95, .35, .86); c.rotation_euler.z = R(24)
def cojin(n, d, loc, rot):
    o = caja(n, d, nar, loc, rot, padre=c); m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 4; m.subdivision_type = "CATMULL_CLARK"
    at = o.data.attributes.new("crease_edge", "FLOAT", "EDGE"); at.data.foreach_set("value", [.42]*len(o.data.edges)); o.data.shade_smooth(); return o
cojin("asiento", (.86, .74, .22), (0, -.10, -.26), (-6, 0, 0)); cojin("respaldo", (.74, .2, .52), (0, .28, .06), (-16, 0, 0)); cojin("almohada", (.46, .15, .24), (0, .13, .07), (-22, 0, 0))
torno("pedestal", [(0, 0), (.36, 0), (.365, .012), (.34, .03), (.14, .055), (.07, .10), (.055, .18), (.075, .25), (.13, .30), (0, .30)], alu, (-.95, .35, 0), suave=60)
# televisor casco sobre pedestal
e2 = bpy.data.objects.new("tv", None); bpy.context.scene.collection.objects.link(e2); e2.location = (1.55, .25, .98); e2.rotation_euler.z = R(-24)
esf("casco", .265, narp, sub=128, padre=e2); esf("visera", .235, panta, (0, -.055, .005), (1, 1, .86), sub=128, padre=e2); toro("bisel_tv", .205, .017, neg, (0, -.170, .003), (90, 0, 0), b=16, padre=e2)
img = mat("imagen", "#9FE8D8", .4, Emission_Color="#8FE3D0", Emission_Strength=1.3)
for k in range(9): z = -.11 + k*.0275; w = 2*math.sqrt(max(0, .145**2 - z*z)); caja("barrido", (w, .004, .016), img, (0, -.292 + .55*z*z + .006, z), padre=e2)
toro("cuello_tv", .15, .03, narp, (0, 0, -.255), padre=e2); cil("antena", .005, .5, alu, (.16, .05, .42), (0, 22, 0), padre=e2); esf("bola_antena", .018, alu, (.253, .05, .652), padre=e2)
torno("mesa_tulipan", [(0, 0), (.30, 0), (.305, .012), (.27, .03), (.10, .07), (.05, .16), (.04, .36), (.06, .54), (.16, .62), (.43, .655), (.44, .668), (.43, .682), (0, .682)], blanco, (1.55, .25, 0), suave=60)
# lampara de arco y mesa baja
tubo("arco_lamp", [(2.75, 1.35, .05), (2.75, 1.35, 1.3), (2.6, 1.2, 2.35), (1.7, .6, 2.72), (.75, .05, 2.45), (.62, -.02, 2.2)], .016, alu, res=24); cil("base_lamp", .2, .09, blanco, (2.75, 1.35, .045), bisel=.015, lados=96)
torno("campana", [(.30, -.02), (.285, .08), (.22, .19), (.10, .255), (.03, .27), (.03, .262), (.095, .247), (.212, .182), (.275, .075), (.292, -.02), (.30, -.02)], narp, (.62, -.02, 1.95)); esf("foco", .075, tibia, (.62, -.02, 2.02))
torno("mesa_baja", [(0, 0), (.22, 0), (.225, .01), (.20, .03), (.09, .09), (.08, .2), (.12, .27), (.40, .30), (.41, .312), (.40, .325), (0, .325)], blanco, (.42, -.32, 0), suave=60)
torno("vaso", [(0, 0), (.045, 0), (.055, .09), (.05, .09), (.04, .008), (0, .008)], narp, (.55, -.42, .326)); esf("florero", .085, cafe, (.28, -.25, .405), (1, 1, .95)); toro("boca_florero", .03, .012, cafe, (.28, -.25, .485), a=48, b=12)
for k in range(3): tubo("tallo", [(.28, -.25, .48), (.27 + k*.02, -.25, .62), (.20 + k*.08, -.25 - k*.01, .78 + .05*(k == 1))], .004, neg); esf("pompon", .034, (tibia, narp, blanco)[k] if k else narp, (.20 + k*.08, -.25 - k*.01, .80 + .05*(k == 1)))
area("principal", (-2.9, -3.4, 2.7), (-.2, .3, .8), 140, (1.8, 1.2), K=6200); area("relleno", (3.2, -3.2, 1.6), (.4, .4, .9), 45, (1.6, 1.6), K=7500)
l = bpy.data.lights.new("bajo_campana", "SPOT"); l.energy = 60; l.spot_size = R(120); l.shadow_soft_size = .08; l.use_temperature = True; l.temperature = 2900; o = bpy.data.objects.new("bajo_campana", l); bpy.context.scene.collection.objects.link(o); o.location = (.62, -.02, 1.92)
sol(20, 292, 2.6, .53, K=5200)
camara((.25, -4.9, 1.32), (.30, .4, 1.22), 33)
render("retrofuturismo")
