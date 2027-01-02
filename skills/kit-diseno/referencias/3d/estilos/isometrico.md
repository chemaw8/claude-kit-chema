# Isométrico o diorama

Un cuarto o lugar en corte, visto sin perspectiva, como maqueta. Explica un espacio completo de un vistazo.

Muestra: `../muestras.jpg`, renglón 1, cuadro 5.

**Úsalo para:** Mostrar un proceso, una tienda, una planta o un nivel de juego. Juegos de gestión o estrategia.

**No:** Si quieres que el espectador se sienta adentro.

## Receta

**Geometría**

- Base de 3.2 × 3.2 m, muros de 2 m y 12 cm de grueso, losa de 22 cm visible: el canto dice «maqueta».
- Ventana y puerta son huecos reales en el muro.
- Medidas reales: mesa a 81 cm, tambo de 62 × 40 cm.
- Un héroe (bomba roja) y una línea que recorre el cuarto (tubería roja).
- Lo alto va contra los muros del fondo; el centro queda libre.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Muro / zoclo | `#D9CDB4` / `#4E8C8C` | 0.85 / 0.55 | — |
| Madera (2) | `#B08A60` `#8A6848` | 0.55 | — |
| Héroe | `#C4412B` | 0.40 | bomba, tubería y una caja |
| Piso | `#A9A69D` | 0.80 ± 0.10 | ruido 9, 1 cm |
| Foco | `#FFC377` | — | emisión 14 |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Sol, desde el lado abierto | 3.0 | 2.5° | 5000 K, elevación 48° |
| Foco colgante | 9 W | radio 6 cm | 2900 K |
| Mundo | 0.45 | — | `#DCE8F2` |

- **Cámara:** Ortográfica, giro 45° y elevación **35.264°**: los tres ejes se acortan igual. `ortho_scale` 6.9.
- **Color:** AgX, *Base Contrast*, exposición +0.55. Con contraste alto la madera se volvió naranja.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 160 muestras, 8 rebotes: 9 s.
- **Guion:** `scripts/blender/isometrico.py`

## Qué falló y cómo se arregló

- Colores de tela y madera demasiado saturados: los bajé todos, menos el rojo.
- Un poste al frente estorbaba. En isométrico nada alto va adelante.

## Clichés

- Cuarto de videojugador con luces moradas.
- Elevación a ojo (30° o 45°) llamada «isométrica».
- Llenar cada esquina con cosas.

## Prueba de 30 segundos

1. ¿Las aristas verticales son verticales exactas?
2. ¿Se cuenta una historia (qué pasa ahí) sin texto?
3. ¿Se ve la losa completa, con aire alrededor?

**Fuente:** Ángulo: [proyección isométrica](https://en.wikipedia.org/wiki/Isometric_projection), arcsen(tan 30°) ≈ 35.264°. Es geometría, no opinión.
