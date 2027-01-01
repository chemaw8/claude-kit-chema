"""Isometrico / diorama: taller de bombas en corte, base de 3.2 x 3.2 m, camara ortografica a 35.264 grados."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
random.seed(3)
nueva("AgX", "AgX - Base Contrast", exp=.55, muestras=160, mundo="#DCE8F2", fuerza=.45, rebotes=8)
cielo("#E3DDD2", "#E3DDD2", fuerza=.75)
m = lambda n, c, r=.6, me=0, **k: mat(n, c, r, me, **k)
piso, losa, muro, zoc = relieve(m("concreto", "#A9A69D", .8), 9, .15, .01, rug=.1), m("losa", "#5B5A57", .85), m("muro", "#D9CDB4", .85), m("zoclo", "#4E8C8C", .55)
mad, mad2, met, osc = m("madera", "#B08A60", .55), m("madera2", "#8A6848", .6), m("metal", (.56, .57, .58), .35, 1), m("oscuro", "#2B2E31", .5)
rojo, ama, verde, tela, pap = m("rojo", "#C4412B", .4), m("amarillo", "#E5A823", .45), m("verde", "#6F9468", .6), m("lona", "#4A7288", .9), m("papel", "#F2EDDF", .9)
foco = m("foco", "#FFD79A", .5, Emission_Color="#FFC377", Emission_Strength=14); vid = m("vidrio", "#BFE3EA", .1, Emission_Color="#CFEAF2", Emission_Strength=1.1)
B = 3.2; H = 2.0; g = .12; h = B/2
caja("losa", (B, B, .22), losa, (0, 0, -.13), bisel=.02); caja("piso_taller", (B - .04, B - .04, .03), piso, (0, 0, -.006), bisel=.006)
# muros en corte, la ventana y la puerta son huecos reales
def muro_(n, huecos, rot, loc): placa(n, [(-h, 0), (h, 0), (h, H), (-h, H)], g, muro, loc, rot, huecos=huecos)
muro_("muroA", [[(-.55, .95), (.55, .95), (.55, 1.65), (-.55, 1.65)]], (90, 0, 0), (0, h - g/2, 0))
muro_("muroB", [[(-1.2, .02), (-.45, .02), (-.45, 1.6), (-1.2, 1.6)]], (90, 0, 90), (-h + g/2, 0, 0))
caja("remate", (B, g + .02, .04), losa, (0, h - g/2, H + .02), bisel=.006); caja("remate", (g + .02, B, .04), losa, (-h + g/2, 0, H + .02), bisel=.006)
caja("zocloA", (B - g, .012, .62), zoc, (g/2, h - g - .006, .32), bisel=.003); caja("zocloB", (.012, 1.95, .62), zoc, (-h + g + .006, .49, .32), bisel=.003)
for x in (-.55, 0, .55): caja("marco", (.045, .07, .74), osc, (x, h - g/2 - .03, 1.3), bisel=.005)
for z in (.95, 1.3, 1.65): caja("marco", (1.14, .07, .045), osc, (0, h - g/2 - .03, z), bisel=.005)
plano("cristal", 1.1, .7, vid, (0, h - .03, 1.3), (90, 0, 0)); caja("puerta", (.05, .74, 1.56), verde, (-h + .03, -.825, .80), bisel=.008); esf("perilla", .025, met, (-h + .09, -.53, .8))
# banco de trabajo
bx, by = .15, h - g - .33
caja("cubierta", (1.7, .58, .06), mad, (bx, by, .78), bisel=.008); caja("entrepano", (1.55, .48, .03), mad2, (bx, by, .22), bisel=.005)
for x in (-.78, .78):
    for y in (-.22, .22): caja("pata", (.07, .07, .75), mad2, (bx + x, by + y, .385), bisel=.006)
caja("tornillo_base", (.16, .2, .1), osc, (bx - .62, by - .12, .86), bisel=.01); caja("mordaza", (.18, .05, .09), met, (bx - .62, by - .24, .93), bisel=.006); cil("manija", .01, .24, met, (bx - .62, by - .32, .88), (0, 90, 0), .002)
for k, (c, a) in enumerate(((rojo, .13), (ama, .10), (tela, .16))): cil("lata", .048, a, c, (bx + .45 + k*.115, by + .12, .81 + a/2), bisel=.005)
caja("caja_h", (.34, .18, .15), rojo, (bx + .02, by - .02, .885), (0, 0, 12), .012); cil("asa", .01, .2, met, (bx + .02, by - .02, .985), (0, 90, 12), .002)
plano("plano", .36, .26, pap, (bx + .45, by - .13, .813), (0, 0, -14))
for k in range(3): caja("cajon", (.30, .32, .2), (ama, mad, tela)[k], (bx - .5 + k*.42, by, .34), (0, 0, (-3, 5, 0)[k]), .008)
# tablero de herramientas y repisa en el muro B
caja("tablero", (.03, 1.05, .62), mad2, (-h + g + .02, .55, 1.3), bisel=.005)
for k, L in enumerate((.34, .29, .25, .21, .18)):
    y = .18 + k*.17; caja("llave", (.014, .03, L), met, (-h + g + .045, y, 1.3), bisel=.004)
    for s in (-1, 1): toro("boca", .026, .009, met, (-h + g + .045, y, 1.3 + s*(L/2 + .015)), (0, 90, 0), 24, 10)
# bomba: el heroe, con tuberia roja que sale por el muro
px, py = .55, -.35
caja("bancada", (1.15, .55, .09), osc, (px, py, .055), bisel=.012)
cil("motor", .17, .46, zoc, (px + .26, py, .33), (0, 90, 0), .018, lados=64)
for k in range(9): toro("aleta", .17, .009, zoc, (px + .10 + k*.04, py, .33), (0, 90, 0), 64, 8)
caja("pie", (.34, .30, .12), zoc, (px + .26, py, .145), bisel=.01); cil("flecha", .035, .22, met, (px - .06, py, .33), (0, 90, 0))
toro("voluta", .15, .085, rojo, (px - .25, py, .33), (0, 90, 0), 64, 24); cil("tapa", .13, .17, rojo, (px - .25, py, .33), (0, 90, 0), .015, lados=64); cil("brida", .12, .035, rojo, (px - .25, py + .15, .66), bisel=.005)
for k in range(6): cil("perno", .012, .06, met, (px - .25 + .09*math.cos(k*1.047), py + .15 + .09*math.sin(k*1.047), .67), lados=6)
def tuberia(pts, r, c):
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); o = cil("tubo", r, (b - a).length, c, (a + b)/2, lados=32); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    for p in pts[1:-1]: esf("codo", r*1.22, c, p)
tuberia([(px - .25, py + .15, .45), (px - .25, py + .15, 1.18), (-1.0, py + .15, 1.18), (-1.0, h - .3, 1.18), (-1.0, h - .3, 2.12)], .05, rojo)
cil("cople", .075, .05, met, (-.35, py + .15, 1.18), (0, 90, 0), .006); cil("reloj", .075, .04, pap, (px - .25, py + .05, .95), (90, 0, 0), .006); toro("bisel_reloj", .075, .01, met, (px - .25, py + .03, .95), (90, 0, 0), 48, 10)
# tambos, tapete, escoba, lampara
for x, y, c in ((-.98, -1.28, tela), (-.50, -1.30, ama)):
    cil("tambo", .2, .62, c, (x, y, .32), bisel=.012, lados=64)
    for z in (.12, .32, .52): toro("aro", .2, .012, c, (x, y, z), a=64, b=10)
    cil("tapon", .03, .02, met, (x + .09, y, .64), bisel=.004)
caja("franja", (.07, 1.9, .004), ama, (1.38, -.45, .0115))
cil("cable", .006, .42, osc, (.5, .15, 1.90)); cil("pantalla", .2, .16, verde, (.5, .15, 1.68), r2=.05, bisel=.004); esf("bulbo", .055, foco, (.5, .15, 1.6))
l = bpy.data.lights.new("lamp", "POINT"); l.energy = 9; l.shadow_soft_size = .06; l.use_temperature = True; l.temperature = 2900; o = bpy.data.objects.new("lamp", l); bpy.context.scene.collection.objects.link(o); o.location = (.5, .15, 1.5)
caja("viga", (2.25, .07, .09), mad2, (-h + 1.13, .15, 2.07), bisel=.006)
sol(48, 118, 3.0, 2.5, K=5000)
plano("suelo", 40, 40, m("base", "#D8D0C2", .95), (0, 0, -.241))
# 35.264 = atan(1/raiz(2)): los tres ejes se acortan igual (isometrica verdadera)
d = 12; a = R(35.264); camara((d*math.cos(a)*math.sin(R(45)), -d*math.cos(a)*math.cos(R(45)), d*math.sin(a) + .78), (0, 0, .78), orto=6.9)
render("isometrico")
