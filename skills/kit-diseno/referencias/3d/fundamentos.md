# Fundamentos: cámara, luz, color, material y malla

Consulta: 2027-01-01. Cada regla lleva su firmeza: **norma/documentación**, **estudio**, **texto original**, **medido** (aquí, Blender 5.3.1) o **costumbre** del oficio. «Costumbre» sin enlace significa que no encontré fuente primaria: úsala como punto de partida.

## 1. Cámara y composición

**La distancia deforma; el lente solo recorta.** Acerca la cámara y la nariz crece; aléjala y usa un lente largo para el mismo encuadre sin deformar ([distorsión de perspectiva](https://en.wikipedia.org/wiki/Perspective_distortion), enciclopedia). Tiene efecto medible: caras fotografiadas de cerca recibieron menos confianza en un juego económico (n = 18 en el experimento 1a, d = 0.28; [PLOS One 2012](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0045301), estudio).

| Lente (sensor 36 mm) | Ángulo horizontal | Para qué (costumbre) | Usado en |
|---|---|---|---|
| 24 mm | 73.7° | Arquitectura monumental, interior chico | brutalismo |
| 28 a 33 mm | 65.5° a 57.2° | Exterior caminable, sala | realista, retrofuturismo |
| 42 a 50 mm | 46.4° a 39.6° | Paisaje estilizado, vista neutra | low-poly |
| 62 a 76 mm | 32.4° a 26.6° | Personaje, objeto mediano, composición plana | cel, memphis, plastilina, bauhaus |
| 90 a 118 mm | 22.6° a 17.3° | Producto, relieve casi plano | producto, papel |
| Ortográfica | 0° | Isométrico, planos | isométrico |

- **Altura** (costumbre): a la altura del objeto, lo hace presente; a 1.60 o 1.65 m, pone al espectador ahí; picada de 20 a 35° explica; contrapicada engrandece.
- **Edificios:** cámara a nivel y `cam.data.shift_y` para subir el encuadre. Si la inclinas, las verticales convergen.
- **Aire:** el sujeto ocupa de 60 a 80% del lado largo. Ninguna punta toca el borde.
- **Profundidad:** pon algo cerca, el sujeto en medio y algo lejos, con tres valores de luz distintos.
- **Prueba de bizqueo:** reduce a 96×64. Si no sabes qué es el sujeto, falta contraste de valor, no detalle.
- **Desenfoque:** en objetos chicos, f/8 a f/11. Con f/2.8 un producto parece miniatura.

## 2. Luz

### Cuántos watts

Los watts de Blender son potencia radiante, no los de un foco: un LED de 800 lm son 2.1 W ([luces](https://docs.blender.org/manual/en/latest/render/lights/light_object.html), documentación). Para no adivinar:

> **Área de frente al sujeto: W ≈ 10 × d²** (d en metros). **Sol: 3.14. Mundo: 1.0.** Cualquiera, solo, deja un gris de 18% en 18%.

Sale de que un área chica da W/(π·d²) y una superficie mate refleja albedo/π de eso; 10 redondea π². Medido: 0.177 a 1 m, 0.182 a 3 m, 0.180 con sol y 0.180 con mundo.
- **Si la luz mide más que su distancia, rinde menos:** con 1.5 m a 1 m midió 0.105. Sube 70%.
- **Suman.** Reparte: principal 1×, relleno 0.1 a 0.3×, contraluz 0.5 a 1×, y baja el total si se quema.
- Con valores solares reales (1000 W/m² despejado, según el manual) hay que bajar la exposición de la cámara. Con 2 a 5 trabajas sin eso.

### Tamaño = suavidad

Importa el tamaño **aparente**: lado ÷ distancia. Chico (menos de 0.1) da sombra dura; 0.3 a 0.6, estudio; 1 o más, ventana o nublado (rangos: costumbre). El sol real mide unos 0.53°; 1.5 a 2.5° ablanda sin que se note.

### Esquemas

| Esquema | Cómo | Proporción | Firmeza |
|---|---|---|---|
| Tres puntos | Principal a 30–45° de lado y 30–45° arriba; relleno opuesto a la altura de cámara; contraluz atrás y arriba | Relleno hasta la mitad de la principal | [Enciclopedia que cita a SIGGRAPH](https://en.wikipedia.org/wiki/Three-point_lighting) |
| Rembrandt | Principal alta y lateral; deja un triángulo de luz en la mejilla oscura | Relleno cerca de la mitad | [Enciclopedia](https://en.wikipedia.org/wiki/Rembrandt_lighting) |
| Ventana grande | Un área ancha de lado, pared clara enfrente como rebote | Sin relleno propio | Costumbre |
| Contraluz | Sol o área atrás a 20–40° del eje; expón para la sombra | Contra 1 a 2×, frente 0.2× | Costumbre |
| Hora dorada | Sol a 0–6° o 0–10° según quién la defina; unos 3,500 K | Cielo azul como relleno | [Enciclopedia](https://en.wikipedia.org/wiki/Golden_hour_(photography)); sin definición única |

**Ojo con «3:1».** Hay dos formas de contar. Principal al doble del relleno es 2:1 midiendo las fuentes y 3:1 midiendo el sujeto, porque el relleno también cae en el lado claro ([proporción de luz](https://en.wikipedia.org/wiki/Lighting_ratio), enciclopedia). En este documento: fuentes. Dos pasos de diferencia son 4:1; tres, 8:1.

**Un contraluz lateral angosto separa al sujeto del fondo mejor que subir la principal.** Valve usó luz de borde para resaltar siluetas en *Team Fortress 2* ([Mitchell et al., 2007](https://cdn.akamai.steamstatic.com/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf), texto original).

**Bosque:** árboles de 15 m con sol a 27° echan sombras de unos 29 m. Sin un claro hacia el sol, el suelo queda negro. Ábrelo a propósito.

## 3. Color y exposición

Qué le hace cada vista a un valor conocido **[medido]**, salida sRGB de 0 a 255:

| Entrada lineal | Standard | AgX | AgX Medium High | Khronos Neutral | Filmic |
|---|---|---|---|---|---|
| 0.18 | 118 | 118 | 118 | 105 | 128 |
| 0.8 | 232 | 189 | 200 | 226 | 198 |
| 1.0 | 255 | 197 | 208 | 239 | 206 |
| 4.0 | 255 | 232 | 244 | 253 | 242 |
| `#E4572E` | `#E4572E` | `#CA5D37` | `#D7551F` | `#E04D13` | `#C46131` |

| Vista | Úsala cuando | No la uses cuando |
|---|---|---|
| **AgX** + *Medium High Contrast* | Luz realista, sol, focos visibles. Aguanta 16.5 pasos | El color de marca debe ser exacto |
| **Standard** | Estilo plano: low-poly, cel, Bauhaus, Memphis, papel | Hay luces fuertes: todo lo mayor a 1.0 se corta |
| **Khronos PBR Neutral** | Producto con color fiel y luz gris bien expuesta | Escenas de alto contraste |
| **Filmic** | Solo para igualar trabajo viejo: el manual ya lo da por obsoleto | Todo lo nuevo |

Fuente de usos: [pantallas y vistas](https://docs.blender.org/manual/en/latest/render/color_management/displays_views.html), documentación.

- **AgX apaga el color.** No lo compenses saturando el material: usa el *look* de contraste medio-alto.
- **En el código, el color va en lineal.** `#808080` es 0.216, no 0.5. Convierte siempre (`hexa()` en `_comun.py`).
- **Expón primero, colorea después.** Con AgX, el fondo claro de estudio queda entre 0.65 y 0.80 de salida.
- **Con Standard**, mantén albedo × luz por debajo de 1: sol 2.1 a 2.3 más mundo 0.4 a 0.5 funcionó.
- **Paleta:** un color manda, otro acompaña y uno de acento ocupa menos de 5% (costumbre). En low-poly, el único rojo es el techo.
- **Sombras con color:** gíralas a frío, no a negro. Valve documentó ese giro de cálido a frío en ilustración comercial (texto original, arriba).

## 4. Materiales con valores reales

**Límites del color base:** no metales entre sRGB 50 y 240 (estricto) o 30 y 240 (tolerante) ([Filament](https://google.github.io/filament/Filament.md.html), documentación de Google). En lineal: de 0.032 (o 0.013) a 0.871. Debajo no hay forma; arriba, la luz rebota sin fin.

| No metal | Lineal | | Metal (Metallic = 1) | Lineal |
|---|---|---|---|---|
| Carbón | 0.02 | | Hierro | 0.560, 0.570, 0.580 |
| Asfalto gastado | 0.08 | | Aluminio | 0.913, 0.921, 0.925 |
| Tierra | 0.13 | | Cobre | 0.955, 0.637, 0.538 |
| Pasto | 0.21 | | Oro | 1.000, 0.766, 0.336 |
| Arena | 0.36 | | Cromo | 0.550, 0.556, 0.554 |
| Concreto nuevo | 0.51 | | Plata | 0.972, 0.960, 0.915 |
| Nieve | 0.81 | | Titanio | 0.542, 0.497, 0.449 |

Fuente: [Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine), documentación. De [Physically Based](https://physicallybased.info) (base abierta): óxido 0.181, 0.057, 0.017; ladrillo 0.262, 0.095, 0.061; papel 0.794, 0.834, 0.884; llanta 0.023. Discrepan en cromo (0.654 en la segunda) y pasto (0.105, 0.133, 0.041): son muestras distintas.

- **Metallic es 0 o 1.** Pintura sobre acero es 0; el óxido también. Intermedios solo en transiciones (Epic).
- **IOR:** agua 1.33 · hielo 1.31 · piel 1.4 · acrílico 1.49 · vidrio 1.52 · cuarzo 1.54 · zafiro 1.77 · diamante 2.42. Si no sabes, 1.5.
- **No pongas el especular en 0.** Todo refleja; lo mate se logra con rugosidad alta (Epic).
- **Rugosidad de partida** (las que funcionaron aquí): cromo 0.03 · plástico brillante 0.2 · aluminio cepillado 0.28 · plástico mate 0.38 · plastilina 0.52 · arcilla 0.85 · concreto 0.88 · papel 0.95.
- **Un solo número de rugosidad se ve falso.** Muévela ±0.05 con ruido; en metal expuesto, más.

## 5. Forma

- **Escala real, siempre.** 1 unidad = 1 m. Un radio de 15 cm mide 0.148. De eso dependen la luz, el desenfoque y la subsuperficie.
- **Silueta primero.** Píntala de negro: debe reconocerse. Valve diseñó las nueve clases de *Team Fortress 2* para distinguirse solo por silueta (texto original).
- **Grande, mediano, chico.** Reparte cerca de 70 / 25 / 5 del área (costumbre). El detalle chico se agrupa y deja zonas de descanso. Error común: todo mediano.
- **Bisela toda arista que no sea cuchillo.** Sin bisel no hay brillo de borde y se ve digital.

  | Pieza | Bisel usado |
  |---|---|
  | Radio de 15 cm | 5.5 mm cuerpo, 0.7 mm perilla |
  | Válvula de 1 m | 2 a 4 mm |
  | Mueble | 5 a 8 mm |
  | Edificio | 20 a 30 mm |

- **Imperfección en dos escalas:** una grande (abolladura, mancha) y una fina (poro, huella). En objetos hechos a mano, desplaza la malla de verdad; el relieve simulado no cambia la silueta.
- **Repetición:** gira, escala ±15% y quita alguna. El ojo detecta copias exactas.

## 6. Malla para juego y Unreal

**Topología.** Cuadros si se va a deformar o subdividir; en piezas rígidas, triángulos limpios bastan. Evita caras de más de 4 lados en superficies curvas. Triangula tú antes de exportar: el triangulado automático puede dar malos resultados ([Epic, FBX](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine), documentación).

**Densidad de texel** = lado de textura × √(área UV ÷ área real).
- Una referencia: **20.48 px/cm**, una textura de 2048 por cada metro (2048 px ÷ 100 cm). Viene de una sola guía para portafolio ([Beyond Extent](https://www.beyondextent.com/deep-dives/deepdive-texeldensity), opinión).
- Primera persona pide más, tercera algo menos, cenital bastante menos (misma fuente). Lo que importa es que sea **pareja**: fija un número para todo el juego.

**LOD y Nanite.** Nanite guarda la malla en grupos de triángulos y dibuja solo el detalle visible; admite materiales opacos y con máscara, no translúcidos, y no admite *morph targets* ([Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine), documentación de UE 5.9). Con Nanite, no hagas LOD a mano. Sin Nanite, costumbre: cada nivel con cerca de la mitad de triángulos, mismo origen y mismos materiales.

**Ejes, escala y pivote**

| | Blender | Unreal |
|---|---|---|
| Unidad | 1 = 1 m | 1 = 1 cm |
| Arriba | Z | Z |
| Mano | Derecha | Izquierda |
| Frente | −Y por costumbre | +X ([Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinate-system-and-spaces-in-unreal-engine)) |

- **El pivote en Unreal es el (0,0,0) de la escena al exportar**, no el origen del objeto (Epic, FBX). Mueve la pieza a cero. Muros y pisos: pivote en la esquina inferior. Objetos sueltos: centro de la base.
- **Colisión:** en el mismo FBX, una malla convexa llamada `UCX_<nombre>_01`. Si hay varias, deja un hueco entre ellas (Epic).
- **Nombres** (costumbre): `SM_Tanque`, `M_Oxido`, `T_Oxido_N`.

```python
bpy.ops.export_scene.fbx(filepath="SM_Tanque.fbx", use_selection=True, object_types={"MESH"},
    use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,   # use_tspace pide UV y caras de 3 o 4 lados
    axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_NONE", bake_anim=False)
bpy.ops.export_scene.gltf(filepath="SM_Tanque.glb", export_format="GLB", use_selection=True, export_apply=True)
```

Exporté una caja de 1×2×3 m y la reimporté en Blender: ambos formatos devolvieron 1×2×3 con escala 1 **[medido]**. **No la abrí en Unreal.** Antes de producir en serie, importa una caja de 1×2×3 m con una flecha al frente y confirma 100×200×300 cm y hacia dónde apunta.

**Lo que no viaja:** los nodos procedurales. El óxido y el concreto de estas pruebas se hornean a texturas o se rehacen en Unreal. Los mapas normales de Blender son OpenGL (+Y) y Unreal espera DirectX (−Y): invierte el canal verde al importar (costumbre muy extendida; no la verifiqué en la documentación de 5.9).
