# Plastilina y claymorphism

Objeto amasado a mano: volumen gordo, huella de dedo, nada recto. El *claymorphism* de interfaz es su primo liso: formas infladas, pastel y sin huellas.

Muestra: `../muestras.jpg`, renglón 2, cuadro 4.

**Úsalo para:** Personajes amables, infantil, explicar algo técnico sin intimidar. Versión lisa: iconos de aplicación.

**No:** Banca, salud seria o algo que deba verse preciso.

## Receta

**Geometría**

- Caracol de 1.3 m. Todo sale de churros (curvas con grosor variable) y bolas aplastadas.
- Concha: dos churros enrollados juntos 2.5 vueltas, con radio decreciente.
- **Desplaza la malla de verdad**: ruido de nubes de 11 cm; 4 a 12 mm en las piezas, 50 mm en el pasto.
- Las piezas se encajan unas en otras, como al pegar plastilina. Ninguna se toca apenas.

| Material | Color | Rugosidad | Nota |
|---|---|---|---|
| Plastilina | 8 colores, `#EE7B6C` `#7A5BA6` `#F3CF9A`… | 0.52 | subsuperficie 0.25, escala 4 mm |
| Huella | anillos, escala 62, distorsión 9 | — | 1.2 mm, solo por manchas |
| Abolladura | ruido 26 | — | 6 mm, fuerza 0.55 |
| Fondo | `#8FC7C9` | 0.9 | liso |

| Luz | Fuerza | Tamaño | Color y ángulo |
|---|---|---|---|
| Principal, arriba a la izquierda | 92 W | 1.20 × 1.20 m | 5200 K |
| Contraluz derecha | 42 W | 0.60 × 1.20 m | 6500 K |
| Mundo | 0.35 | — | `#FFF3E2` |

- **Cámara:** 70 mm a 3.6 m, casi a la altura del personaje, f/8 enfocado en la cara.
- **Color:** AgX, *Medium High Contrast*, exposición +0.35.
- **Render:** 960×640, Cycles por CPU con 8 hilos, 160 muestras, 8 rebotes: 21 s.
- **Guion:** `scripts/blender/plastilina.py`

## Qué falló y cómo se arregló

- Una flor flotaba fuera del pasto y el centro de la concha quedó hueco. Solo se vio mirando.
- Los tallos ahora nacen dentro del pasto.

## Clichés

- Esferas perfectas con textura de huella encima.
- Huellas por todos lados, del mismo tamaño.
- Brillo de plástico (rugosidad menor a 0.35).
- Manos sin cuerpo sosteniendo un teléfono.

## Prueba de 30 segundos

1. Mira solo el contorno: ¿es irregular?
2. ¿Podrías hacerlo con las manos?
3. ¿Las huellas aparecen y desaparecen?

**Fuente:** Costumbre del oficio. Para la versión lisa quita huella y abolladura, y sube el radio de todo; no la rendericé.
