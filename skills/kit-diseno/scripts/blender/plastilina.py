"""Plastilina: caracol modelado a mano. Huellas (ruido estirado), volumen irregular, subsuperficie corta."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
random.seed(5)
nueva("AgX", "AgX - Medium High Contrast", exp=.35, muestras=160, mundo="#FFF3E2", fuerza=.35, rebotes=8)
def plasti(n, c):
    m = mat(n, c, .52, Subsurface_Weight=.25, Subsurface_Radius=(1, .6, .4), Subsurface_Scale=.004, Specular_IOR_Level=.35)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; t = nodo(m, "ShaderNodeTexCoord")
    # huella = bandas finas deformadas, visibles solo por manchas; + abolladuras grandes
    w = nodo(m, "ShaderNodeTexWave", wave_type="RINGS"); w.inputs["Scale"].default_value = 62; w.inputs["Distortion"].default_value = 9; w.inputs["Detail"].default_value = 1; w.inputs["Detail Scale"].default_value = .6
    z = nodo(m, "ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 16
    rp = nodo(m, "ShaderNodeMapRange"); rp.inputs["From Min"].default_value = .52; rp.inputs["From Max"].default_value = .66
    mu = nodo(m, "ShaderNodeMath", operation="MULTIPLY"); g = nodo(m, "ShaderNodeTexNoise"); g.inputs["Scale"].default_value = 26; g.inputs["Detail"].default_value = 3
    b1 = nodo(m, "ShaderNodeBump"); b1.inputs["Strength"].default_value = .35; b1.inputs["Distance"].default_value = .0012
    b2 = nodo(m, "ShaderNodeBump"); b2.inputs["Strength"].default_value = .55; b2.inputs["Distance"].default_value = .006
    for q in (w, z, g): une(m, t.outputs["Object"], q.inputs["Vector"])
    une(m, z.outputs[0], rp.inputs[0]); une(m, w.outputs[1], mu.inputs[0]); une(m, rp.outputs[0], mu.inputs[1]); une(m, g.outputs[0], b2.inputs["Height"])
    une(m, mu.outputs[0], b1.inputs["Height"]); une(m, b2.outputs[0], b1.inputs["Normal"]); une(m, b1.outputs[0], p.inputs["Normal"])
    return m
tex = bpy.data.textures.new("abolla", "CLOUDS"); tex.noise_scale = .11
def amasa(o, f=.012):
    """Ningun volumen hecho a mano es perfecto: desplaza la malla de verdad, no solo el sombreado."""
    if o.type == "CURVE":
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n = bpy.data.objects.new(o.name, me); bpy.context.scene.collection.objects.link(n); n.matrix_world = o.matrix_basis.copy(); bpy.data.objects.remove(o); o = n; me.shade_smooth()
    d = o.modifiers.new("amasado", "DISPLACE"); d.texture = tex; d.strength = f; d.texture_coords = "LOCAL"; d.mid_level = .5; return o
verde, rosa, crema, morado, blanco, negro, ama, rojo = (plasti(*x) for x in (("verde", "#8DBF5A"), ("concha", "#EE7B6C"), ("cuerpo", "#F3CF9A"), ("raya", "#7A5BA6"), ("blanco", "#F5F0E6"), ("negro", "#26222B"), ("amarillo", "#F5B93A"), ("rojo", "#D9483B")))
ciclorama(mat("fondo", "#8FC7C9", .9), 8, 2.0, 4, 1.0, -4)
amasa(ico("pasto", .62, verde, (0, 0, -.01), 6, (1.25, .85, .13)), .05)
# cuerpo: un churro grueso que sube en el cuello
amasa(tubo("cuerpo", [(.60, 0, .11), (.50, 0, .12), (.25, 0, .15), (-.05, 0, .15), (-.34, 0, .16), (-.50, 0, .26), (-.545, 0, .42), (-.57, 0, .52), (-.58, 0, .56)], .10, crema, radios=[.05, .45, .9, 1.1, 1.1, 1.0, 1.05, .9, .1]), .012)
# concha: dos churros enrollados juntos en espiral, de afuera hacia el centro
for c, fase, y in ((rosa, 0, 0), (morado, 180, 0)):
    pts, rs = [], []
    for k in range(60):
        t = k/59; a = R(-95 + fase + t*900); r = .265*(1 - t)**.85 + .012; pts.append((r*math.cos(a), y - .05*t, r*math.sin(a))); rs.append((.30 if k == 0 else 1)*(1 - .55*t))
    for lado in (1, -1): amasa(tubo("concha", [(x, lado*(yy - .055), zz) for x, yy, zz in pts], .068, c, (.10, 0, .50), radios=rs, res=6), .010)
for lado in (1, -1): amasa(esf("centro_concha", .05, morado, (.10, lado*-.115, .50), (1, .5, 1)), .006)
amasa(esf("relleno", .27, rosa, (.10, 0, .50), (1, .34, 1)), .01)
for s in (-1, 1):     # cara
    amasa(tubo("antena", [(0, 0, 0), (-.01, s*.01, .07), (-.03, s*.03, .15), (-.045, s*.045, .2)], .022, crema, (-.56, s*.045, .55), radios=[1.2, 1, .9, .8]), .004)
    amasa(esf("ojo", .052, blanco, (-.612, s*.098, .775)), .004); amasa(esf("pupila", .024, negro, (-.645, s*.118 - .022, .783), (1, 1, 1)), .002); amasa(esf("chapita", .026, rosa, (-.640, s*.075, .455), (.35, 1, .8)), .002)
tubo("sonrisa", [(-.640, -.075, .495), (-.672, -.05, .468), (-.684, 0, .455), (-.672, .05, .468)], .0085, negro, radios=[.5, 1, 1, .5])
def flor(x, y, h, c):
    amasa(tubo("tallo", [(0, 0, -.07), (.01, 0, h*.5), (0, .01, h)], .017, verde, (x, y, .05)), .004)
    for k in range(5): amasa(esf("petalo", .05, c, (x + .058*math.cos(R(72*k)), y - .01, .05 + h + .058*math.sin(R(72*k))), (1, .45, 1)), .006)
    amasa(esf("centro", .036, ama if c != ama else rojo, (x, y - .03, .05 + h), (1, .6, 1)), .004)
flor(.58, .12, .30, blanco); flor(.50, -.24, .17, rojo); flor(-.24, .36, .44, ama)
for x, y, s in ((-.62, -.28, .05), (-.52, -.34, .035), (.38, -.42, .045)): amasa(esf("piedrita", s, morado if x > 0 else ama, (x, y, .05), (1.2, 1, .75)), .01)
area("principal", (-1.6, -1.5, 2.1), (0, 0, .35), 92, (1.2, 1.2), K=5200); area("contra", (1.5, 1.1, 1.5), (0, 0, .4), 42, (.6, 1.2), K=6500)
camara((-1.15, -3.35, 1.15), (.02, 0, .385), 70, f=8, foco=(-.5, -.1, .5))
render("plastilina")
