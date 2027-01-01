"""Ayudas comunes de las pruebas. Blender 5.3.1 (probado tambien en 5.2 LTS donde se indica).
Uso:  nice -n 15 blender -b --factory-startup -t 8 --python-exit-code 1 -P scripts/blender/<estilo>.py -- [escala%] [muestras] [salida.png]
Todo sin bpy.ops salvo el render: los operadores dependen del contexto y fallan sin ventana."""
import bpy, bmesh, math, sys, os, random, time
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
from bpy_extras.object_utils import world_to_camera_view

AQUI = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
R = math.radians

def hexa(h):
    """'#C8102E' (sRGB, como en un editor 2D) -> RGB lineal, que es lo que pide Blender."""
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
col = lambda c: hexa(c) if isinstance(c, str) else tuple(c)

def nueva(vista="AgX", look="None", exp=0.0, muestras=96, res=(960, 640), mundo="#FFFFFF", fuerza=0.3, rebotes=6):
    bpy.ops.wm.read_factory_settings(use_empty=True)   # borra la escena abierta: estos guiones van en su propio Blender, nunca sobre trabajo sin guardar
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"
    s.render.threads_mode = "FIXED"; s.render.threads = 8
    s.cycles.samples = int(ARGS[1]) if len(ARGS) > 1 else muestras
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.max_bounces = rebotes; s.cycles.sample_clamp_indirect = 8
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = int(ARGS[0]) if ARGS else 100
    s.view_settings.view_transform = vista
    try: s.view_settings.look = look
    except TypeError as e: print("LOOK no valido:", e)
    s.view_settings.exposure = exp
    w = bpy.data.worlds.new("mundo"); s.world = w      # desde 5.0 ya nace con nodos
    b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*col(mundo), 1); b.inputs[1].default_value = fuerza
    return s

def mat(nombre, color="#808080", rug=0.5, metal=0.0, **k):
    """Principled. k usa los nombres 4.0+: Transmission Weight, Coat Weight, Emission Color..."""
    m = bpy.data.materials.new(nombre); p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col(color), 1)
    p.inputs["Roughness"].default_value = rug; p.inputs["Metallic"].default_value = metal
    for n, v in k.items():
        n = n.replace("_", " ")
        p.inputs[n].default_value = (*col(v), 1) if isinstance(v, str) else v
    m.diffuse_color = (*col(color), 1)
    return m

def nodo(m, tipo, **props):
    n = m.node_tree.nodes.new(tipo)
    for a, v in props.items(): setattr(n, a, v)
    return n
def une(m, a, b): m.node_tree.links.new(a, b)

def relieve(m, escala=40, fuerza=.2, dist=.001, detalle=4, rug=None, objeto=True, estira=(1, 1, 1)):
    """Ruido -> Bump (y opcional variacion de rugosidad +-rug). Imperfeccion minima."""
    t = nodo(m, "ShaderNodeTexCoord"); mp = nodo(m, "ShaderNodeMapping"); r = nodo(m, "ShaderNodeTexNoise"); b = nodo(m, "ShaderNodeBump")
    mp.inputs["Scale"].default_value = estira
    r.inputs["Scale"].default_value = escala; r.inputs["Detail"].default_value = detalle
    b.inputs["Strength"].default_value = fuerza; b.inputs["Distance"].default_value = dist
    p = m.node_tree.nodes["Principled BSDF"]
    une(m, t.outputs["Object" if objeto else "Generated"], mp.inputs[0]); une(m, mp.outputs[0], r.inputs["Vector"])
    une(m, r.outputs[0], b.inputs["Height"]); une(m, b.outputs[0], p.inputs["Normal"])
    if rug:
        q = nodo(m, "ShaderNodeMapRange"); v = p.inputs["Roughness"].default_value
        q.inputs["To Min"].default_value = max(0, v - rug); q.inputs["To Max"].default_value = min(1, v + rug)
        une(m, r.outputs[0], q.inputs[0]); une(m, q.outputs[0], p.inputs["Roughness"])
    return m

def _obj(nombre, me, m=None, loc=(0, 0, 0), rot=(0, 0, 0), suave=None, bisel=0, seg=3, padre=None):
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if m: me.materials.append(m)
    if suave is not None:
        me.shade_smooth(); me.set_sharp_from_angle(angle=R(suave))      # 4.1+: ya no hay use_auto_smooth
    if bisel:
        b = o.modifiers.new("bisel", "BEVEL"); b.width = bisel; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = R(30)
        b.harden_normals = True
        if suave is None: me.shade_smooth()
    if padre: o.parent = padre
    return o

