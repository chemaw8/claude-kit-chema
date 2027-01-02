# Realista exterior: bosque e industria

Lugar creíble al aire libre. Lo sostienen luz, bruma y variación en dos escalas, más que la cantidad de polígonos.

Muestra: `../muestras.jpg`, renglón 3, cuadro 1.

**Úsalo para:** Arte de referencia para un juego: ánimo, hora y densidad. Probar una composición antes de armar el nivel en Unreal.

**No:** Como mapa final: los materiales son procedurales y no se exportan.

## Receta

**Geometría**

- Terreno con tres ruidos (16, 4 y 0.9 m) y camino hundido con surcos. Malla de 50 cm lejos, 12 cm cerca y 7 cm en el camino.
- 4 coníferas de 11 a 17 m con agujas de malla, 331 copias más 64 renuevos. 72 millones de triángulos instanciados.
- Pasto por nodos de geometría: 26 matas/m² cerca y 3 lejos, **agrupadas con ruido**.
- Tanque de 4.6 × 9.8 m con costuras cada 1.44 m, escalera y barandal. Tubería de 48 cm sobre concreto.
- **Dos claros sin árboles hacia el sol**, de 6 y 4.6 m de ancho.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Óxido / pintura | 0.115, 0.038, 0.016 / 0.20, 0.215, 0.195 | 0.88 / 0.42 | metal 0 |
| Aguja | 0.042, 0.085, 0.026 → 0.085, 0.125, 0.036 | 0.55 a 0.65 | — |
| Camino | 0.085, 0.066, 0.048 → 0.032, 0.026, 0.020 | 0.85 → **0.10** | lo oscuro está mojado |
| Concreto | 0.28, 0.27, 0.25 → 0.10, 0.11, 0.07 | 0.85 a 0.95 | mancha verdosa |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Sol | 13 | 0.6° | 4000 K, elevación 27°, atrás a la izquierda |
| Cielo físico | 0.20 | — | *Multiple Scattering*, disco apagado, aerosol 2.5 |
| Bruma | densidad 0.013 | caja de 110 × 110 × 26 m | anisotropía 0.55 |

- **Cámara:** 28 mm a 1.62 m del piso, f/5.6. El camino lleva al fondo; la tubería entra por la derecha y lleva al tanque.
- **Color:** AgX, *Medium High Contrast*, exposición +0.85.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 256 muestras: 80 s. Para probar luz: 40% con 24 muestras, 3 s.
- **Guion:** `scripts/blender/realista-exterior.py`

## Al pasarlo a Unreal

Lleva las decisiones, no la escena: ángulo del sol, densidad de bruma, claros, proporción óxido/pintura. Exporta tanque y tubería como piezas. Hornea el óxido. La vegetación, con Nanite o con la biblioteca del juego.

## Qué falló y cómo se arregló

- Sol a 15° y 19°: los árboles tapaban todo y el suelo quedó negro. Subí a 27° y abrí los claros.
- Agujas cortas: troncos pelones. Las alargué y bajé la copa.
- El terreno grueso asomaba en el camino como hoyos verdes. Lo recorté ahí.
- El horizonte parecía mar. Levanté el terreno a partir de 34 m.

## Clichés

- Todo con musgo y todo mojado.
- Óxido uniforme: debe seguir agua y costuras (aquí falta ese paso).
- Rayos de luz en cada toma.
- Árboles todos de la misma altura.

## Prueba de 30 segundos

1. ¿Hay tres planos de bruma distinguibles?
2. ¿Algo da la escala (escalera, barandal)?
3. ¿El suelo tiene zonas con sol y con sombra?
4. ¿Dos árboles vecinos se ven distintos?

**Fuente:** Óxido, asfalto y concreto reales: ver `fundamentos.md`. Cielo: [manual](https://docs.blender.org/manual/en/latest/render/shader_nodes/textures/sky.html).
