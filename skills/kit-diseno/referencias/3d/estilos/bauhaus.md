# Bauhaus y geometría pura

Cinco sólidos, tres primarios, blanco, negro y una luz dura. Lo interesante es la tensión entre piezas, no las piezas.

Muestra: `../muestras.jpg`, renglón 1, cuadro 2.

**Úsalo para:** Portadas, separadores, identidad con rigor. Ejercicio para aprender composición: no hay dónde esconderse.

**No:** Si el tema pide calidez o una historia.

## Receta

**Geometría**

- **Todo sale de un módulo de 0.5 m**: esfera 1.0, cono 1.0 × 1.5, cubo 0.5, disco 2.5, columna 0.25 × 2.5.
- El disco rojo ancla el fondo; la barra a 18° rompe la cuadrícula; la esfera chica equilibra arriba a la derecha.
- Curvas de 96 a 192 lados: en geometría pura, una faceta es un error.
- Biseles de 3 a 4 mm: casi filo.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Rojo | `#C8281E` | 0.55 | disco y cubo |
| Azul | `#1D4E9E` | 0.55 | esfera y cuarto de círculo |
| Amarillo | `#F0B414` | 0.55 | cono y punto |
| Negro / blanco / gris | `#191919` `#F2EEE4` `#8E8C86` | 0.5 a 0.8 | estructura |
| Fondo | `#E9DFC8` | 0.9 | crema, no blanco |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Sol duro, desde el frente a la izquierda | 2.3 | 0.6° | elevación 38° |
| Mundo | 0.38 | — | `#F4EEDF` |

- **Cámara:** 76 mm a 12.9 m: casi sin perspectiva. Nada se corta.
- **Color:** Standard, exposición 0. AgX convierte el rojo en ladrillo.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 128 muestras: 10 s.
- **Guion:** `scripts/blender/bauhaus.py`

## Qué falló y cómo se arregló

- Sol a 4.2 quemó la crema (canal al máximo) y el rojo se fue a naranja. Bajó a 2.3.
- Con 105 mm cortaba disco y barra; con 80, los listones. Quedó en 76.

## Clichés

- Círculo, cuadrado y triángulo en fila, del mismo tamaño.
- Póster con tipografía Futura encima y ya.
- Brillo de plástico o degradados.
- Confundirlo con Memphis: aquí no hay patrones ni adorno.

## Prueba de 30 segundos

1. ¿Hay una pieza dominante, una segunda y el resto?
2. ¿La sombra forma parte de la composición?
3. Quita una pieza: ¿se cae el equilibrio? Si no, sobraba.

**Fuente:** [Getty, *Form and Color*](https://www.getty.edu/research/exhibitions_events/exhibitions/bauhaus/new_artist/form_color/) (museo): el curso inicial partía de punto, línea, plano y color. La receta 3D es interpretación mía.
