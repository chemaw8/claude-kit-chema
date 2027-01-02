# Papel recortado

Capas de cartulina separadas dentro de una caja. **La sombra suave entre capas es el estilo**; sin ella es un dibujo plano.

Muestra: `../muestras.jpg`, renglón 2, cuadro 3.

**Úsalo para:** Portadas, cuentos, calendarios, escenas de transición. Explicar capas o etapas.

**No:** Si hay que mostrar un objeto desde varios lados.

## Receta

**Geometría**

- Ventana de 26.5 × 17 cm. Hojas de 0.6 mm separadas de 8 a 14 mm.
- Cinco planos de paisaje, sol, halo, aves y venado: cada uno es una silueta 2D extruida.
- Los pinos van **delante** de su cerro, a 0.8 y 1.5 mm.
- Marco de cartulina con esquinas de 1.4 cm: da el canto y tapa los bordes.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| De lejos a cerca | `#F9D9A8` `#E39A7B` `#C06C6E` `#7E4A6B` `#4B3A64` `#2B2A4C` | 0.95 | de claro cálido a oscuro frío |
| Sol / halo | `#EF7B45` / `#F8C17C` | 0.95 | foco |
| Marco | `#F4EBDD` | 0.95 | — |
| Fibra | ruido 900 | — | 0.3 mm, fuerza 0.35 |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Única, arriba a la izquierda | 27 W a 2.1 m | 0.30 × 0.30 m | 6000 K |
| Mundo | 0.34 | — | blanco |

- **Cámara:** 118 mm a 1.05 m, de frente exacto.
- **Color:** Standard, exposición 0.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 160 muestras, 8 rebotes: 15 s.
- **Guion:** `scripts/blender/papel-recortado.py`

## Qué falló y cómo se arregló

- Cerro y pinos en un contorno: la línea se cruzaba consigo misma y media capa desaparecía. Van por separado.
- En el mismo plano salían manchas negras. De ahí los 0.8 mm.
- Luz a 0.8 m: marco quemado y 29% de pixeles al tope. La alejé a 2.1 m.

## Clichés

- Capas pegadas, sin aire.
- Grosor de cartón (3 mm o más).
- Textura de papel arrugado.
- Más de 10 planos: ya no se leen.

## Prueba de 30 segundos

1. ¿Cada capa echa sombra sobre la siguiente?
2. ¿El valor cambia en orden, de lejos a cerca?
3. ¿Se podría cortar con navaja, en una pieza?

**Fuente:** Costumbre del oficio. Guion: `scripts/blender/papel-recortado.py`.