def _bm(nombre, f):
    bm = bmesh.new(); f(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); return me

def caja(n, dim, m=None, loc=(0, 0, 0), rot=(0, 0, 0), bisel=0, seg=3, **k):
    """dim en metros, aplicadas a la malla: la escala del objeto queda en 1."""
    return _obj(n, _bm(n, lambda b: (bmesh.ops.create_cube(b, size=1), bmesh.ops.scale(b, vec=dim, verts=b.verts))), m, loc, rot, None, bisel, seg, **k)
def cil(n, r, h, m=None, loc=(0, 0, 0), rot=(0, 0, 0), bisel=0, seg=3, lados=48, r2=None, **k):
    return _obj(n, _bm(n, lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=lados, radius1=r, radius2=r if r2 is None else r2, depth=h)), m, loc, rot, 40, bisel, seg, **k)
def esf(n, r, m=None, loc=(0, 0, 0), esc=(1, 1, 1), rot=(0, 0, 0), sub=48, suave=180, **k):
    return _obj(n, _bm(n, lambda b: (bmesh.ops.create_uvsphere(b, u_segments=sub, v_segments=sub // 2, radius=r), bmesh.ops.scale(b, vec=esc, verts=b.verts))), m, loc, rot, suave, **k)
def ico(n, r, m=None, loc=(0, 0, 0), sub=1, esc=(1, 1, 1), rot=(0, 0, 0), jit=0, **k):
    def f(b):
        bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r); bmesh.ops.scale(b, vec=esc, verts=b.verts)
        for v in b.verts: v.co += Vector([random.uniform(-jit, jit) for _ in 'xyz'])
    return _obj(n, _bm(n, f), m, loc, rot, None, **k)
def plano(n, x, y, m=None, loc=(0, 0, 0), rot=(0, 0, 0), **k):
    me = bpy.data.meshes.new(n); me.from_pydata([(-x/2, -y/2, 0), (x/2, -y/2, 0), (x/2, y/2, 0), (-x/2, y/2, 0)], [], [(0, 1, 2, 3)]); return _obj(n, me, m, loc, rot, **k)

def torno(n, perfil, m=None, loc=(0, 0, 0), rot=(0, 0, 0), lados=96, suave=35, **k):
    """Solido de revolucion: perfil [(radio, z)...] de abajo a arriba, r=0 en los extremos lo cierra."""
    def f(b):
        an = []
        for r, z in perfil:
            an.append([b.verts.new((0, 0, z))] if r < 1e-7 else [b.verts.new((r*math.cos(2*math.pi*i/lados), r*math.sin(2*math.pi*i/lados), z)) for i in range(lados)])
        for A, B in zip(an, an[1:]):
            for i in range(lados):
                j = (i + 1) % lados; q = []
                for v in (A[i % len(A)], A[j % len(A)], B[j % len(B)], B[i % len(B)]):
                    if v not in q: q.append(v)
                if len(q) > 2: b.faces.new(q)
    return _obj(n, _bm(n, f), m, loc, rot, suave, **k)

def toro(n, R1, r2, m=None, loc=(0, 0, 0), rot=(0, 0, 0), a=96, b=24, arco=360, **k):
    def f(bm):
        N = a if arco == 360 else a + 1
        v = [[bm.verts.new(((R1 + r2*math.cos(2*math.pi*j/b))*math.cos(R(arco)*i/a), (R1 + r2*math.cos(2*math.pi*j/b))*math.sin(R(arco)*i/a), r2*math.sin(2*math.pi*j/b))) for j in range(b)] for i in range(N)]
        for i in range(a):
            for j in range(b): bm.faces.new((v[i][j], v[(i+1) % N][j], v[(i+1) % N][(j+1) % b], v[i][(j+1) % b]))
        if arco != 360: bm.faces.new(v[0]); bm.faces.new(v[-1])
    return _obj(n, _bm(n, f), m, loc, rot, 60, **k)

def tubo(n, pts, r, m=None, loc=(0, 0, 0), rot=(0, 0, 0), radios=None, ciclico=False, res=10, tipo="NURBS", tapas=True, **k):
    """Curva con grosor. Ojo: las tapas son planas; para puntas redondas, baja el radio en los extremos."""
    c = bpy.data.curves.new(n, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 8; c.resolution_u = res; c.use_fill_caps = tapas
    s = c.splines.new(tipo); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = radios[i] if radios else 1
    if tipo == "NURBS": s.order_u = 4; s.use_endpoint_u = True
    s.use_cyclic_u = ciclico; s.use_smooth = True
    return _obj(n, c, m, loc, rot, **k)

def placa(n, contorno, grosor, m=None, loc=(0, 0, 0), rot=(0, 0, 0), bisel=0, seg=3, huecos=(), **k):
    """Silueta 2D (XY) extruida; huecos = otros contornos. Curva 2D: rellena con agujeros sola."""
    c = bpy.data.curves.new(n, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = grosor / 2 - bisel; c.bevel_depth = bisel; c.bevel_resolution = seg; c.offset = -bisel
    for pts in (contorno, *huecos):
        s = c.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for i, p in enumerate(pts): s.points[i].co = (p[0], p[1], 0, 1)
    return _obj(n, c, m, loc, rot, **k)
arco = lambda r, a0, a1, n=48, c=(0, 0): [(c[0] + r*math.cos(R(a0 + (a1-a0)*i/n)), c[1] + r*math.sin(R(a0 + (a1-a0)*i/n))) for i in range(n + 1)]

def ciclorama(m, ancho=6, fondo=2.5, alto=3, radio=.8, y0=-3, z=0):
    """Fondo infinito: piso + curva + pared, en una sola malla suave."""
    p = [(y0, z)] + [(fondo - radio + radio*math.sin(R(a)), z + radio - radio*math.cos(R(a))) for a in range(0, 91, 5)] + [(fondo, alto)]
    me = bpy.data.meshes.new("ciclorama"); me.from_pydata([(x, y, zz) for y, zz in p for x in (-ancho/2, ancho/2)], [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(p)-1)])
    return _obj("ciclorama", me, m, suave=60)

def mira(o, a): o.rotation_euler = (Vector(a) - o.location).to_track_quat("-Z", "Y").to_euler()
def area(n, loc, a, W, tam=(1, 1), color="#FFFFFF", K=None, camara=False, apertura=180):
    l = bpy.data.lights.new(n, "AREA"); l.energy = W; l.shape = "RECTANGLE"; l.size, l.size_y = tam; l.color = col(color); l.spread = R(apertura)
    if K: l.use_temperature = True; l.temperature = K          # 4.5+
    o = bpy.data.objects.new(n, l); bpy.context.scene.collection.objects.link(o); o.location = loc; mira(o, a); o.visible_camera = camara; return o
def sol(elev, azim, W, ang=.53, K=None, color="#FFFFFF"):
    """elev sobre el horizonte; azim 0 = detras de +Y, 90 = desde +X (grados). W/m2. ang = tamano aparente."""
    l = bpy.data.lights.new("sol", "SUN"); l.energy = W; l.angle = R(ang); l.color = col(color)
    if K: l.use_temperature = True; l.temperature = K
    o = bpy.data.objects.new("sol", l); bpy.context.scene.collection.objects.link(o)
    o.location = Vector((math.sin(R(azim))*math.cos(R(elev)), math.cos(R(azim))*math.cos(R(elev)), math.sin(R(elev)))) * 10; mira(o, (0, 0, 0)); return o
def camara(loc, a, mm=50, f=None, foco=None, orto=None, lejos=1000):
    c = bpy.data.cameras.new("cam"); c.lens = mm; c.sensor_width = 36; c.clip_start = .01; c.clip_end = lejos
    o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o); o.location = loc; mira(o, a); bpy.context.scene.camera = o
    if orto: c.type = "ORTHO"; c.ortho_scale = orto
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = (Vector(foco or a) - o.location).length
    return o

def revisar(ignora=("ciclorama", "piso", "fondo", "suelo", "pared")):
    """Mide la escena antes de gastar en el render. Imprime solo lo que hay que arreglar + totales."""
    s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); tri = 0; malo = []
    x0 = y0 = 9; x1 = y1 = -9
    for o in s.objects:
        if o.type not in {"MESH", "CURVE", "META"} or o.hide_render: continue
        copia = (o.data.users > 1 or o.get("instancia")) and max(o.scale) - min(o.scale) < 1e-4      # instancia con escala pareja: es correcto
        if max(abs(c - 1) for c in o.scale) > 1e-4 and not copia: malo.append(f"{o.name}: escala sin aplicar {tuple(round(c,3) for c in o.scale)}")
        if not o.data.materials or not o.data.materials[0]: malo.append(f"{o.name}: sin material")
        e = o.evaluated_get(dg); me = e.to_mesh()
        if not me or not me.polygons: malo.append(f"{o.name}: sin caras"); continue
        me.calc_loop_triangles(); tri += len(me.loop_triangles)
        bm = bmesh.new(); bm.from_mesh(me)
        abiertas = sum(1 for d in bm.edges if not d.is_manifold)
        if not abiertas and bm.calc_volume(signed=True) < 0: malo.append(f"{o.name}: NORMALES INVERTIDAS (volumen negativo)")
        cero = sum(1 for f in bm.faces if f.calc_area() < 1e-12)
        if cero: malo.append(f"{o.name}: {cero} caras de area cero")
        bm.free(); e.to_mesh_clear()
        if s.camera and not any(o.name.lower().startswith(i) for i in ignora):
            for c in o.bound_box:
                v = world_to_camera_view(s, s.camera, o.matrix_world @ Vector(c)); x0, x1, y0, y1 = min(x0, v.x), max(x1, v.x), min(y0, v.y), max(y1, v.y)
    print(f"REVISION triangulos={tri} encuadre x=[{x0:.2f},{x1:.2f}] y=[{y0:.2f},{y1:.2f}] (dentro de 0-1 = completo)")
    for m in malo[:15]: print("  !", m)

def medir_imagen(ruta):
    im = bpy.data.images.load(ruta); im.colorspace_settings.name = "Non-Color"
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)[:, :3]
    y = a @ np.array([.2126, .7152, .0722]); p = np.percentile(y, [1, 5, 50, 95, 99])
    sat = (a.max(1) - a.min(1)) / np.maximum(a.max(1), 1e-4)
    print(f"IMAGEN media={y.mean():.2f} p1={p[0]:.2f} p5={p[1]:.2f} p50={p[2]:.2f} p95={p[3]:.2f} p99={p[4]:.2f} quemado={100*(a.max(1)>.985).mean():.1f}% negro={100*(y<.02).mean():.1f}% saturacion={sat.mean():.2f}")

def render(nombre):
    revisar(); s = bpy.context.scene
    ruta = ARGS[2] if len(ARGS) > 2 else os.path.join(os.getcwd(), nombre + ".png")
    if not ruta.lower().endswith(".png"): ruta += ".png"                          # Blender la agrega al guardar y luego no la hallábamos
    s.render.image_settings.media_type = "IMAGE"; s.render.image_settings.file_format = "PNG"   # media_type: 5.0+
    s.render.filepath = ruta; t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"TIEMPO {time.time()-t:.1f}s  {s.render.resolution_percentage}%  muestras={s.cycles.samples}  blender={bpy.app.version_string}"); medir_imagen(ruta)

