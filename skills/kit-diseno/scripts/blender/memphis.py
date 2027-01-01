"""Memphis en 3D: patrones planos contra volumen, garabato, pastel + negro + un acido. Todo opaco, sin brillo."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
random.seed(4)
nueva("Standard", exp=0.0, muestras=128, mundo="#FFF6F2", fuerza=.52, rebotes=6)
p = lambda n, c, r=.5: mat(n, c, r)
rosa, menta, ama, cor, lila, negro, blanco, azul = p("rosa", "#F6A9BE"), p("menta", "#7FD1C0"), p("amarillo", "#F9CF3A"), p("coral", "#F2654E"), p("lila", "#B9A3E3"), p("negro", "#17161B"), p("blanco", "#F7F3EC"), p("azul", "#3A62D8")
def patron(n, tipo, a, b, esc, coord="Object", rot=(0, 0, 0)):
    """Dos tonos con corte duro: rayas, puntos (reticula), damero o confeti (terrazo)."""
    m = mat(n, a, .5); t = nodo(m, "ShaderNodeTexCoord"); mp = nodo(m, "ShaderNodeMapping"); mp.inputs["Rotation"].default_value = [R(x) for x in rot]; une(m, t.outputs[coord], mp.inputs[0]); pr = m.node_tree.nodes["Principled BSDF"]
    if tipo == "rayas": x = nodo(m, "ShaderNodeTexWave", wave_profile="SIN"); x.inputs["Scale"].default_value = esc; sal = x.outputs[1]; u = .5
    elif tipo == "damero":
        x = nodo(m, "ShaderNodeTexChecker"); x.inputs["Scale"].default_value = esc; sal = x.outputs[1]; u = .5
    else: x = nodo(m, "ShaderNodeTexVoronoi"); x.inputs["Scale"].default_value = esc; x.inputs["Randomness"].default_value = 0 if tipo == "puntos" else 1; sal = x.outputs["Distance"]; u = .30 if tipo == "puntos" else .22
    une(m, mp.outputs[0], x.inputs["Vector"]); g = nodo(m, "ShaderNodeMath", operation="LESS_THAN"); g.inputs[1].default_value = u; une(m, sal, g.inputs[0])
    q = nodo(m, "ShaderNodeMix", data_type="RGBA"); A, B = [i for i in q.inputs if i.type == "RGBA"]; A.default_value = (*col(a), 1); B.default_value = (*col(b), 1); une(m, g.outputs[0], q.inputs["Factor"]); une(m, [o for o in q.outputs if o.type == "RGBA"][0], pr.inputs["Base Color"]); return m
rayas, puntos, damero = patron("rayas", "rayas", "#F7F3EC", "#17161B", 3.2), patron("puntos", "puntos", "#F7F3EC", "#17161B", 9), patron("damero", "damero", "#F7F3EC", "#17161B", 8)
plano("piso", 30, 30, rosa); plano("pared", 30, 12, menta, (0, 2.0, 6), (90, 0, 0))
# confeti del muro: figuras reales pegadas a 1 cm, no textura: asi proyectan sombra
def garabato(x, z, e=1, c=negro, r=.035, n=4, rot=0, y=1.95): return tubo("garabato", [(k*.12*e, 0, (.11 if k % 2 else -.11)*e) for k in range(n*2)], r*e, c, (x, y, z), (0, rot, 0), radios=[.7] + [1]*(n*2 - 2) + [.7])
for x, z, e, c, rt in ((-2.5, 2.75, .8, negro, 20), (-1.0, 3.05, .7, cor, -15), (1.75, 2.95, .8, negro, 35), (2.45, 1.75, .7, ama, -30), (-2.65, 1.35, .7, ama, 60)): garabato(x, z, e, c, rot=rt)
for x, z, c, rt in ((-1.7, 2.2, rosa, 10), (.9, 3.15, blanco, 50), (2.5, 2.45, rosa, 25), (-2.2, .75, blanco, 70)): placa("triangulo", [(-.13, -.1), (.13, -.1), (0, .14)], .03, c, (x, 1.96, z), (90, rt, 0), .003)
for x, z, rt in ((-.35, 2.75, 30), (1.35, 2.35, -20), (-2.95, 2.1, 0), (2.9, 3.05, 60)): [caja("cruz", d, negro, (x, 1.96, z), (0, rt, 0), .004) for d in ((.24, .03, .05), (.05, .03, .24))]
# escenario
cil("tarima", 1.05, .30, blanco, (-.95, .25, .15), bisel=.01, lados=128); cil("tapa", 1.06, .05, blanco, (-.95, .25, .325), bisel=.012, lados=128)
for k in range(56):       # puntos como geometria: una reticula 3D cortada por un cilindro sale irregular
    a = 2*math.pi*(k + .5*(k % 2))/28
    cil("punto", .038, .006, negro, (-.95 + 1.051*math.cos(a), .25 + 1.051*math.sin(a), .09 if k % 2 else .20), (0, 90, math.degrees(a)), lados=32)
caja("bloque", (1.35, .9, .8), damero, (1.05, .55, .4), bisel=.008); caja("bloque_tapa", (1.42, .97, .07), ama, (1.05, .55, .835), bisel=.012)
placa("arco", arco(.62, 0, 180) + [(-.62, -.55)] + [(-.34, -.55)] + arco(.34, 180, 0) + [(.34, -.55), (.62, -.55)], .34, cor, (1.05, .75, 1.42), (90, 0, 0), .012)
for r, c in ((.52, lila),): esf("bola", .30, c, (1.05, .42, 1.17), sub=96)
torno("totem1", [(0, 0), (.34, 0), (.34, .05), (.10, .42), (.10, .46), (0, .46)], azul, (-1.15, .35, .35), suave=30); esf("totem2", .27, ama, (-1.15, .35, 1.03), sub=96)
cil("totem3", .40, .10, rayas, (-1.15, .35, 1.32), bisel=.01, lados=128); torno("totem4", [(0, 0), (.30, 0), (0, .58)], cor, (-1.15, .35, 1.37), suave=30); esf("totem5", .09, negro, (-1.15, .35, 1.98))
toro("dona", .25, .095, lila, (-.42, -.28, .445), a=96, b=32); cil("columna", .17, 1.75, rayas, (.05, 1.0, .875), lados=96, bisel=.008); esf("remate", .24, cor, (.05, 1.0, 1.93), sub=96)
tubo("gusano", [(k*.17, (.17 if k % 2 else -.17), .075) for k in range(9)], .075, azul, (.60, -.72, 0), radios=[.8] + [1]*7 + [.8])
placa("escalera", [(0, 0), (.9, 0), (.9, .2), (.6, .2), (.6, .4), (.3, .4), (.3, .6), (0, .6)], .5, blanco, (1.95, -.05, 0), (90, 0, 0), .006); esf("canica", .11, cor, (2.1, -.3, .71)); esf("canica", .15, negro, (-2.15, -.25, .15)); caja("cubito", (.3, .3, .3), menta, (-1.95, -.85, .15), (0, 0, 28), .01)
sol(44, 218, 2.1, 2.0)
camara((-.35, -9.6, 2.35), (.02, .3, 1.36), 62)
render("memphis")
