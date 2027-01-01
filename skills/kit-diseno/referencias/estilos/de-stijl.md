# De Stijl (1917-1931)
> Citas consultadas el 2027-01-01. **[T]** lo dice el autor · **[M]** medido por mí en una reproducción digital de la obra · **[P]** propuesta mía para hoy, no regla histórica. Los hex salen de fotos de museo: la tinta real cambia con papel, luz y cámara.

## 1. En una frase
Persigue un equilibrio universal hecho de opuestos desiguales (vertical/horizontal, color/vacío); rechaza la imitación de la naturaleza, la curva, la simetría y el sello individual.

## 2. La teoría, con sus palabras
- **Manifiesto I, 1918 (equilibrio, no individuo):** lo nuevo es "a balance between the universal and the individual"; se llega "by abolishing natural form". [Reading Design](https://www.readingdesign.org/de-stijl-manifesto)
- **Mondrian, 1926 (medios mínimos):** planos rectangulares "in primary colors (red, blue, and yellow) and in non-color (white, black, and gray)". [citado por Tufte](https://gwern.net/doc/design/typography/rubrication/1990-tufte-envisioninginformation-ch5-byrneseuclid.pdf)
- **Mondrian (mucho vacío, poco color):** "equilibrium involves a large uncolored surface or an empty space, and a rather small colored surface." [mismo](https://gwern.net/doc/design/typography/rubrication/1990-tufte-envisioninginformation-ch5-byrneseuclid.pdf)
- **Mondrian (prohibición útil):** "All symmetry shall be excluded." [mismo](https://gwern.net/doc/design/typography/rubrication/1990-tufte-envisioninginformation-ch5-byrneseuclid.pdf)
- **Van Doesburg, 1924 (los planos siguen más allá):** las superficies "may be visualized as extending infinitely"; la arquitectura nueva es "open" y "anti-decorative": el color no adorna, es "its organic medium of expression". [*Towards a plastic architecture*](https://web.archive.org/web/20051128042504/http://caad.arch.ethz.ch/teaching/nds/ws97/script/text/doesburg.html)
- **MITO: «cuadrícula con cuadros de colores».** Es lo contrario de una cuadrícula regular: ninguna división se repite. Y Mondrian rompe su propia proporción: en la obra de 1930 el rojo ocupa más de la mitad [M]. La regla es equivalencia entre desiguales, no un porcentaje fijo.

## 3. Traducido a decisiones medibles
- **Retícula y proporciones:** divide el plano con 2 a 4 líneas que no caigan en 1/2 ni 1/3. [M] En la obra de 1930 la vertical principal está a 23-26 % del ancho y la horizontal a 71-74 % de la altura. Al menos dos planos tocan el borde, sin línea que los cierre.
- **Grosor de línea [M]:** no es único: las principales miden cerca de 3 % del lado y una corta, cerca de 6 %, el doble.
- **Tipografía:** Archivo o Work Sans (OFL), 700 para título y 400 para texto; mayúsculas solo en rótulos. Bloques rectangulares ajustados a un plano; título 4 veces el cuerpo [P]. Izquierda. No dibujes letras de cuadritos para leer.
- **Color:**

| Rol | Hex | OKLCH | Uso | Tomado de |
|---|---|---|---|---|
| blanco | `#E9E9E9` | `oklch(0.934 0.000 90)` | 50-70 % según el texto | Mondrian, *Composición con rojo, azul y amarillo*, 1930 |
| rojo | `#DB2519` | `oklch(0.574 0.216 29)` | 10-20 % (55 % en esa obra) | misma obra |
| azul | `#025D9E` | `oklch(0.469 0.128 249)` | 5 % | misma obra |
| amarillo | `#EFDC6E` | `oklch(0.888 0.132 100)` | 1-3 % | misma obra |
| negro | `#0B1412` | `oklch(0.181 0.014 179)` | 6-8 %, en líneas | misma obra |

- **Contraste WCAG 2.2 calculado (:1).** Texto normal (≥4.5): negro sobre blanco 15.4; blanco sobre azul 5.64; blanco puro sobre rojo 4.89; negro sobre amarillo 13.47. Solo texto grande o iconos (3 a 4.49): blanco sobre rojo 4.03. Nunca texto (<3): amarillo sobre blanco 1.14.
- **Forma y línea:** solo rectas a 90°. La diagonal es de Van Doesburg (contracomposición), no de Mondrian: si la usas, que sea toda la pieza.
- **Imagen:** ninguna, o una foto tratada como un plano más, a sangre y sin marco.
- **Espacio:** el blanco es un plano con tamaño propio, no un margen.
- **Textura y material:** pintura mate; en objetos, madera o lámina pintada que oculta la veta.
- **Movimiento:** los planos se deslizan en un eje y cambian la proporción, 250-400 ms; nunca giran ni rebotan [P].

## 4. En cada medio
- **Interfaz:** paneles de tamaño desigual según uso; líneas gruesas solo entre zonas; un panel de color para el estado principal.
- **Lámina o documento:** una división asimétrica que se mantiene toda la presentación; color en un plano por lámina.
- **Cartel:** el texto ocupa un plano como si fuera color; un bloque sale por el borde.
- **Logotipo:** dos o tres rectángulos en relación irrepetible; probar en negro antes de pintar.
- **Escena 3D:** planos que se cruzan y se pasan de la esquina, como en Rietveld; extremos de las barras en otro color para mostrar que siguen.

## 5. Cuándo sí y cuándo no
- **Sí:** arquitectura, mobiliario, museos, editorial, plantas y mapas. Comunica claridad y utopía sobria.
- **No:** salud emocional, alimentos, naturaleza, infancia temprana. Muy reconocible: fácil que se lea como cita a Mondrian.
- **Accesibilidad:** blanco puro sobre rojo sí pasa; amarillo sobre blanco, nunca. No uses rojo y azul como única diferencia.

## 6. Lo que lo vuelve disfraz
- Cuadrícula pareja pintada al azar → divisiones desiguales y un solo peso mayor.
- Los tres primarios del mismo tamaño → uno grande, uno chico, uno mínimo.
- Marco negro alrededor de todo → planos abiertos al borde.
- Líneas idénticas → dos grosores con razón.
- Estampar «Mondrian» en un objeto curvo → que la estructura del objeto sean los planos.

## 7. Tres obras para mirar
- **Piet Mondrian, *Composición con rojo, azul y amarillo*, 1930.** Un rojo enorme se equilibra con un azul pequeño y un amarillo mínimo. [Commons](https://commons.wikimedia.org/wiki/File:Piet_Mondriaan,_1930_-_Mondrian_Composition_II_in_Red,_Blue,_and_Yellow.jpg) (la pieza está en la Kunsthaus Zürich)
- **Gerrit Rietveld, silla Roja y azul, 1918-1923.** Planos y barras de medida comercial; se diseñó en 1918 y el color llegó hacia 1923: primero la estructura, luego los primarios. [MoMA](https://www.moma.org/collection/works/4044)
- **Gerrit Rietveld, carrito *Bolderwagen*, h. 1918-1923.** El sistema resuelve un juguete útil. [V&A](https://collections.vam.ac.uk/item/O89395/)

## 8. Prueba de 30 segundos
1. ¿Ninguna división cae en la mitad ni se repite?
2. ¿Hay un plano claramente mayor y otro mínimo que lo compensa?
3. ¿Algún plano sigue más allá del borde?
4. ¿Cero curvas, sombras y simetrías?
5. ¿Si cambio un color de lugar, se cae el equilibrio? (Debe caerse.)
