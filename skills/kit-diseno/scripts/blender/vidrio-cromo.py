"""Vidrio y cromo Y2K: destello de cuatro puntas cromado, toro de vidrio con dispersion, gotas de metal. Lo que se ve es el ENTORNO."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
from _comun import _bm as _bm_
s = nueva("AgX", "AgX - Medium High Contrast", exp=.25, muestras=256, mundo="#FFFFFF", fuerza=1, rebotes=14)
s.cycles.transmission_bounces = 12; s.cycles.glossy_bounces = 6; s.cycles.adaptive_threshold = .015
cromo = mat("cromo", (.80, .81, .83), .03, 1); perla = mat("cromo_lila", (.72, .66, .90), .10, 1)
vidrio = mat("vidrio", (1, 1, 1), 0, 0, Transmission_Weight=1.0, IOR=1.47)
pv = vidrio.node_tree.nodes["Principled BSDF"].inputs
if "Transmission Dispersion Scale" in pv: pv["Transmission Dispersion Scale"].default_value = 1.0; pv["Transmission Dispersion Abbe Number"].default_value = 22      # 5.3+; en 5.2 no existe
# entorno: lo ven los reflejos, no la camara. Bandas claras y oscuras con borde neto = cromo; gris parejo = plastico gris
t = s.world.node_tree; N = t.nodes; L = t.links.new; tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sx.inputs[0])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 1; L(tc.outputs["Generated"], nz.inputs["Vector"])
ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = .35; L(nz.outputs[0], ma.inputs[0]); L(sx.outputs["Z"], ma.inputs[2])
mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.85; mr.inputs["From Max"].default_value = 1.15; L(ma.outputs[0], mr.inputs[0])
rp = N.new("ShaderNodeValToRGB"); cr = rp.color_ramp
paradas = [(0, "#2B1E5C"), (.22, "#6C4BD8"), (.38, "#F3A6E0"), (.475, "#FFF4FB"), (.50, "#120C2E"), (.56, "#1B2A78"), (.66, "#4FA8F2"), (.80, "#E9F7FF"), (1, "#FFFFFF")]
while len(cr.elements) < len(paradas): cr.elements.new(.5)
for e, (x, c) in zip(cr.elements, paradas): e.position = x; e.color = (*hexa(c), 1)
L(mr.outputs[0], rp.inputs[0]); L(rp.outputs[0], N["Background"].inputs[0]); N["Background"].inputs[1].default_value = 1.0
cielo("#F4C6EC", "#8FA8F5", .05, .95, 1.0)
def destello(n, R1, grueso, m, loc, rot=(0, 0, 0), p=.5, lados=256, anillos=40):
    """Astroide |x|^p+|y|^p=1 inflado: el centro gordo cae a filo en las puntas."""
    def f(b):
        polo = [b.verts.new((0, 0, z*grueso)) for z in (1, -1)]; A = [[], []]
        borde = [(math.copysign(abs(math.cos(a))**(2/p), math.cos(a)), math.copysign(abs(math.sin(a))**(2/p), math.sin(a))) for a in (2*math.pi*i/lados for i in range(lados))]
        for k in range(1, anillos + 1):
            u = k/anillos; z = grueso*(1 - u**1.7)**.62
            for lado, sg in ((0, 1), (1, -1)):
                if k == anillos and lado: A[1].append(A[0][-1]); continue
                A[lado].append([b.verts.new((x*u*R1, y*u*R1, sg*z)) for x, y in borde])
        for lado in (0, 1):
            for i in range(lados):
                j = (i+1) % lados; b.faces.new((polo[lado], A[lado][0][i], A[lado][0][j]))
                for q, r in zip(A[lado], A[lado][1:]): b.faces.new((q[i], r[i], r[j], q[j]))
    me = _bm_(n, f); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = [R(a) for a in rot]; return o
destello("destello", 1.28, .30, cromo, (-.35, 0, 1.02), (84, 8, -14), .62)
destello("destello_chico", .40, .10, cromo, (1.52, -.3, 1.86), (88, -6, 12), .62); destello("destello_mini", .22, .06, perla, (-1.72, -.2, .28), (88, 10, 0), .62)
toro("aro", .56, .20, vidrio, (.86, -.55, .72), (68, 12, 24), 160, 64)
# metal liquido: metabolas convertidas a malla
mb = bpy.data.metaballs.new("liquido"); mb.resolution = mb.render_resolution = .022; mb.threshold = .45
for x, y, z, r in ((0, 0, 0, .42), (.36, .03, -.05, .34), (.66, -.02, .04, .25), (-.38, .04, -.07, .30), (-.66, 0, .03, .20), (.98, .02, .13, .17)):
    e = mb.elements.new(); e.co = (x, y, z); e.radius = r
o = bpy.data.objects.new("liquido", mb); bpy.context.scene.collection.objects.link(o); mb.materials.append(perla); o.location = (-.45, -.75, .06); o.rotation_euler = (0, R(-6), 0)
for x, y, z, r, m in ((-1.58, -.1, 1.58, .17, cromo), (1.83, -.1, .55, .12, cromo), (.62, .2, 1.93, .09, perla), (-1.15, -.5, 1.92, .055, cromo)): esf("gota", r, m, (x, y, z), sub=96)
esf("canica", .24, vidrio, (-1.38, -.7, .84), sub=128)
# dos tiras de luz reales: el filo blanco quemado que dice "pulido"
area("tira_izq", (-3.2, -2.2, 2.6), (0, 0, 1), 130, (.25, 3.0)); area("tira_der", (3.0, -2.6, 1.0), (0, 0, 1), 70, (.18, 2.6), color="#BFD8FF")
camara((0, -7.6, 1.0), (.06, 0, 1.0), 63)
render("vidrio-cromo")
