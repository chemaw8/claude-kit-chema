# Brutalismo

Masa de concreto aparente, módulos repetidos y sombra profunda. La escala la da una persona chiquita.

Muestra: `../muestras.jpg`, renglón 1, cuadro 3.

**Úsalo para:** Edificios y bases de un juego, ciencia ficción sobria. Transmitir peso, permanencia o institución.

**No:** Si el mensaje es cercanía o ligereza.

## Receta

**Geometría**

- Módulo de 3.6 m. Cuatro franjas voladas que crecen hacia arriba: el vuelo pasa de 1.2 a 4.2 m.
- Ventanas remetidas 1.6 m con costillas cada 1.8 m: **la fachada se dibuja con sombra**.
- Una torre ciega vertical detiene las horizontales.
- Bisel de 2 a 3 cm. Personas de 1.75 m y una escalinata dan la escala.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Concreto en tabla horizontal | 0.40, 0.385, 0.36 lineal | 0.88 | tabla de 12 cm |
| Concreto en tabla vertical | 0.37, 0.355, 0.335 | 0.88 | tabla de 15 cm |
| Variación | tono por tabla ±10% | — | más nube grande y chorreado vertical |
| Relieve | veta + junta | — | 12 mm, fuerza 0.7 |
| Vidrio | 0.015, 0.02, 0.024 | 0.06 | casi negro |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Sol bajo y lateral | 4.6 | 0.53° | 4700 K, elevación 33° |
| Mundo | 0.42 | — | `#B9CBE0` |
| Vestíbulo | emisión 1.6 | — | `#FFBE73`, único cálido |

- **Cámara:** 24 mm a 1.65 m del piso, **a nivel**, con `shift_y` 0.215: verticales rectas.
- **Color:** AgX, *Medium High Contrast*, exposición +0.15.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 160 muestras: 17 s.
- **Guion:** `scripts/blender/brutalismo.py`

## Qué falló y cómo se arregló

- Salió bien a la primera vuelta. Lo que más pesó: la junta entre tablas y el tono distinto por tabla.

## Clichés

- Textura de concreto genérica sin huella de cimbra.
- Caja gris sin módulo ni sombra.
- Neblina distópica y cielo verde por omisión.
- Musgo por todos lados.

## Prueba de 30 segundos

1. ¿Hay sombras que miden un piso completo?
2. ¿Encontraste a la persona y cambió el tamaño del edificio?
3. ¿Se distinguen las tablas de la cimbra?

**Fuente:** [Tate](https://www.tate.org.uk/art/art-terms/b/brutalism) (museo): bloques simples y concreto crudo, años 50 y 60; el nombre viene de *béton brut*. El ensayo original de Banham está tras registro y no lo leí.
