# Foto de producto en estudio

Un objeto, un fondo sin costuras y luz grande que dibuja su forma. Se ve caro por el control de los reflejos, no por el detalle.

Muestra: `../muestras.jpg`, renglón 2, cuadro 5.

**Úsalo para:** Ficha de tienda, lámina de propuesta, encabezado de sitio. Revisar si un objeto de un juego aguanta verse de cerca.

**No:** Si el objeto necesita contexto para entenderse (una bomba sin tubería).

## Receta

**Geometría**

- Radio de 148 × 82 × 41 mm a escala real. Cuerpo: caja con bisel de 5.5 mm y 6 segmentos.
- Rejilla: retícula de 4.1 mm recortada en círculo, perforaciones de 2.5 mm que comparten una malla.
- Perilla de 49 mm con aro gris que asoma 1.7 mm: la línea de sombra separa piezas.
- Junta de 0.7 mm a media carcasa, **con el mismo radio que el bisel**.
- Fondo curvo (ciclorama) de radio 0.35 m. Sin esquina no hay horizonte.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Plástico blanco | 0.72, 0.70, 0.66 lineal | 0.38 ± 0.05 | ruido 900, 0.2 mm |
| Aluminio | 0.913, 0.921, 0.925 | 0.28 ± 0.06 | metal 1, anisotropía 0.5 |
| Acento | `#E8501E` | 0.35 | un botón y una marca, nada más |
| Fondo | 0.20, 0.215, 0.215 | 0.90 | más oscuro que el objeto claro |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Principal, arriba a la izquierda | 11 W | 0.50 × 0.50 m | 5600 K |
| Relleno, derecha | 0.9 W | 0.70 × 0.70 m | 5600 K |
| Contraluz en tira, atrás | 7 W | 0.08 × 0.60 m | 6000 K |
| Fondo | 3.2 W | 0.50 × 0.20 m | 5600 K |
| Mundo | 0.05 | — | blanco |

- **Cámara:** 90 mm a 0.64 m, a 16 cm de la mesa, f/11. Objeto girado 24°: se ven frente, costado y tapa.
- **Color:** AgX, *Medium High Contrast*, exposición 0. Si el color debe ser exacto, *Khronos PBR Neutral*.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 160 muestras, 6 rebotes: 28 s.
- **Guion:** `scripts/blender/producto-estudio.py`

## Qué falló y cómo se arregló

- La junta era una caja con otro radio: asomaban cuatro picos negros en las esquinas.
- El fondo claro se comía el objeto blanco. Bajé el fondo de 0.42 a 0.21.

## Clichés

- Objeto flotando con salpicadura de agua.
- Podio cilíndrico pastel para todo.
- Reflejo de espejo en el piso.
- f/1.8 que desenfoca medio producto.

## Prueba de 30 segundos

1. ¿Cada arista tiene un filo de luz?
2. ¿El objeto toca el piso con una sombra de contacto oscura?
3. En gris, ¿se separa del fondo por todos lados?
4. ¿Hay un solo acento de color?

**Fuente:** Tres puntos y vista *Khronos PBR Neutral*: ver `fundamentos.md`. Las medidas son del guion; lo demás, costumbre.
