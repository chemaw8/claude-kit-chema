# Método: cómo trabaja un agente en Blender (enero de 2027)

Consulta de todas las fuentes: 2027-01-01. **[medido]** = corrido en esta máquina para este documento (Cycles, CPU, 8 hilos). Detalle y firmeza de cada fuente en `evidencia.md`.

## Lo que decide

1. **Versión:** 5.3.1 es la estable más nueva (2026-12-08). **5.2 LTS** (hoy 5.2.6) recibe arreglos hasta julio de 2028: úsala para el juego; usa 5.3 si necesitas lo nuevo (dispersión en el Principled, nodos de luz en EEVEE).
2. **Casi todo el código `bpy` que recuerda un modelo es de la 3.x y truena.** La tabla de abajo cubre lo que más se usa.
3. **Mirar el propio render ayuda poco si el mismo hilo se autocalifica; una revisión aparte que describe las diferencias ayuda mucho:** GPT-6.1-sol pasó de 64.7% a 76.0% viendo su render, y a 85.6% con revisor. Con máximo razonamiento y sin revisor, 74.7% ([3DCodeEdit](https://arxiv.org/abs/2610.38231), estudio, 17 modelos).
4. **Un render bonito no prueba que la pieza sirva:** 70.7% de 4,545 entregas falló revisiones de defectos ([MoMoBench](https://arxiv.org/abs/2612.43194), estudio). Mide la malla además de mirar.
5. **Para luz, empieza con W = 10 × distancia²** en un área de frente, sol de 3.14 o mundo de 1.0. Los tres dejan un gris de 18% en su valor **[medido]**.

## Instalar sin ventana y sin permisos

```bash
# A. Binario portátil (trae su Python; 407 MB comprimido). Verifica la suma contra el .sha256 oficial
curl -LO https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz && tar xf blender-5.3.1-linux-x64.tar.xz
nice -n 15 ./blender-5.3.1-linux-x64/blender -b --factory-startup -t 8 --python-exit-code 1 -P escena.py -- 50 32

# B. Como módulo de Python. Exige EXACTAMENTE Python 3.13
uv run --no-project --python 3.13 --with bpy==5.2.6 python escena.py -- 50 32
```

- Ambas vías funcionaron **[medido]**. B tardó 10 s en quedar lista; la caché ocupó 1.9 GB.
- `--factory-startup` evita que las preferencias del usuario cambien el resultado. `--python-exit-code 1` hace que un error de Python no salga como éxito.
- Con el módulo no existen `-t` ni `--log`: fija hilos con `scene.render.threads_mode = "FIXED"` y `threads = 8` ([manual de la API](https://docs.blender.org/api/current/info_advanced_blender_as_bpy.html), documentación oficial).
- Importa `bpy` antes que `mathutils` o `gpu`; si no, no los encuentra (misma fuente).

## Qué rompe código viejo

Fuente: notas oficiales por versión, `https://developer.blender.org/docs/release_notes/<versión>/python_api/` (documentación oficial).

| Desde | Antes | Ahora |
|---|---|---|
| [4.0](https://developer.blender.org/docs/release_notes/4.0/python_api/) | Entradas `Specular`, `Transmission`, `Subsurface`, `Coat`, `Sheen`, `Emission` | `Specular IOR Level`, `Transmission Weight`, `Subsurface Weight`, `Coat Weight`, `Sheen Weight`, `Emission Color` |
| 4.0 | `tree.inputs.new(...)` en grupos de nodos | `tree.interface.new_socket(name=, in_out='INPUT', socket_type=)` |
| 4.0 | `bpy.ops.x(contexto_dict)` | `with context.temp_override(...)` |
| 4.0 | `mesh.calc_normals()`, `edge.bevel_weight`, `edge.crease` | Se quitó; atributos `bevel_weight_edge`, `crease_edge` |
| 4.0 | Filmic por omisión | AgX por omisión ([nota](https://developer.blender.org/docs/release_notes/4.0/color_management/)) |
| [4.1](https://developer.blender.org/docs/release_notes/4.1/python_api/) | `mesh.use_auto_smooth`, `auto_smooth_angle` | `mesh.shade_smooth()` + `mesh.set_sharp_from_angle(angle=)` |
| [4.2](https://developer.blender.org/docs/release_notes/4.2/eevee/) | `material.blend_method`, sombras de contacto | Método de render *Dithered/Blended*; sombras virtuales automáticas |
| [4.3](https://developer.blender.org/docs/release_notes/4.3/python_api/) | `eevee.use_bloom`, `use_ssr...`; API de Grease Pencil | Se quitaron; API de Grease Pencil reescrita |
| [4.4](https://developer.blender.org/docs/release_notes/4.4/python_api/) | Asignar una acción y ya | Las acciones tienen *slots*: asigna también `animation_data.action_slot` |
| [4.5](https://developer.blender.org/docs/release_notes/4.5/python_api/) | Distancia de *Bump* por omisión 1.0 | Cambió: fíjala siempre tú. Las luces ganan `temperature`, `exposure`, `normalize` |
| [5.0](https://developer.blender.org/docs/release_notes/5.0/python_api/) | Motor `BLENDER_EEVEE_NEXT` (4.2 a 4.5) | `BLENDER_EEVEE` otra vez |
| 5.0 | `material.use_nodes = True`, `world.use_nodes = True` | Ya nacen con nodos; la línea no hace nada y se quitará en 6.0 |
| 5.0 | `scene.node_tree` | `scene.compositing_node_group = bpy.data.node_groups.new(n, "CompositorNodeTree")` |
| 5.0 | `image_settings.file_format = "PNG"` a secas | Primero `image_settings.media_type = "IMAGE"` |
| 5.0 | `action.fcurves` | `anim_utils.action_ensure_channelbag_for_slot(action, slot).fcurves` |
| 5.0 | Booleano `FAST`; `scene["cycles"]` | Booleano `FLOAT`; acceso por diccionario eliminado |
| [5.1](https://developer.blender.org/docs/release_notes/5.1/python_api/) | Python 3.11 | Python 3.13: los paquetes compilados viejos no cargan |
| [5.2](https://developer.blender.org/docs/release_notes/5.2/python_api/) | `mod["Socket_2"] = 5` en nodos de geometría | `mod.properties.inputs.Socket_2.value = 5` |
| [5.3](https://developer.blender.org/docs/release_notes/5.3/eevee/) | *Sky Texture* con disco solar en EEVEE | El disco ya ilumina: apágalo si pones un sol aparte |

Cuando dudes, **pregúntale al programa, no a la memoria**: `print([s.name for s in nodo.inputs])`. Cuesta un segundo. Una asignación inválida a una opción lista los valores buenos en el error.

## El ciclo

1. **Escribe la intención en tres líneas** antes del código: qué se ve primero, de dónde viene la luz, qué tres colores mandan.
2. **Construye sin `bpy.ops`**: datos directos y `bmesh`. Los operadores dependen del contexto y fallan sin ventana. Excepciones: render, importar y exportar.
3. **Mide antes de renderizar** (`revisar()` en `scripts/blender/_comun.py`): encuadre, normales, escala, materiales. Es casi gratis.
4. **Render chico para componer**, completo para juzgar material y borde.

   | Escena [medido] | 25%, 16 muestras | 50%, 32 a 48 | 100%, final |
   |---|---|---|---|
   | Interior simple (57 mil triángulos) | 0.4 s | 1.3 s | 9.5 s (160) |
   | Bosque (72 millones, instanciado) | — | 11.4 s (48) | 79.8 s (256) |

5. **Mira la imagen y escribe lo que está mal antes de tocar código.** Cambia una familia de cosas por vuelta: encuadre, luego luz, luego material, luego detalle.
6. **Revisión aparte.** Abre otra conversación o subagente con el encargo y la imagen, sin el código, y pídele: «describe en qué difiere de lo pedido». Con Opus 5.5, la revisión del mismo modelo en conversación separada rindió igual que la de otro modelo (83.3% contra 83.0%).
7. **Mira desde otro ángulo** al menos una vez. El ángulo bueno esconde piezas flotando.
8. **Para tras 2 o 3 vueltas sin mejora y reescribe la parte mala.** En MoMoBench, las trayectorias largas no repararon escenas rotas; coincidieron con peores notas.

No leas la imagen en paralelo con el render que la produce: verás la anterior. Me pasó haciendo estas pruebas.

## EEVEE o Cycles

| | Cycles | EEVEE |
|---|---|---|
| Úsalo para | Imagen final, vidrio, cromo, interiores, luz indirecta | Animación, vista previa, estilos con *Shader to RGB* |
| Sin GPU | Funciona igual, más lento | Solo con OpenGL por software: 15.5 s a 480×320 con 16 muestras **[medido]** |
| Trampa | Ruido en interiores con luces chicas | Trazado en espacio de pantalla: lo que no se ve no se refleja |

En una máquina con GPU libre, EEVEE es lo rápido. En servidor o compartiendo con Unreal, Cycles por CPU es lo predecible.

**Ajustes de Cycles que usé en las 13 pruebas** (960×640, de 1.5 a 105 s por imagen):

```python
c = scene.cycles; c.device = "CPU"
c.samples = 160; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 6                 # 8 con subsuperficie o interior; 14 con vidrio
c.sample_clamp_indirect = 8       # quita puntos blancos
c.caustics_reflective = c.caustics_refractive = False
```

- Con muestreo adaptativo, cuadruplicar el tope de muestras (160 a 640) subió el tiempo de 9.5 a 15.7 s, no al cuádruple **[medido]**.
- Apaga el quitarruido en estilos de tono plano: borra el borde duro.
- El manual recomienda colores de 0.8 o menos y subir la luz: los valores cercanos a 1.0 meten ruido ([reducir ruido](https://docs.blender.org/manual/en/latest/render/cycles/optimizations/reducing_noise.html), documentación oficial).
- **GPU (no probado aquí, por encargo):** en `bpy.context.preferences.addons["cycles"].preferences` pon `compute_device_type = "OPTIX"`, llama `get_devices()`, activa los dispositivos y usa `scene.cycles.device = "GPU"`. Imprime los activos: si no hay, puede acabar en CPU sin que lo notes.

## Nodos de geometría por código

Sirven para esparcir miles de copias sin crear miles de objetos. Ejemplo que corre en 5.2.6 y 5.3.1: función `esparce()` de `scripts/blender/realista-exterior.py`. Lo que hay que saber:

- El grupo es `bpy.data.node_groups.new(n, "GeometryNodeTree")`; crea sus entradas y salidas con `interface.new_socket`.
- Guarda el socket que devuelve: su `.identifier` es lo que pide el modificador, no el nombre visible.
- `Random Value` tiene varias entradas con el mismo nombre según el tipo. Filtra por `s.enabled` o conectarás la equivocada.
- La colección fuente **no** se enlaza a la escena; si no, aparece un juego de piezas en el origen.
- Es uno de los dos puntos más débiles de los modelos actuales, junto con los esqueletos (MoMoBench). **Si bastan un ciclo `for` y datos compartidos, usa eso.**

## Errores típicos y cómo cacharlos midiendo

Sembré los cinco primeros en `scripts/blender/_errores.py` y los detectores los cantaron **[medido]**.

| Error | Cómo se ve | Medición | Arreglo |
|---|---|---|---|
| Normales invertidas | Cara negra o hueca en Unreal | Malla cerrada con `bm.calc_volume(signed=True) < 0` | `bmesh.ops.recalc_face_normals` |
| Escala sin aplicar | Bisel chueco, textura estirada | `obj.scale` distinta de 1 (salvo instancias parejas) | Mete las medidas en la malla |
| Sin material | Gris | `not obj.data.materials` | Asigna siempre |
| Sujeto cortado | Falta un pedazo | `world_to_camera_view` de la caja: todo entre 0.05 y 0.95 | Aleja o cambia el lente |
| Sobreexposición | Blanco sin detalle | % de pixeles con algún canal > 0.985: más de 2% se revisa | Baja la luz, no el material |
| Imagen plana | Gris, sin foco | p95 − p5 de luminancia < 0.3 | Menos relleno, contraluz |
| Modificador sin contar | Exporta la malla base | Cuenta triángulos en `obj.evaluated_get(depsgraph)` | `use_mesh_modifiers=True` |
| Origen mal puesto | Gira alrededor de otro punto en Unreal | `bound_box`: z mínima = 0 | Mueve los vértices |
| Caras encimadas | Manchas negras | Dos piezas en el mismo plano | Sepáralas 0.5 mm o más |
| UV encimadas | Horneado sucio | Suma de áreas UV > 1.0 | Desdobla de nuevo |
| Contorno cruzado | Relleno a medias en curvas 2D | Solo mirando | Parte la silueta en piezas |
| Piezas flotando | Sombra separada | z mínima contra el piso | Entiérrala unos milímetros |

Los umbrales de imagen son míos, sacados de estas 13 pruebas: alarma, no regla. El fondo espacial de retrofuturismo da 7.4% de negro y está bien.

## Qué dicen los estudios sobre agentes y Blender

| Trabajo | Tamaño | Hallazgo útil |
|---|---|---|
| [3D-GPT](https://arxiv.org/abs/2310.12945) (2023) | — | Repartir en agentes: fallas de 3.6% a 0.8% al añadir el que detalla la descripción |
| [SceneCraft](https://arxiv.org/abs/2403.01248) (2024) | 40 consultas, 20 de prueba | Plan con relaciones espaciales y luego código: 88.9 de restricciones cumplidas contra 5.6 de BlenderGPT |
| [BlenderGym](https://arxiv.org/abs/2504.01786) (CVPR 2025) | 245 escenas | Humanos con 8 min ganaron por mucho (acomodar objetos: error 0.42 contra 10.9 del mejor modelo de entonces). Conviene gastar más en verificar |
| [LL3M](https://arxiv.org/abs/2508.08228) (2025) | 33 generaciones cronometradas | Darle la documentación de la API al agente. 4 min crear, 6 afinar, 38 s por cambio pedido |
| [3DHarnessBench](https://arxiv.org/abs/2609.06535) (2026) | 110 objetivos, 11 modelos | Más acceso al objetivo (vistas, 3D) mejora la geometría en todos |
| [BlenderWorld](https://arxiv.org/abs/2610.23986) (oct 2026) | 223 tareas, 13 modelos | Mejor: 79.9. Falla la coherencia espacial fina |
| [3DCodeEdit](https://arxiv.org/abs/2610.38231) (oct 2026) | 2,592 ediciones | Cambiar un parámetro: 82.9%; cambio estructural: 24.6%. **Deja parámetros con nombre arriba del guion** |
| [SceneWright](https://arxiv.org/abs/2611.40692) (nov 2026) | 50 escenas, 22 configuraciones | Gastar más tokens no mejora. Inspeccionar de cerca y comparar sí |
| [BlenderArena](https://arxiv.org/abs/2612.19785) (dic 2026) | 202 tareas, 1,414 corridas | Ver renders intermedios: +2.65 puntos en general (no concluyente), +10.76 en luz y material. De 135 corridas en cero, 91% no entregó o entregó sin verificar |
| [MoMoBench](https://arxiv.org/abs/2612.43194) (dic 2026) | 303 encargos, 4,545 entregas | 70.7% con defectos; nodos de geometría y esqueletos, lo más débil |
| [BlenderWorks](https://arxiv.org/abs/2612.43824) (dic 2026) | 67 tareas, 8 modelos | Mejor nota 81.4%, pero solo 49.3% de tareas completas |
| [Hy3DUniverse](https://arxiv.org/abs/2612.42043) (dic 2026) | 45 tareas, 11 agentes | Blender, Three.js y Unreal: de 16.6 a 79.9 según el modelo |

Las notas **no se comparan entre estudios**: cada uno mide distinto. Casi todos los de 2026 son prepublicaciones sin revisión de pares confirmada.

**En disputa: cuánto sirve mirar.** BlenderArena encuentra una mejora general no concluyente; 3DCodeEdit, una clara. Coinciden en que mirar sirve más para apariencia que para estructura, y en que lo decisivo es comparar contra un requisito escrito.

**¿MCP o guion directo?** El servidor comunitario `blender-mcp` ahora se llama [`mcp-for-blender`](https://github.com/ahujasid/blender-mcp) y no es oficial. En BlenderArena, MCP ayudó solo cuando venía con verificación alineada al encargo. Para generar piezas repetibles, el guion gana: queda en git y se vuelve a correr. MCP conviene para tocar una escena que la persona tiene abierta.