def rect(x, y, r, n=8):
    """Contorno de rectangulo redondeado, para placa()."""
    return sum((arco(r, a, a + 90, n, (sx*(x/2 - r), sy*(y/2 - r))) for a, sx, sy in ((0, 1, 1), (90, -1, 1), (180, -1, -1), (270, 1, -1))), [])

def cielo(abajo, arriba, y0=.4, y1=1.0, fuerza=1.0):
    """Degradado que SOLO ve la camara (Light Path): el color del fondo deja de contaminar la luz."""
    w = bpy.context.scene.world; t = w.node_tree; n = t.nodes; L = t.links.new; bg = n["Background"]
    tc = n.new("ShaderNodeTexCoord"); sx = n.new("ShaderNodeSeparateXYZ"); mr = n.new("ShaderNodeMapRange"); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"
    b2 = n.new("ShaderNodeBackground"); lp = n.new("ShaderNodeLightPath"); ms = n.new("ShaderNodeMixShader")
    mr.inputs["From Min"].default_value = y0; mr.inputs["From Max"].default_value = y1
    L(tc.outputs["Window"], sx.inputs[0]); L(sx.outputs["Y"], mr.inputs[0]); L(mr.outputs[0], mx.inputs["Factor"])
    a, b = [s for s in mx.inputs if s.type == "RGBA"]; a.default_value = (*col(abajo), 1); b.default_value = (*col(arriba), 1)
    L([s for s in mx.outputs if s.type == "RGBA"][0], b2.inputs[0]); b2.inputs[1].default_value = fuerza
    L(lp.outputs["Is Camera Ray"], ms.inputs[0]); L(bg.outputs[0], ms.inputs[1]); L(b2.outputs[0], ms.inputs[2]); L(ms.outputs[0], n["World Output"].inputs[0])
