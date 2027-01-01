"""Realista exterior: bosque de coniferas y tanque industrial abandonado, sol bajo con bruma. Arboles de malla real instanciados, pasto con nodos de geometria."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comun import *
from _comun import _bm, _obj
random.seed(21); np.random.seed(21)
s = nueva("AgX", "AgX - Medium High Contrast", exp=.85, muestras=256, mundo="#FFFFFF", fuerza=1, rebotes=6)
s.cycles.volume_bounces = 0; s.cycles.transparent_max_bounces = 4
ELEV, AZ = 27, 292          # sol al fondo-izquierda: contraluz de 3/4
t = s.world.node_tree; sk = t.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"; sk.sun_disc = False; sk.sun_elevation = R(ELEV); sk.sun_rotation = R(AZ); sk.air_density = 1.2; sk.aerosol_density = 2.5
t.links.new(sk.outputs[0], t.nodes["Background"].inputs[0]); t.nodes["Background"].inputs[1].default_value = .20
# ---------- materiales con dos escalas de variacion
def mezcla(n, a, b, esc, rug=(.8, .95), cont=(.42, .58), bump=(30, .5, .02), det=8):
    m = mat(n, a, rug[0]); p = m.node_tree.nodes["Principled BSDF"]; tc = nodo(m, "ShaderNodeTexCoord"); z = nodo(m, "ShaderNodeTexNoise"); z.inputs["Scale"].default_value = esc; z.inputs["Detail"].default_value = det; z.inputs["Roughness"].default_value = .62
    mr = nodo(m, "ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = cont; q = nodo(m, "ShaderNodeMix", data_type="RGBA"); A, B = [i for i in q.inputs if i.type == "RGBA"]; A.default_value = (*col(a), 1); B.default_value = (*col(b), 1)
    rr = nodo(m, "ShaderNodeMapRange"); rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rug; f = nodo(m, "ShaderNodeTexNoise"); f.inputs["Scale"].default_value = bump[0]; f.inputs["Detail"].default_value = 6; bu = nodo(m, "ShaderNodeBump"); bu.inputs["Strength"].default_value = bump[1]; bu.inputs["Distance"].default_value = bump[2]
    for x in (z, f): une(m, tc.outputs["Object"], x.inputs["Vector"])
    une(m, z.outputs[0], mr.inputs[0]); une(m, mr.outputs[0], q.inputs["Factor"]); une(m, [o for o in q.outputs if o.type == "RGBA"][0], p.inputs["Base Color"]); une(m, mr.outputs[0], rr.inputs[0]); une(m, rr.outputs[0], p.inputs["Roughness"]); une(m, f.outputs[0], bu.inputs["Height"]); une(m, bu.outputs[0], p.inputs["Normal"]); return m
suelo = mezcla("suelo", (.060, .042, .026), (.050, .070, .022), .55, (.95, .9), bump=(9, .8, .06)); camino = mezcla("camino", (.085, .066, .048), (.032, .026, .020), .8, (.85, .10), (.50, .60), (14, .5, .03))
corteza = mezcla("corteza", (.085, .060, .044), (.035, .026, .020), 9, bump=(26, .9, .03)); aguja = mezcla("aguja", (.042, .085, .026), (.085, .125, .036), .35, (.55, .65), bump=(1, 0, 0)); seca = mat("rama_seca", (.09, .07, .05), .9)
pasto = mezcla("pasto", (.075, .11, .028), (.17, .14, .055), .5, (.5, .6), bump=(1, 0, 0)); roca = mezcla("roca", (.17, .165, .155), (.055, .075, .030), 1.6, (.85, .95), (.48, .62), (7, .9, .05))
oxido = mezcla("oxido", (.115, .038, .016), (.20, .215, .195), 1.1, (.88, .42), (.50, .57), (34, .45, .006)); tubo_m = mezcla("tubo", (.13, .042, .017), (.055, .022, .013), 3, (.9, .7), bump=(40, .5, .005)); conc = mezcla("concreto", (.28, .27, .25), (.10, .11, .07), .9, (.85, .95), bump=(22, .5, .01))
# ---------- terreno 90 x 90 m con camino hundido
cx = lambda y: 1.5*math.sin(y*.085 + .3) + .2
def z_(x, y):
    d = abs(x - cx(y)); h = 1.1*noise.noise((x*.06, y*.06, 1)) + .28*noise.noise((x*.25, y*.25, 5)) + .05*noise.noise((x*1.1, y*1.1, 2)); k = min(1, max(0, (d - 1.3)/2.2)); k = k*k*(3 - 2*k)
    base = 1.1*noise.noise((cx(y)*.06, y*.06, 1)); surco = -.07*math.exp(-((d - .72)/.20)**2) + .03*noise.noise((x*2.3, y*2.3, 8)); return base*(1 - k) + h*k + (surco - .12)*(1 - k) + .012*max(0, abs(x - cx(y)) - 8)**1.5 + .0035*max(0, y - 34)**2
def malla(n, x0, x1, y0, y1, paso, m, dz=0, cond=None):
    nx, ny = int((x1 - x0)/paso) + 1, int((y1 - y0)/paso) + 1; P = [(x0 + i*paso, y0 + j*paso, 0) for j in range(ny) for i in range(nx)]; P = [(x, y, z_(x, y) + dz) for x, y, _ in P]
    F = [(a, a+1, a+nx+1, a+nx) for j in range(ny-1) for i in range(nx-1) for a in (j*nx + i,) if not cond or cond(*P[a][:2])]; me = bpy.data.meshes.new(n); me.from_pydata(P, [], F); return _obj(n, me, m, suave=180)
terr = malla("suelo", -45, 45, -12, 78, .5, suelo, -.02, lambda x, y: not (abs(x) < 11 and y < 19)); terr2 = malla("suelo_cerca", -12, 12, -10, 20, .12, suelo, 0, lambda x, y: abs(x - cx(y)) > 1.35); malla("suelo_camino", -6, 8, -10, 60, .07, camino, .004, lambda x, y: abs(x - cx(y)) < 1.55 + .25*noise.noise((x*2, y*2, 4)))
# ---------- coniferas: 4 variantes de malla unica (~70 mil triangulos), instanciadas
def conifera(n, h):
    V, F, mi = [], [], []
    def tri(a, b, c, k): i = len(V); V.extend((a, b, c)); F.append((i, i+1, i+2)); mi.append(k)
    def tallo(p, q, r, r2, k, l=5):
        d = (q - p).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); i = len(V)
        for c, rr in ((p, r), (q, r2)): V.extend(c + (u*math.cos(2*math.pi*j/l) + w*math.sin(2*math.pi*j/l))*rr for j in range(l))
        for j in range(l): F.append((i+j, i+(j+1) % l, i+l+(j+1) % l, i+l+j)); mi.append(k)
    r0 = h*.014; ps = [Vector((.10*noise.noise((z*.3, h, 0)), .10*noise.noise((z*.3, h, 9)), z)) for z in np.linspace(-.3, h, 14)]
    for i, (a, b) in enumerate(zip(ps, ps[1:])): tallo(a, b, r0*(1 - i/13.2)*(1.5 if i == 0 else 1), r0*(1 - (i+1)/13.2), 0, 9)
    z = h*.10
    while z < h*.985:
        f = z/h; viva = f > .15; L = (h*.20*(1 - f)**.8 + .12)*random.uniform(.72, 1.12) if viva else random.uniform(.3, 1.1)
        for _ in range(random.randint(3, 5) if viva else random.randint(0, 2)):
            a = random.uniform(0, 2*math.pi); cae = -.40*(1 - f) + .18*f + random.uniform(-.1, .1); d = Vector((math.cos(a), math.sin(a), 0)); p0 = Vector((0, 0, z)); pts = [p0 + d*L*u + Vector((0, 0, L*(cae*u + .22*u*u))) for u in (0, .33, .66, 1)]
            for A, B in zip(pts, pts[1:]): tallo(A, B, .006 + .012*L*.3, .005, 1, 3)
            if not viva: continue
            lat = d.cross(Vector((0, 0, 1)))
            for u in np.arange(.12, 1.0, .075/max(L, .3)*.9):
                k = min(2, int(u*3)); c = pts[k].lerp(pts[k+1], u*3 - k)
                for lado in (-1, 1):       # ramilla lateral con agujas en abanico
                    g = L*.34*(1 - u*.72)*random.uniform(.7, 1.15); e = c + (lat*lado*.84 + d*.54)*g + Vector((0, 0, -.16*g)); nn = max(3, int(g/.026))
                    for q in range(nn):
                        o = c.lerp(e, (q + .5)/nn); dd = (e - c).normalized()
                        for sg in (-1, 1): v = (dd*.62 + dd.cross(Vector((0, 0, 1)))*sg*.78 + Vector((0, 0, random.uniform(-.12, .42)))).normalized()*random.uniform(.065, .105); tri(o - dd*.014, o + dd*.014, o + v, 2)
        z += h*.017*random.uniform(.8, 1.25)
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); [me.materials.append(x) for x in (corteza, seca, aguja)]; me.polygons.foreach_set("material_index", mi); me.update(); print("arbol", n, len(F)); return me
arb = [conifera(f"conifera{i}", h) for i, h in enumerate((13, 15.5, 11, 17))]; TANQUE = (7.4, 19.0); pos = []
def pon(n, me, x, y, e=1, rz=None, dz=0): o = bpy.data.objects.new(n, me); s.collection.objects.link(o); o.location = (x, y, z_(x, y) + dz); o.rotation_euler = (random.uniform(-.03, .03), random.uniform(-.03, .03), random.uniform(0, 6.28) if rz is None else rz); o.scale = (e,)*3; o["instancia"] = 1; return o
def claro(x, y):      # corredores sin arboles hacia el sol: sin ellos el tronco de 15 m tapa todo y el suelo queda negro
    sx_, sy_ = math.sin(R(AZ)), math.cos(R(AZ))
    for (px, py), an in ((TANQUE, 3.0), ((cx(5.5), 5.5), 2.3)):
        u = (x - px)*sx_ + (y - py)*sy_; v = abs((x - px)*sy_ - (y - py)*sx_)
        if 0 < u < 30 and v < an: return True
    return False
for _ in range(4000):
    y = random.uniform(1.5, 76); x = random.uniform(-38, 40)
    if claro(x, y) or abs(x - cx(y)) < 3.0 + .02*y or math.dist((x, y), TANQUE) < 5.6 or (4 < x < 10 and y < 18) or any(math.dist((x, y), q) < 2.5 for q in pos) or abs(x) > 8 + y*.66: continue
    pos.append((x, y)); pon("arbol", random.choice(arb), x, y, random.uniform(.8, 1.15))
    if len(pos) > 420: break
for _ in range(70):      # renuevos: llenan el hueco entre tronco y suelo
    y = random.uniform(3, 45); x = cx(y) + random.choice((-1, 1))*random.uniform(3.2, 14)
    if math.dist((x, y), TANQUE) > 4.2 and not (4 < x < 7 and y < 15): pon("renuevo", random.choice(arb), x, y, random.uniform(.10, .30))
# ---------- pasto y helecho: nodos de geometria escritos por codigo
def mata(n, hojas, alto, ancho, m, abre=.5):
    V, F = [], []
    for _ in range(hojas):
        a = random.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)); l = d.cross(Vector((0, 0, 1)))*ancho; b = d*random.uniform(0, .07); h = alto*random.uniform(.5, 1.1); c = random.uniform(.15, abre); i = len(V)
        for u, w in ((0, 1), (.4, .85), (.75, .55)): p = b + d*h*c*u*u*1.3 + Vector((0, 0, h*(u - .25*c*u*u))); V += [p - l*w, p + l*w]
        V.append(b + d*h*c*1.35 + Vector((0, 0, h*(1 - .38*c)))); F += [(i, i+1, i+3, i+2), (i+2, i+3, i+5, i+4), (i+4, i+5, i+6)]
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new(n, me); return o
def esparce(destino, objs, densidad, semilla, emin, emax):
    c = bpy.data.collections.new("matas"); [c.objects.link(o) for o in objs]        # coleccion NO enlazada a la escena: solo fuente
    g = bpy.data.node_groups.new("esparce", "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); d_ = g.interface.new_socket("Densidad", in_out="INPUT", socket_type="NodeSocketFloat"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new; L = g.links.new; i, o = N("NodeGroupInput"), N("NodeGroupOutput"); dp = N("GeometryNodeDistributePointsOnFaces"); dp.inputs["Seed"].default_value = semilla; ci = N("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = c; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    ip = N("GeometryNodeInstanceOnPoints"); ip.inputs["Pick Instance"].default_value = True; rv = N("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"; rv.inputs[0].default_value = (-.15, -.15, 0); rv.inputs[1].default_value = (.15, .15, 6.28); re = N("FunctionNodeRandomValue"); re.data_type = "FLOAT"; fl = lambda n: [q for q in n.inputs if q.type == "VALUE" and q.enabled]; fl(re)[0].default_value, fl(re)[1].default_value = emin, emax
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .45; mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .42; mr.inputs["From Max"].default_value = .62; mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; jg = N("GeometryNodeJoinGeometry")
    L(nz.outputs[0], mr.inputs[0]); L(mr.outputs[0], mu.inputs[0]); L(i.outputs["Densidad"], mu.inputs[1]); L(mu.outputs[0], dp.inputs["Density"]); L(i.outputs[0], dp.inputs["Mesh"]); L(dp.outputs["Points"], ip.inputs["Points"]); L(ci.outputs[0], ip.inputs["Instance"]); L([q for q in rv.outputs if q.enabled][0], ip.inputs["Rotation"]); L([q for q in re.outputs if q.enabled][0], ip.inputs["Scale"]); L(i.outputs[0], jg.inputs[0]); L(ip.outputs[0], jg.inputs[0]); L(jg.outputs[0], o.inputs[0])
    md = destino.modifiers.new("esparce", "NODES"); md.node_group = g
    if bpy.app.version >= (5, 2, 0): getattr(md.properties.inputs, d_.identifier).value = densidad       # 5.2 cambio esta API
    else: md[d_.identifier] = densidad
esparce(terr2, [mata(f"pasto{k}", 46, .34, .0032, pasto, .8) for k in range(4)], 26, 1, .5, 1.25); esparce(terr, [mata(f"alto{k}", 40, .55, .006, pasto, .9) for k in range(3)], 3.0, 2, .6, 1.3)
# ---------- rocas y tronco caido
def piedra(k):
    def f(b):
        bmesh.ops.create_icosphere(b, subdivisions=5, radius=1)
        for v in b.verts: p = v.co.copy(); v.co *= 1 + .42*noise.noise(p*.9 + Vector((k*7, 0, 0))) + .12*noise.noise(p*3 + Vector((k, 3, 0))) + .03*noise.noise(p*10); v.co.z *= .68
    me = _bm(f"roca{k}", f); me.materials.append(roca); me.shade_smooth(); return me
rs = [piedra(k) for k in range(4)]
for x, y, e in ((-2.5, 3.6, .48), (-3.1, 4.3, .26), (3.4, 8.6, .62), (4.1, 7.6, .30), (-2.6, 11.5, .7), (2.5, 3.0, .15), (-1.9, 2.6, .11)): pon("roca", random.choice(rs), x, y, e, dz=-e*.18)
tr = cil("tronco_caido", .24, 7.5, corteza, (-5.4, 9.2, z_(-5.4, 9.2) + .25), (88, 0, 62), lados=20, r2=.15)
# ---------- tanque de 4.6 x 9 m y tuberia sobre durmientes
tx, ty = TANQUE; zt = z_(tx, ty) - .1; r = 2.3
cil("zapata", 2.75, .7, conc, (tx, ty, zt + .15), bisel=.03, lados=64); torno("tanque", [(0, .5), (r, .5), (r, 9.2), (r - .05, 9.28), (1.2, 9.85), (.35, 10.05), (.35, 10.3), (0, 10.3)], oxido, (tx, ty, zt), lados=128, suave=30)
for k in range(7): toro("costura", r, .035, oxido, (tx, ty, zt + .55 + k*1.44), a=128, b=8)
for k in range(28): a = 2*math.pi*k/28; cil("barandal", .018, 1.0, tubo_m, (tx + 2.22*math.cos(a), ty + 2.22*math.sin(a), zt + 9.75), lados=8)
for z in (9.75, 10.25): toro("pasamanos", 2.22, .022, tubo_m, (tx, ty, zt + z), a=96, b=8)
la = R(218); lx, ly = tx + (r + .18)*math.cos(la), ty + (r + .18)*math.sin(la); tl = Vector((-math.sin(la), math.cos(la), 0))
for sg in (-1, 1): cil("larguero", .022, 9.6, tubo_m, (lx + tl.x*.22*sg, ly + tl.y*.22*sg, zt + 5.3), lados=8)
for k in range(31): cil("peldano", .013, .44, tubo_m, (lx, ly, zt + .8 + k*.3), (90, 0, math.degrees(la)), lados=8)
def tuberia(pts, r, m):
    for a, b in zip(pts, pts[1:]): a, b = Vector(a), Vector(b); o = cil("tubo", r, (b - a).length, m, (a + b)/2, lados=40); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    for p in pts[1:-1]: esf("codo", r*1.12, m, p)
zc = z_(4.6, 8) + .78; P = [(tx - .6, ty - r + .1, zt + 1.5), (tx - .6, ty - 4.0, zt + 1.5), (4.9, ty - 4.9, zc), (4.35, -3, zc - .05)]; tuberia(P, .24, tubo_m)
for y in (12.6, 9.2, 5.8, 2.4):
    u = (y + 3)/(ty - 4.9 + 3); x = 4.35 + .55*u; caja("durmiente", (.62, .34, 1.3), conc, (x, y, zc - .24 - .62), bisel=.02)
    d = cil("brida", .36, .09, tubo_m, (x, y - 1.5, zc), (90, 0, 0), .008, lados=40); [cil("perno", .022, .16, tubo_m, (x + .305*math.cos(k*.785), y - 1.5, zc + .305*math.sin(k*.785)), (90, 0, 0), lados=6) for k in range(8)]
# ---------- bruma: caja de dispersion simple; da profundidad por capas
bm_ = bpy.data.materials.new("bruma"); nt = bm_.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"]); vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = .013; vs.inputs["Anisotropy"].default_value = .55; nt.links.new(vs.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); caja("piso_bruma", (110, 110, 26), bm_, (0, 35, 9))
sol(ELEV, AZ, 13, .6, K=4000)
yc = -3.6; camara((cx(yc) - .25, yc, z_(cx(yc), yc) + 1.62), (2.5, 14, 2.9), 28, f=5.6, foco=(4, 9, 1))
render("realista-exterior")
