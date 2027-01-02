# Material (1 a 3 Expressive, vigente al cierre de 2026)

## 1. En una frase

**Persigue** un solo sistema que guíe la atención en cualquier pantalla; **rechaza** el efecto sin función y, desde 2025, la uniformidad sosa. Es sistema con teoría, componentes y código, no un acabado.

## 2. La teoría, con sus palabras

- **El material es la metáfora (2014).** «Grounded in tactile reality, inspired by the study of paper and ink» ([Material 1, principios](https://m1.material.io/)). Bordes y superficies avisan qué se puede tocar.
- **«Bold, graphic, intentional»** y **«Motion provides meaning»** ([Material 1, principios](https://m1.material.io/)): tipografía y espacio crean jerarquía; el movimiento conserva la continuidad.
- **De la sombra al tono (3).** «Use shadows only when required»; la elevación se indica con color de superficie ([Material 3, elevación](https://m3.material.io/styles/elevation/overview)).
- **Roles, no colores.** Cada relleno tiene su par «on…»; el sistema garantiza mínimo 3:1 ([Material 3, roles de color](https://m3.material.io/styles/color/roles)). **Ojo:** 3:1 no alcanza para texto normal (4.5:1); mide los tuyos.
- **Expressive (2025).** «Be bold and dare to embrace tension», pero «Use abstract shapes sparingly» ([Material 3, forma](https://m3.material.io/styles/shape/overview-principles)). Dos esquemas de movimiento por resortes: *expressive* y *standard*, este para productos utilitarios ([Material 3, movimiento](https://m3.material.io/styles/motion/overview/how-it-works)).
- **Su prueba:** 46 estudios y más de 18 000 participantes; con 10 apps y lentes que siguen la mirada, los elementos clave se vieron hasta 4 veces más rápido, y quienes tienen 45 o más los hallaron tan rápido como los jóvenes ([Google Design, investigación](https://design.google/library/expressive-material-design-google-research)). Es Google evaluando lo suyo; «hasta» es el mejor caso, y el ejemplo del botón cambia a la vez tamaño, lugar y color.
- **Vigencia:** sigue siendo Material 3; en 2026 Compose Material 3 1.5.0 pasó a estable con las API Expressive, y Android es «Compose-first» ([Material 2026 Wrapped, 2026-12-17](https://m3.material.io/blog/2026-wrapped)). No encontré un «Material 4».

## 3. Traducido a decisiones medibles

*Las medidas sin enlace son punto de partida mío, no norma del estilo. Origen del color: **medido** = muestreado de una foto de la obra (la luz y la cámara lo desvían); **guía** = publicado por su autor; **costumbre** = uso extendido; **propuesta** = elegido por mí.*
- **Retícula:** múltiplos de 4 y 8 dp; una acción principal por pantalla, grande y abajo al alcance del pulgar.
- **Tipografía:** Google Sans Flex o Roboto Flex (OFL). Escala guía: 57, 45, 36, 32, 28, 24, 22, 16, 14, 12, 11 sp; la variante enfatizada sube un peso ([MDC, tipografía](https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Typography.md)).

| Color | Hex | OKLCH | Uso | Origen | Contra #fef7ff | Contra #1d1b20 |
|---|---|---|---|---|---|---|
| Surface | `#fef7ff` | `oklch(98.4% 0.013 322)` | fondo, 65 % | guía, neutral 98 | — | 16.23:1 |
| On surface | `#1d1b20` | `oklch(22.7% 0.010 304)` | texto, 12 % | guía, neutral 10 | 16.23:1 | — |
| Primary | `#6750a4` | `oklch(49.6% 0.130 294)` | acción principal, 6 % | guía, primary 40 | 6.12:1 | 2.65:1 |
| Primary container | `#eaddff` | `oklch(91.8% 0.048 303)` | contenedor, 10 % | guía, primary 90 | 1.22:1 | 13.24:1 |
| Secondary | `#625b71` | `oklch(48.6% 0.036 300)` | apoyo, 3 % | guía, secondary 40 | 6.13:1 | 2.64:1 |
| Tertiary | `#7d5260` | `oklch(49.0% 0.061 358)` | contraste, 2 % | guía, tertiary 40 | 6.14:1 | 2.64:1 |
| Error | `#b3261e` | `oklch(50.1% 0.178 29)` | error, 1 % | guía, error 40 | 6.21:1 | 2.61:1 |

- Valores de la [paleta base en material-web](https://raw.githubusercontent.com/material-components/material-web/main/tokens/versions/v0_192/_md-ref-palette.scss). El morado es **de fábrica**: genera el tuyo desde tu color con `material-color-utilities`.
- **Forma:** radios 0, 4, 8, 12, 16, 20, 28, 32, 48 dp y completo ([MDC, forma](https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Shape.md)). Mezcla redondo y recto para tensión; cambio de forma solo al interactuar.
- **Sombra:** primero tono; sombra para lo que flota de verdad. Pocos niveles.
- **Movimiento:** resortes para vistas de Android: rápido 0.9 / 1400, normal 0.9 / 700, lento 0.9 / 300 (amortiguación / rigidez); en color y opacidad, amortiguación 1 ([MDC, movimiento](https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md)).
- **Imagen:** recorte en forma abstracta solo en lo decorativo. **Textura:** ninguna.

## 4. En cada medio

- **Interfaz:** usa los componentes reales y cambia tema, forma y tipo antes de inventar.
- **Lámina o documento:** toma los roles (surface, container, primary) como sistema; sin barras ni botones flotantes dibujados.
- **Cartel:** una forma de la biblioteca a gran escala y tipo enfatizado.
- **Logotipo:** no corresponde; Material viste al producto, no a la marca.
- **Escena 3D:** capas delgadas con separación medible y una luz; para paneles dentro del juego.

## 5. Cuándo sí y cuándo no

- **Sí:** Android, herramientas internas que deben salir rápido, equipos sin diseñador.
- **No:** marca que deba distinguirse; iOS nativo. Google mismo dice que lo expresivo de un reproductor puede no servir en banca ([Google Design, investigación](https://design.google/library/expressive-material-design-google-research)).
- **Contraste:** texto 16.23:1; blanco sobre primary 6.44:1; primary sobre su container 4.99:1. Objetivo táctil: WCAG AA pide 24 × 24 px ([W3C, WCAG 2.5.8](https://raw.githubusercontent.com/w3c/wcag/main/understanding/22/target-size-minimum.html)); Android suele manejar 48 dp (no abrí esa guía).

## 6. Lo que lo vuelve disfraz

- Morado de fábrica → color de marca y esquema generado.
- Todo en tarjetas con sombra → tono de superficie y espacio.
- Botón flotante sin acción dominante → quítalo.
- Formas de galleta y flor por todos lados → un momento, no el sistema.
- Rebote en cada transición → esquema *standard* en herramientas de trabajo.

## 7. Tres obras o productos para mirar

- [m3.material.io](https://m3.material.io/): la guía viva, hecha con su propio sistema.
- [Catálogo de componentes Android](https://github.com/material-components/material-components-android/tree/master/catalog): comportamiento real y código.
- [Reloj de Google](https://play.google.com/store/apps/details?id=com.google.android.deskclock): app utilitaria de Google para ver el sistema en uso.

## 8. Prueba de 30 segundos

1. ¿Se ve cuál es la acción principal en 1 segundo?
2. ¿Cada color viene de un rol con su par?
3. ¿Mediste 4.5:1 y no te confiaste del 3:1?
4. ¿Las sombras son solo de lo que flota?
5. ¿Se reconoce tu marca sin el logotipo?
