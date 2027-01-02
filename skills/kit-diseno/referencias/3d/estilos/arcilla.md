# Arcilla (clay)

Toda la escena en un material mate. Quita color y textura para juzgar forma, proporción y luz.

Muestra: `../muestras.jpg`, renglón 1, cuadro 1.

**Úsalo para:** Revisar un modelo antes de texturizar: **debería ser el primer render de toda pieza de un juego**. Mostrar avance de diseño sin que discutan el color.

**No:** Si el objeto se reconoce por su material (vidrio, tela, óxido).

## Receta

**Geometría**

- Válvula de compuerta de 1.14 m de alto: cuerpo y bonete por revolución, bridas de 40 cm con 8 pernos.
- Detalle en tres tamaños: cuerpo (40 cm), bridas y volante (33 a 40 cm), tuercas (3 a 4 cm).
- Biseles de 2 a 6 mm en todo. Aquí el bisel **es** el acabado.
- Nada de relieve simulado: si no está modelado, no aparece.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Arcilla | 0.55, 0.50, 0.46 lineal | 0.85 | *Diffuse Roughness* 0.5 |
| Fondo | 0.27, 0.245, 0.225 | 0.95 | mismo tono, mitad de valor |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Principal, izquierda lateral | 150 W | 0.70 × 0.70 m | 5000 K |
| Contraluz en tira, atrás derecha | 30 W | 0.30 × 1.40 m | 6800 K |
| Mundo | 0.10 | — | `#DDE6F0` |

- **Cámara:** 72 mm a 4.2 m, picada suave (17°). Muestra tapa, frente y costado.
- **Color:** AgX, *Medium High Contrast*, exposición 0. Cálido en la luz y frío en la sombra: la única variación de color.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 128 muestras, 8 rebotes: 15 s.
- **Guion:** `scripts/blender/arcilla.py`

## Qué falló y cómo se arregló

- El primer encuadre cortaba el volante. `revisar()` lo cantó antes de mirar: y iba de −0.12 a 1.22.
- Luz de frente y mundo a 0.35: todo gris parejo. Pasé la principal a un costado y bajé el mundo a 0.10.

## Clichés

- Blanco puro quemado, sin medios tonos.
- Oclusión ambiental exagerada que ensucia los rincones.
- Mandar arcilla porque faltó texturizar.

## Prueba de 30 segundos

1. ¿Se ven tres valores en el cuerpo: luz, medio, sombra?
2. ¿Se entiende cómo arma cada pieza con la siguiente?
3. Cubre la sombra del piso: ¿la forma sigue clara?

**Fuente:** Costumbre del oficio; no encontré una fuente primaria que fije valores. Números del guion.
