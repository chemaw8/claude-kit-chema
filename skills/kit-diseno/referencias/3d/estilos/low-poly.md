# Low-poly bien hecho

Pocas caras, grandes y planas, donde **cada cara es una decisión de color**. No es un modelo detallado al que se le bajaron polígonos.

Muestra: `../muestras.jpg`, renglón 2, cuadro 1.

**Úsalo para:** Juego estilizado, mapa, ilustración de encabezado. Cuando hay que producir muchas piezas coherentes rápido.

**No:** Si el resto del mundo es realista: se verá como error, no como estilo.

## Receta

**Geometría**

- Terreno de 14 × 14 m, triángulos de unos 42 cm. Vértices movidos ±13 cm: sin eso se nota la cuadrícula.
- Diagonales alternadas para que la luz no marque una dirección.
- Pinos: 3 conos de 7 lados y tronco de 6, con giro propio. 95 árboles y 26 rocas: 8 mil triángulos en total.
- Cabaña con el único techo rojo: es el foco.
- **Tamaño de cara parecido en todo.** Mezclar facetas enormes y diminutas rompe el estilo.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Pasto (2) | `#7FA650` `#98B85A` | 0.9 | sorteado por cara |
| Roca (2) y nieve | `#8C8480` `#A59C94` `#F3F1EA` | 0.9 | por pendiente y altura |
| Pino (2) | `#2F6B4F` `#3F8058` | 0.9 | uno por árbol |
| Agua | `#4FA3B5` | 0.18 | lo único que brilla |
| Techo | `#C4553B` | 0.9 | una sola vez |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Sol bajo, lateral izquierdo | 3.6 | 1.5° | 4300 K, elevación 24° |
| Mundo | 0.55 | — | `#9CC3DB` |

- **Cámara:** 42 mm, a 3.5 m de altura, mirando al río que entra en diagonal.
- **Color:** Standard, exposición 0: los colores salen como se eligieron. Cielo en degradado `#F6DDB8` → `#8FC1D9`, visible solo para la cámara.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 96 muestras: 13 s.
- **Guion:** `scripts/blender/low-poly.py`

## Qué falló y cómo se arregló

- El cielo era del mismo color que la luz de relleno y salió gris. Lo separé con *Light Path*.
- Un pino tapaba la cabaña. Ahora el reparto respeta la línea entre cámara y foco.

## Clichés

- Suavizar las normales: pierde la faceta.
- Un color por objeto, sin variar por cara.
- Degradado morado y naranja de fondo.
- Árboles idénticos en fila.

## Prueba de 30 segundos

1. ¿Se cuentan menos de 15 colores?
2. ¿El ojo va al foco en un segundo?
3. ¿Las sombras largas dibujan el relieve?
4. ¿Todas las facetas son de tamaño parecido?

**Fuente:** Silueta y claridad de lectura: [Mitchell et al., Valve 2007](https://cdn.akamai.steamstatic.com/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf) (texto original). Lo demás, costumbre.
