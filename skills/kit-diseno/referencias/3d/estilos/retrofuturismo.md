# Retrofuturismo

El futuro como se imaginó antes. Aquí, 1968: plástico moldeado, óvalos y un solo naranja. **Elige una década y no la mezcles.**

Muestra: `../muestras.jpg`, renglón 3, cuadro 2.

**Úsalo para:** Interiores de ciencia ficción amable, campañas con nostalgia. Estaciones o refugios de un juego con personalidad.

**No:** Si el público puede leerlo como anticuado (vender software nuevo).

## Receta

**Geometría**

- Sillón esfera de 1.2 m: revolución de doble pared, 3.5 cm de grueso, abierta 52°.
- Televisor de casco de 53 cm, mesas de una pata, lámpara de arco.
- Tres ventanas de 1.18 × 1.5 m con esquinas de 50 cm en muro de 30 cm, con espacio real detrás.
- **Ninguna esquina viva.** Patas que se abren como trompeta.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Plástico blanco | `#EAEAE4` | 0.22 | capa 0.6, rugosidad 0.06 |
| Naranja plástico | `#E4581C` | 0.20 | capa 0.6 |
| Naranja tela | `#E2571E` | 0.90 | *sheen* 0.5 |
| Alfombra | `#7A3A22` | 1.0 | *sheen* 0.6, relieve 12 mm |
| Aluminio | 0.913, 0.921, 0.925 | 0.22 | metal 1 |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Principal, izquierda al frente | 140 W | 1.8 × 1.2 m | 6200 K |
| Relleno derecho | 45 W | 1.6 × 1.6 m | 7500 K |
| Lámpara de arco | 60 W, 120° | radio 8 cm | 2900 K |
| Plafones | emisión 7 | 5 de 48 cm | `#FFC98A` |
| Sol al planeta | 2.6 | 0.53° | 5200 K |

- **Cámara:** 33 mm a 5.3 m, altura 1.32 m, de frente y nivelada: aire de película de época.
- **Color:** AgX, *Medium High Contrast*, exposición +0.35.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 224 muestras, 8 rebotes: 105 s. Es la más lenta: interior cerrado con luces chicas.
- **Guion:** `scripts/blender/retrofuturismo.py`

## Otras décadas (no renderizadas)

- **Años 50:** aletas, cromo, turquesa y rojo, bumerán.
- **Casete, 1979 a 1985:** gris beige, botones, monitor de fósforo, etiquetas.
- **Años 80:** retícula y neón. Es el más gastado; evítalo.

## Qué falló y cómo se arregló

- Muro crema, alfombra naranja y luz de 4300 K: todo salió rosa. Muro casi neutro, alfombra café y luz de 6200 K.
- La luna le hacía un agujero negro al planeta. Le quité la sombra.

## Clichés

- Mezclar neón de los 80 con muebles de los 60.
- Naranja, café y crema en todo: el naranja es acento.
- Envejecer: en su época era nuevo.

## Prueba de 30 segundos

1. ¿Adivinas la década sin leer el título?
2. ¿Hay un solo color fuerte?
3. ¿Encuentras alguna esquina viva? Redondéala.

**Fuente:** Costumbre y memoria visual de diseño de los 60; no consulté archivo ni museo. Trátalo como opinión informada.
