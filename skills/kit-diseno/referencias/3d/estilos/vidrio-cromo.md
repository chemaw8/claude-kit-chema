# Vidrio y cromo (Y2K)

Metal líquido, destellos de cuatro puntas y vidrio grueso. **El material no tiene color: lo que ves es el entorno.** Diseñar el entorno es diseñar el cromo.

Muestra: `../muestras.jpg`, renglón 3, cuadro 3.

**Úsalo para:** Música, moda, tecnología con nostalgia del 2000. Un objeto que llame la atención, suelto.

**No:** Con texto encima o si debe leerse en chico.

## Receta

**Geometría**

- Destello: astroide |x|^0.62 + |y|^0.62 = 1, inflado al centro y con filo en las puntas.
- Toro de 1.5 m por fuera con tubo de 40 cm: el vidrio delgado no refracta nada interesante.
- Gotas: metabolas con resolución de 2.2 cm.
- Mallas densas y suaves: el reflejo exagera cualquier faceta.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Cromo | 0.80, 0.81, 0.83 | 0.03 | metal 1 |
| Cromo lila | 0.72, 0.66, 0.90 | 0.10 | metal 1 |
| Vidrio | 1, 1, 1 | 0 | transmisión 1, IOR 1.47 |
| Dispersión | Abbe 22 | — | solo 5.3+; 22 es exagerado a propósito |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Entorno en bandas | 1.0 | — | blanco, **casi negro**, azul, celeste; rosa y morado abajo |
| Tira izquierda | 130 W | 0.25 × 3.0 m | filo blanco |
| Tira derecha | 70 W | 0.18 × 2.6 m | `#BFD8FF` |

- **Cámara:** 63 mm a 7.6 m, de frente.
- **Color:** AgX, *Medium High Contrast*, exposición +0.25. Fondo `#F4C6EC` → `#8FA8F5`, aparte del entorno.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 256 muestras, 14 rebotes, 12 de transmisión: 10 s.
- **Guion:** `scripts/blender/vidrio-cromo.py`

## Qué falló y cómo se arregló

- La punta se cortaba arriba: pasé de 72 a 63 mm.
- En 5.2 LTS no existe la dispersión y el guion tronaba. Ahora pregunta antes.

## Clichés

- Cromo en un fondo gris: parece plástico.
- Cielo de fotografía reflejado, igual que todos.
- Arcoíris en cada pieza.
- Veinte destellos.

## Prueba de 30 segundos

1. ¿El cromo tiene negros de verdad junto a blancos?
2. ¿El corte entre ambos es nítido?
3. ¿El vidrio deforma lo que tiene atrás?

**Fuente:** IOR: ver `fundamentos.md`. Dispersión: [notas de 5.3](https://developer.blender.org/docs/release_notes/5.3/cycles/). La estética Y2K la describo por costumbre; no busqué fuente primaria.
