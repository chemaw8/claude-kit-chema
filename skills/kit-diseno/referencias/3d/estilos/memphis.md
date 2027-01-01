# Memphis en 3D

Patrones de laminado, formas absurdas y color pastel con negro. Ordenado por debajo, juguetón por encima.

Muestra: `../muestras.jpg`, renglón 2, cuadro 2.

**Úsalo para:** Eventos, promociones, producto joven. Cuando haga falta energía y sobre seriedad.

**No:** Informe a dirección, duelo, legal o lujo sobrio.

## Receta

**Geometría**

- Los garabatos del muro y el rosa con turquesa van a propósito: es lo que la gente reconoce. Para acercarte a la obra original, quítalos y deja una sola construcción (`../../estilos/memphis.md`).
- Tótem de piezas que no «deberían» ir juntas: cono, esfera, disco rayado, cono, bola.
- Patrones en solo 3 o 4 piezas: damero, rayas, puntos. El resto es liso y descansa la vista.
- Puntos hechos con geometría; garabatos de muro de 2 a 3 cm de radio, **separados del muro para que den sombra**.
- Alturas distintas, centro libre, un arco.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Muro / piso | `#7FD1C0` / `#F6A9BE` | 0.5 | dos pastel opuestos |
| Fuertes | `#F2654E` `#F9CF3A` `#3A62D8` | 0.5 | una o dos piezas cada uno |
| Suave | `#B9A3E3` | 0.5 | descanso |
| Patrón | `#17161B` sobre `#F7F3EC` | 0.5 | corte duro, sin degradado |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Sol suave, desde el frente a la izquierda | 2.1 | 2.0° | elevación 44° |
| Mundo | 0.52 | — | `#FFF6F2` |

- **Cámara:** 62 mm a 10 m, altura 2.35 m. Casi de frente, como aparador.
- **Color:** Standard, exposición 0.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 128 muestras: 9 s.
- **Guion:** `scripts/blender/memphis.py`

## Qué falló y cómo se arregló

- Los puntos eran una textura 3D cortada por un cilindro: salían de tamaños distintos. Ahora son 56 discos.
- El gusano azul flotaba. Lo acosté.

## Clichés

- Patrón en todo: se vuelve ruido.
- Confeti como textura plana, sin sombra.
- *Corporate Memphis*: personajes planos de brazos largos. Es otra cosa.
- Tonos neón.

## Prueba de 30 segundos

1. ¿Hay al menos la mitad del cuadro en color liso?
2. ¿El negro aparece repartido en 3 o más lugares?
3. ¿Alguna pieza te hace sonreír?

**Fuente:** [Memphis Group](https://en.wikipedia.org/wiki/Memphis_Group) (enciclopedia): laminado, terrazo, color y asimetría; grupo disuelto en 1987. No pude abrir la página del V&A.
