# Dibujado o cel (NPR)

Tonos planos con corte duro y línea de tinta. El volumen lo cuentan la forma de la sombra y el grosor del trazo.

Muestra: `../muestras.jpg`, renglón 1, cuadro 4.

**Úsalo para:** Juego o personaje con aire de historieta. Instructivos: la línea aclara piezas encimadas.

**No:** Si la gracia está en el material o en una luz compleja.

## Receta

**Geometría**

- Robot de 1.7 m hecho de formas simples y redondas.
- **La silueta necesita curvas densas**: el contorno delata cada quiebre. El torso usa 37 puntos.
- Las hojas son elipsoides aplastados: dan una sombra limpia.
- Evita detalle fino: cada arista será una línea.

| Parte | Base | Sombra | Brillo |
|---|---|---|---|
| Cuerpo | base `#5FB3A8` | sombra `#2F6C86` | brillo `#B9E6D6` |
| Acento | base `#F6B93B` | sombra `#C26A3A` | brillo `#FFF0B8` |
| Hoja | base `#7BB661` | sombra `#3A7468` | brillo `#CBE88F` |
| Tinta | `#2A1F3D` | — | nunca negro puro |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| No hay luces | — | — | dirección fija (−0.55, −0.60, 0.58) |
| Corte de sombra | N·L > 0.12 | — | más nodo *Raycast* para la sombra proyectada |
| Corte de brillo | N·L > 0.93 | — | solo donde hay luz |

- **Cámara:** 66 mm a 6.2 m, altura de pecho. Casi plano, sin desenfoque.
- **Color:** Standard, exposición 0. Cielo `#FBE9C4` → `#F2A65E`.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 32 muestras y **sin quitarruido**: 1.7 s, línea incluida.
- **Guion:** `scripts/blender/cel.py`

## Línea: qué usar

| | Freestyle | Grease Pencil *Line Art* |
|---|---|---|
| Probado | Sí, en la escena completa | Solo en un cubo, con OpenGL por software |
| Bueno para | Imagen fija desde código | Editar el trazo a mano después |
| Grosor | 4.0 contorno, 2.0 interior, pliegue a 135° | `radius`, en metros |

*Shader to RGB* es de EEVEE. Este guion usa *Raycast* (5.1+) para lograr lo mismo en Cycles sin GPU. En Unreal ninguno se exporta: rehaz el efecto allá con un material.

## Qué falló y cómo se arregló

- El torso con 6 puntos salía poligonal en el contorno.
- El horizonte llevaba línea y cortaba al robot. El piso va en una colección excluida del trazo.

## Clichés

- Sombra = el mismo color más oscuro. Gírala a frío.
- Línea negra de grosor único.
- Cuatro o más tonos: vuelve a parecer 3D.

## Prueba de 30 segundos

1. ¿Cada material tiene 2 o 3 tonos, no más?
2. ¿El contorno exterior es más grueso que el interior?
3. Tapa la línea: ¿aún se entiende el volumen?

**Fuente:** Sombras que giran a frío: [Mitchell et al., Valve 2007](https://cdn.akamai.steamstatic.com/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf) (texto original). Nodo: [manual](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/raycast.html).
