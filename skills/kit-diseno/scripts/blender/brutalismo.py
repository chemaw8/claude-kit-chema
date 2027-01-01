"""Brutalismo: biblioteca de concreto aparente. Modulo de 3.6 m, tablas de cimbra de 12 cm, figura humana de 1.75 m."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
random.seed(2)
nueva("AgX", "AgX - Medium High Contrast", exp=.15, muestras=160, mundo="#B9CBE0", fuerza=.42, rebotes=6)
cielo("#D9DEE2", "#8FA6BF", .30, 1.05, .85)
def concreto(n, c, tabla=.12, vertical=False, mancha=.5):
    """Cimbra: ruido estirado a lo largo de la tabla + junta cada `tabla` m + chorreado vertical + tono por tabla."""
    m = mat(n, c, .88, Specular_IOR_Level=.35); p = m.node_tree.nodes["Principled BSDF"]
    t = nodo(m, "ShaderNodeTexCoord"); sx = nodo(m, "ShaderNodeSeparateXYZ"); une(m, t.outputs["Object"], sx.inputs[0])
    def M(op, a, b=0, c_=None):
        q = nodo(m, "ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b, c_)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: une(m, v, q.inputs[i])
        return q.outputs[0]
    def ruido(esc, e, det=5):
        mp = nodo(m, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = e; r = nodo(m, "ShaderNodeTexNoise"); r.inputs["Scale"].default_value = esc; r.inputs["Detail"].default_value = det
        une(m, t.outputs["Object"], mp.inputs[0]); une(m, mp.outputs[0], r.inputs["Vector"]); return r.outputs[0]
    eje = M("ADD", sx.outputs["X"], sx.outputs["Y"]) if vertical else sx.outputs["Z"]
    u = M("DIVIDE", eje, tabla); fr = M("FRACT", u); junta = M("LESS_THAN", M("MINIMUM", fr, M("SUBTRACT", 1, fr)), .05)
    wn = nodo(m, "ShaderNodeTexWhiteNoise", noise_dimensions="1D"); une(m, M("FLOOR", u), wn.inputs["W"])
    veta = ruido(7, (9, 9, .5) if vertical else (.5, .5, 9)); chorro = ruido(1.1, (1.6, 1.6, .10)); nube = ruido(.35, (1, 1, 1), 8)
    v = M("ADD", M("ADD", M("MULTIPLY", M("SUBTRACT", wn.outputs["Value"], .5), .20), M("MULTIPLY", M("SUBTRACT", chorro, .5), mancha*1.5)), M("MULTIPLY", M("SUBTRACT", nube, .5), .7))
    v = M("SUBTRACT", M("ADD", 1, v), M("MULTIPLY", junta, .28))
    h = nodo(m, "ShaderNodeVectorMath", operation="SCALE"); h.inputs[0].default_value = col(c); une(m, v, h.inputs["Scale"]); une(m, h.outputs[0], p.inputs["Base Color"])
    b = nodo(m, "ShaderNodeBump"); b.inputs["Strength"].default_value = .7; b.inputs["Distance"].default_value = .012
    une(m, M("SUBTRACT", M("ADD", M("MULTIPLY", veta, .5), M("MULTIPLY", wn.outputs["Value"], .35)), junta), b.inputs["Height"]); une(m, b.outputs[0], p.inputs["Normal"]); return m
ch, cv, liso = concreto("cimbra_h", (.40, .385, .36)), concreto("cimbra_v", (.37, .355, .335), .15, True), concreto("losa", (.42, .41, .39), 2.4, True, .25)
vid = mat("vidrio", (.015, .02, .024), .06); luz_i = mat("interior", "#FFCF8F", .5, Emission_Color="#FFBE73", Emission_Strength=1.6)
T = 3.6; bz = .02                     # modulo y bisel de arista: 2 cm
plano("piso", 400, 400, liso)
def nivel(z, x0, x1, vuelo, prof=14, alto=2.1, n=None):
    """Franja: cajon de antepecho volado + ventana remetida 1.6 m + costillas a T/2."""
    cx, w = (x0 + x1)/2, x1 - x0
    caja("antepecho", (w, prof + vuelo, alto), ch, (cx, prof/2 - vuelo/2, z + alto/2), bisel=bz, seg=2)
    caja("hueco", (w - .8, prof, 1.9), vid, (cx, prof/2 + 1.6, z + alto + .93), bisel=0)
    k = int(w/(T/2));
    for i in range(k + 1): caja("costilla", (.28, 2.6 + vuelo*.35, 1.94), cv, (x0 + .14 + i*(w - .28)/k, 1.3 - vuelo*.35 + .25, z + alto + .95), bisel=bz, seg=2)
nivel(5.0, -4*T, 3*T, 1.2); nivel(8.95, -4.5*T, 3.5*T, 2.7); nivel(12.9, -5*T, 4*T, 4.2); caja("pretil", (9*T, 18.4, 2.6), ch, (-.5*T, 4.9, 18.1), bisel=bz, seg=2)
for i in range(-4, 4): caja("pilar", (.7, 3.2, 5.05), cv, ((i + .05)*T, 2.0, 2.5), bisel=bz, seg=2)
caja("vestibulo", (6.6*T, 8, 4.6), vid, (-.5*T, 8.5, 2.3)); caja("resplandor", (3.3*T, .1, 2.6), luz_i, (-.9*T, 4.42, 1.3))
for i in range(12): caja("montante", (.09, .16, 2.7), vid, (-.9*T - 1.65*T + i*3.3*T/11, 4.3, 1.35))
# torre de servicios: el vertical ciego que detiene las tres horizontales
caja("torre", (6.4, 8.0, 27), cv, (4.9*T, 2.0, 13.5), bisel=.03, seg=2); caja("torre2", (2.6, 5.0, 30.5), cv, (4.9*T + 4.3, 3.5, 15.25), bisel=.03, seg=2)
for k in range(7): caja("ranura", (.5, .6, 1.9), vid, (4.9*T - 1.9, -1.86, 5 + k*3.1))
for k in range(9): caja("escalon", (16 - k*.0, .42, .16*(9 - k)), liso, (-1.2*T, -2.4 - k*.42 + 0, .08*(9 - k)), bisel=.008, seg=2)
caja("alfarda", (.6, 4.6, 2.2), ch, (-1.2*T + 8.4, -4.0, 1.1), bisel=bz); caja("jardinera", (7.5, 2.4, .9), ch, (3.2*T, -7.5, .45), bisel=bz)
def persona(x, y, rot=0, z=0, c="#2A2725"):
    m = mat("ropa", c, .9); e = bpy.data.objects.new("persona", None); bpy.context.scene.collection.objects.link(e); e.location = (x, y, z); e.rotation_euler.z = R(rot)
    torno("abrigo", [(0, .45), (.20, .45), (.21, .8), (.19, 1.1), (.225, 1.36), (.17, 1.46), (.06, 1.5), (0, 1.5)], m, lados=24, padre=e); esf("cabeza", .105, mat("piel", "#8A5A44", .6), (0, 0, 1.64), (.85, 1, 1.15), padre=e)
    for s in (-1, 1): cil("pierna", .065, .8, m, (s*.09, s*.13, .42), (s*13, 0, 0), padre=e); cil("brazo", .05, .62, m, (s*.24, -s*.04, 1.1), (-s*10, s*6, 0), padre=e)
persona(-7.2, -12.5, 70); persona(4.8, -9.3, -60, c="#7A2E22"); persona(5.5, -9.0, -60, c="#3B4450")
sol(33, 242, 4.6, .53, K=4700)
c = camara((-15.5, -33, 1.65), (-15.5 + 14.2, 0, 1.65), 24); c.data.shift_y = .215        # camara a nivel + desplazamiento = verticales rectas
render("brutalismo")
