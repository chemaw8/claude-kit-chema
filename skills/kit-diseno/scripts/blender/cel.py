"""Cel / NPR en Cycles por CPU: tonos planos con nodo Raycast (5.1+) y linea con Freestyle. Sin luces ni denoiser."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
s = nueva("Standard", muestras=32, mundo="#F7E7C6", fuerza=1)
s.cycles.use_denoising = False          # el denoiser borra el borde duro entre tonos
cielo("#FBE9C4", "#F2A65E", .15, 1.0)
LUZ = Vector((-.55, -.60, .58)).normalized()
def toon(n, base, sombra, brillo=None, corte=.12, corte2=.93):
    """tono = brillo si N.L > corte2 · base si N.L > corte y nada tapa la luz · sombra en lo demas."""
    m = bpy.data.materials.new(n); t = m.node_tree; N = t.nodes; L = t.links.new; N.remove(N["Principled BSDF"])
    g = N.new("ShaderNodeNewGeometry"); d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = LUZ; L(g.outputs["Normal"], d.inputs[0])
    rc = N.new("ShaderNodeRaycast"); rc.inputs["Direction"].default_value = LUZ; rc.inputs["Length"].default_value = 50
    of = N.new("ShaderNodeVectorMath"); of.operation = "MULTIPLY_ADD"; of.inputs[1].default_value = (.004,)*3; L(g.outputs["Normal"], of.inputs[0]); L(g.outputs["Position"], of.inputs[2]); L(of.outputs[0], rc.inputs["Position"])
    def mate(op, a, b):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    dot = d.outputs["Value"]; libre = mate("SUBTRACT", 1, rc.outputs["Is Hit"]); luz = mate("MULTIPLY", mate("GREATER_THAN", dot, corte), libre); esp = mate("MULTIPLY", mate("GREATER_THAN", dot, corte2), libre)
    def mezcla(f, a, b):
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; A, B = [i for i in q.inputs if i.type == "RGBA"]
        L(f, q.inputs["Factor"]);
        if isinstance(a, tuple): A.default_value = (*a, 1)
        else: L(a, A)
        B.default_value = (*b, 1); return [o for o in q.outputs if o.type == "RGBA"][0]
    c = mezcla(luz, col(sombra), col(base))
    if brillo: c = mezcla(esp, c, col(brillo))
    e = N.new("ShaderNodeEmission"); L(c, e.inputs[0]); L(e.outputs[0], N["Material Output"].inputs[0]); return m
# sombra = tono girado hacia azul/morado, no el mismo color mas oscuro
cuerpo, claro, osc, rojo, ama, hoja, barro, suelo, vid = toon("cuerpo", "#5FB3A8", "#2F6C86", "#B9E6D6"), toon("claro", "#F4E4C1", "#C49A9A", "#FFFFFF"), toon("oscuro", "#4B4A66", "#2C2A48", "#8886A8"), toon("rojo", "#E4572E", "#9C2F4A", "#FFB08A"), toon("amarillo", "#F6B93B", "#C26A3A", "#FFF0B8"), toon("hoja", "#7BB661", "#3A7468", "#CBE88F"), toon("barro", "#D9814E", "#8C4A5C", "#FBC59B"), toon("suelo", "#EFC987", "#B98279"), toon("vidrio", "#FDF3C0", "#F2C879", "#FFFFFF", corte=-.3)
plano("suelo", 60, 60, suelo)
# robot jardinero, 1.5 m
# la silueta manda: superelipse muestreada, no 6 puntos (el contorno delata los quiebres)
torno("torso", [(0, .48)] + [(.19 + .18*max(0, math.cos(R(a)))**.55, .775 + .295*math.copysign(abs(math.sin(R(a)))**.75, a)) for a in range(-90, 91, 5)] + [(0, 1.07)], cuerpo, suave=60)
toro("cinto", .368, .022, osc, (0, 0, .70), b=16); cil("manometro", .095, .05, claro, (.10, -.345, .86), (78, 0, 8), .008); cil("aguja", .008, .07, rojo, (.11, -.377, .872), (70, 40, 8))
for k in range(3): cil("boton", .028, .04, (rojo, ama, claro)[k], (-.20 + k*.075, -.315 - k*.012, .84), (80, 0, -18 + k*7), .006)
cil("cuello", .09, .1, osc, (0, 0, 1.1), bisel=.01)
caja("cabeza", (.50, .38, .34), cuerpo, (0, 0, 1.31), (0, 0, 8), .085, 8); caja("visor", (.40, .06, .19), osc, (.026, -.185, 1.32), (0, 0, 8), .04, 6)
for x in (-.085, .085): cil("ojo", .052, .03, vid, (.03 + x, -.214 + x*.14, 1.325), (90, 0, 8), .006)
for x in (-1, 1): cil("oreja", .075, .06, ama, (x*.27, x*.038, 1.31), (0, 90, 8), .012)
cil("antena", .011, .22, osc, (.10, 0, 1.57)); esf("foco", .042, rojo, (.10, 0, 1.70))
def brazo(pts, r=.045): tubo("brazo", pts, r, osc, res=16)
brazo([(-.34, 0, .93), (-.50, -.02, .92), (-.58, -.14, .80), (-.52, -.34, .74)]); brazo([(.34, 0, .93), (.55, 0, .98), (.66, -.06, 1.12), (.66, -.14, 1.30)])
for p in ((-.36, 0, .93), (.36, 0, .93)): esf("hombro", .085, ama, p)
esf("mano", .07, ama, (-.50, -.38, .74)); esf("mano", .07, ama, (.66, -.15, 1.33))
for x in (-.15, .15): cil("pierna", .055, .34, osc, (x, 0, .36)); caja("bota", (.20, .34, .17), rojo, (x, -.04, .095), bisel=.05, seg=6)
# regadera en la mano alta; maceta con planta
cil("regadera", .11, .19, ama, (.70, -.16, 1.50), (0, 14, 0), .012); tubo("pico", [(.80, -.16, 1.45), (.92, -.17, 1.50), (1.03, -.18, 1.60)], .024, ama); cil("roseta", .055, .03, ama, (1.045, -.18, 1.612), (0, 48, 0), .006); toro("asa", .085, .014, ama, (.67, -.16, 1.62), (90, 0, 0), b=12)
def maceta(x, y, e, hojas):
    torno("maceta", [(0, 0), (.12*e, 0), (.17*e, .24*e), (.195*e, .24*e), (.195*e, .31*e), (.16*e, .31*e), (.155*e, .27*e), (0, .27*e)], barro, (x, y, 0))
    for a, h, inc in hojas:
        o = esf("hoja", .16*e, hoja, (x + .13*e*math.sin(R(inc))*math.cos(R(a)), y + .13*e*math.sin(R(inc))*math.sin(R(a)), .30*e + h*e), (.42, .12, 1.15), (0, inc, a));
    tubo("tallo", [(x, y, .25*e), (x, y, .32*e), (x + .01, y, .45*e)], .014, hoja)
maceta(1.12, -.20, 1.25, [(0, .22, 55), (75, .26, 50), (150, .22, 55), (215, .24, 48), (290, .20, 58), (30, .36, 8)]); maceta(-.55, -.50, .8, [(20, .2, 45), (140, .2, 45), (260, .2, 45), (80, .3, 5)]); maceta(-1.08, .25, 1.0, [(10, .22, 50), (100, .24, 46), (190, .22, 52), (280, .22, 50), (50, .36, 6)])
for x, y, r in ((-1.5, -.3, .05), (.55, -.62, .04), (1.65, .3, .07)): ico("piedra", r, osc, (x, y, r*.5), 2, (1.3, 1, .7))
# linea: silueta gruesa, arista interior delgada
s.render.use_freestyle = True; s.render.line_thickness_mode = "RELATIVE"       # relativa: igual grosor a cualquier resolucion
fs = s.view_layers[0].freestyle_settings; fs.crease_angle = R(135)
def juego(nombre, grosor, **sel):
    ls = fs.linesets.new(nombre); ls.select_by_collection = True; ls.collection = sin_linea; ls.collection_negation = "EXCLUSIVE"
    for a in ("select_silhouette", "select_border", "select_crease", "select_contour", "select_external_contour", "select_material_boundary"): setattr(ls, a, a in sel)
    st = ls.linestyle; st.thickness = grosor; st.color = hexa("#2A1F3D"); st.caps = "ROUND"; return ls
sin_linea = bpy.data.collections.new("sin_linea"); s.collection.children.link(sin_linea); sin_linea.objects.link(bpy.data.objects["suelo"])     # el piso no lleva contorno
for l in list(fs.linesets): fs.linesets.remove(l)
juego("exterior", 4.0, select_external_contour=1); juego("interior", 2.0, select_silhouette=1, select_crease=1, select_border=1)
camara((-.55, -6.2, 1.25), (.03, 0, .83), 66)
render("cel")
