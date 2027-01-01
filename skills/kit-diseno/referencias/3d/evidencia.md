# Evidencia

Consulta de todo: 2027-01-01.

## Respuesta corta

- Las 13 fichas de estilo tienen guion e imagen: se renderizaron, se miraron y 12 se corrigieron (brutalismo quedó a la primera).
- El método se apoya en documentación oficial de Blender y en 12 estudios, 8 de ellos de 2026.
- **El punto flaco es la parte histórica y estética de los estilos**: varias fichas son costumbre del oficio, y lo dicen.

## Qué tan firme es cada cosa

| Afirmación | Firmeza | Fuentes |
|---|---|---|
| 5.3.1 es la última estable; 5.2 es LTS hasta julio de 2028 | Documentación oficial, doble | [índice de descargas](https://download.blender.org/release/), [PyPI](https://pypi.org/project/bpy/), [notas 5.2](https://developer.blender.org/docs/release_notes/5.2/) |
| Cambios de `bpy` por versión | Documentación oficial. Lo que usan los guiones quedó probado en 5.3.1 | Notas 4.0 a 5.3 |
| `pip install bpy` exige Python 3.13 | Oficial y probado | PyPI; corrida con `uv` |
| Un revisor aparte ayuda más que mirar solo o razonar más | **Estudio único** (17 modelos; la comparación de revisión usa un subconjunto y 8 editores) | [2610.38231](https://arxiv.org/abs/2610.38231) |
| Ver renders ayuda sobre todo en apariencia | Dos estudios, con tamaño del efecto en disputa | [2612.19785](https://arxiv.org/abs/2612.19785), 2610.38231 |
| Render convincente no implica pieza correcta | Consenso: tres estudios | [2612.43194](https://arxiv.org/abs/2612.43194), [2612.43824](https://arxiv.org/abs/2612.43824), 2612.19785 |
| Más vueltas o más tokens no arreglan | Dos estudios; es correlación | 2612.43194, [2611.40692](https://arxiv.org/abs/2611.40692) |
| W ≈ 10 × d² | Deducción propia y medición (4 casos) | `scripts/blender/_luz_y_vista.py` |
| Tabla de vistas de color | Medición propia; usos según el manual | Mismo guion; [manual](https://docs.blender.org/manual/en/latest/render/color_management/displays_views.html) |
| Color base entre 30/50 y 240 sRGB | **Fuente única** abierta | [Filament](https://google.github.io/filament/Filament.md.html) |
| Valores de metales y no metales | Dos bases; discrepan en cromo y pasto | [Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine), [Physically Based](https://api.physicallybased.info/v2/materials) |
| 20.48 px/cm | **Fuente única**, opinión para portafolio | [Beyond Extent](https://www.beyondextent.com/deep-dives/deepdive-texeldensity) |
| Proporciones de luz, hora dorada | Enciclopedia | Wikipedia, con enlaces en `fundamentos.md` |
| Umbrales de imagen (2% quemado, etc.) | Criterio mío sobre 13 imágenes | — |

## Qué se probó con las manos

Máquina: 16 hilos, compartida con Unreal. Siempre `nice -n 15`, un render a la vez, 8 hilos, Cycles por CPU.

| Estilo | Triángulos | Muestras | Tiempo | Pixeles al tope | En negro |
|---|---|---|---|---|---|
| producto-estudio | 20,944 | 160 | 27.9 s | 0.0% | 0.0% |
| arcilla | 40,620 | 128 | 14.9 s | 0.0% | 0.0% |
| low-poly | 8,076 | 96 | 13.0 s | 0.6% | 0.0% |
| isometrico | 56,718 | 160 | 8.6 s | 0.0% | 0.0% |
| plastilina | 152,556 | 160 | 20.9 s | 0.0% | 0.0% |
| cel | 79,246 | 32 | 1.7 s | 0.3% | 0.0% |
| bauhaus | 29,728 | 128 | 10.4 s | 0.4% | 0.0% |
| brutalismo | 18,294 | 160 | 17.3 s | 0.0% | 1.7% |
| memphis | 77,072 | 128 | 9.0 s | 3.0% | 0.0% |
| papel-recortado | 17,998 | 160 | 17.2 s | 0.0% | 0.0% |
| vidrio-cromo | 206,868 | 256 | 9.6 s | 0.2% | 0.0% |
| realista-exterior | 72,124,286 | 256 | 79.8 s | 0.0% | 0.0% |
| retrofuturismo | 161,750 | 224 | 105.1 s | 0.8% | 7.4% |

Los tiempos varían con lo que haga Unreal: la misma escena de producto tardó 17.7 y 27.9 s.

- **En `bpy` 5.2.6 LTS** los 13 guiones corren sin error, en chico (30 a 50%). Las imágenes de 5.2 no se revisaron a ojo. Vidrio y cromo sale ahí sin dispersión, porque es de 5.3.
- **Detectores de errores:** se sembraron cinco errores y los cinco salieron.
- **EEVEE y Line Art** corrieron solo con OpenGL por software, sin GPU.
- **Exportación:** FBX y GLB conservaron medidas al reimportar en Blender.

## Sin comprobar

- **Nada se abrió en Unreal**: ejes, escala, colisión y pivote salen de la documentación.
- **GPU**: ni Cycles ni EEVEE, por encargo.
- **Las imágenes las juzgó el mismo agente que las hizo.** Justo lo que el estudio citado dice que no basta. Falta que las vea alguien más.
- Si los agentes trabajan mejor con estos documentos: no se midió.
- Las fichas describen décadas y variantes no renderizadas (claymorphism liso, otras épocas retro); ahí se avisa.

## Lo que no pude abrir

| Fuente | Motivo | Efecto |
|---|---|---|
| Buscador local | Motores suspendidos por exceso de consultas | **No hubo búsqueda abierta ni búsqueda de evidencia contraria por esa vía.** Usé la API de arXiv y direcciones directas, así que puede faltar algún trabajo |
| Guía PBR de Adobe Substance | La dirección no respondió | El rango de color base queda con una fuente |
| V&A (Memphis), MoMA (Bauhaus), RIBA (brutalismo) | No respondieron | Memphis queda con enciclopedia |
| Banham, *The New Brutalism* | Tras registro | Se cita a la Tate |
| Polycount (densidad de texel) | No respondió | 20.48 px/cm queda con una fuente |
| Página del servidor MCP oficial de Blender | No respondió | No afirmo si existe ni su estado |
| Discusión técnica de AgX (PR 106355) | No respondió | Uso las notas de versión y el manual |
