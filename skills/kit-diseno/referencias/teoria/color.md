# Color

Fuentes consultadas el 2027-01-01. «Solo resumen» = leí el resumen, no el artículo. «Medición propia» = cálculo corrido aquí; método en `evidencia.md`.
Firmeza: **norma**, **estudio**, **texto del autor**, **costumbre**, **opinión**.

## 1. Contraste mínimo: la norma vigente es WCAG 2.2
- **Dice:** texto normal 4.5:1; texto grande (18 pt, o 14 pt en negrita) 3:1; bordes de control, iconos y partes de gráfica necesarias para entender, 3:1 contra lo que tocan.
- **Fuente y firmeza:** norma ([WCAG 2.2, 1.4.3 y 1.4.11](https://www.w3.org/TR/WCAG22/)).
- **No aplica:** controles desactivados, decoración y logotipos. Si lo desactivado hay que leerlo, dale contraste igual.
- **Comprobar:** calcula, no estimes. Medición propia: `#777` sobre blanco da 4.48 y **falla**. Mide también texto de ayuda, texto de ejemplo en campos, estado «encima» y foco.

## 2. APCA en 2026: segunda opinión, no norma
- **Dice:** WCAG 3 sigue en borrador y **no ha elegido fórmula de contraste**: el borrador del 10 de septiembre de 2026 y el de editores del 9 de diciembre dicen que el algoritmo «está por determinarse». Ninguno de los dos menciona APCA. Quien diga «APCA es el nuevo estándar» se equivoca.
- **Fuente y firmeza:** norma en borrador ([publicado](https://www.w3.org/TR/wcag-3.0/), [de editores](https://w3c.github.io/wcag3/guidelines/)); el W3C recomienda cumplir 2.2 mientras tanto ([introducción](https://www.w3.org/WAI/standards-guidelines/wcag/wcag3-intro/)).
- **No aplica:** para contratos, licitaciones o auditorías APCA no cuenta.
- **Comprobar:** primero pasa 2.2. Luego, si quieres, pide Lc 90 (preferido) o 75 (mínimo) en párrafo y 60 en texto suelto ([guía del autor](https://git.apcacontrast.com/documentation/APCA_in_a_Nutshell)). Si no coinciden, cumple ambos.

## 3. En fondo oscuro, 4.5:1 puede quedarse corto
- **Dice:** según el autor de APCA, la fórmula de WCAG 2 exagera el contraste cuando uno de los colores es casi negro: pasa en número y cuesta leerlo.
- **Fuente y firmeza:** texto del autor, **parte interesada y fuente única** ([por qué APCA](https://git.apcacontrast.com/documentation/WhyAPCA)).
- **No aplica:** en claro sobre blanco el problema es menor.
- **Comprobar:** en modo oscuro apunta a 7:1 en párrafo (margen mío) y mira la captura en un monitor barato con la sala iluminada.

## 4. Paleta pareja con OKLCH: fija L, mueve el tono
- **Dice:** en OKLCH, igual L se ve casi igual de claro en todos los tonos; en HSL no. Medición propia, con «claridad» HSL de 50 %: amarillo da 1.07:1 contra blanco y azul 8.59:1. Con OKLCH L = 0.55 y croma 0.11, los 72 tonos probados quedan entre 4.56 y 5.17.
- **Fuente y firmeza:** texto del autor ([Ottosson](https://bottosson.github.io/posts/oklab/)) y [CSS Color 4](https://www.w3.org/TR/css-color-4/) (borrador candidato del 17-dic-2026); cifras, medición propia.
- **No aplica:** colores de marca fijados por manual: conviértelos y respeta su L.
- **Comprobar:** pasa la paleta a grises. Los colores del mismo escalón deben verse del mismo gris.

## 5. Números listos para claro y oscuro
| Uso | L en OKLCH | Contraste medido (peor tono, a croma máximo) |
|---|---|---|
| Texto de color sobre blanco, o botón de color con letra blanca | ≤ 0.54 | 4.68 |
| Solo icono o borde, sobre blanco | ≤ 0.64 | 3.10 |
| Texto de color sobre `#0f1216` | ≥ 0.65 | 4.91 |
| Igual, con holgura | ≥ 0.75 | 7.47 |
- **Fuente y firmeza:** medición propia en sRGB, los 360 tonos.
- **No aplica:** sobre grises o tarjetas: cada superficie cambia la cuenta. L = 0.55 pasa con croma hasta 0.11 (4.56), pero a croma máximo da 4.498 y **falla**.
- **Comprobar:** recalcula por pareja real texto/superficie, no solo contra blanco y negro. No redondees: 4.498 no es 4.5.

## 6. El croma no alcanza igual para todos los tonos
- **Dice:** a L = 0.55 el cian solo llega a croma 0.095 y el violeta a 0.286. Si pides 0.15 parejo, el navegador recorta y los tonos dejan de ser parejos. Tope común a todos: 0.094 (L 0.55), 0.111 (L 0.65), 0.128 (L 0.75).
- **Fuente y firmeza:** medición propia en sRGB; en pantallas P3 cabe más.
- **No aplica:** si solo usas un color de acento, aprovecha su máximo.
- **Comprobar:** por cada color, ¿está dentro de sRGB? Si no, baja croma, no L. Ojo con el ámbar: a L 0.55 es café (`#976712`). Un aviso amarillo se hace con fondo claro y texto oscuro, no con letra amarilla.

## 7. El modo oscuro se construye, no se invierte
- **Dice:** elige L nuevas (regla 5), baja croma y separa planos con superficies más claras. Para leer, **fondo claro rinde mejor** con vista normal, a toda edad, y la ventaja crece con letra chica. Con cataratas u opacidad en el ojo, el oscuro puede ganar.
- **Fuente y firmeza:** estudio ([Piepenbrock 2013, solo resumen](https://doi.org/10.1080/00140139.2013.790485)); repaso de varios, incluido el de siete personas con opacidad ([NN/g](https://www.nngroup.com/articles/dark-mode/)). Lo de superficies y croma es costumbre.
- **No aplica:** video, juegos, salas oscuras, tableros en pared, preferencia explícita de la persona.
- **Comprobar:** respeta `prefers-color-scheme` y da interruptor. Corre **toda** la tabla de contrastes en los dos modos; sombras y bordes de 1 px suelen desaparecer en oscuro.

## 8. Daltonismo: separa por claridad, no solo por tono
- **Dice:** afecta a cerca de 8 % de hombres y 0.4–0.5 % de mujeres de origen europeo; en la zona metropolitana de la Ciudad de México se midió **5.65 % en hombres**, sobre todo al verde. Rojo y verde con la misma L se confunden.
- **Fuente y firmeza:** estudios ([Birch 2012](https://doi.org/10.1364/JOSAA.29.000313) y [CDMX, censo de 1,646 personas](https://doi.org/10.29105/cienciauanl22.93-2), solo resumen; [Crameri 2020](https://www.nature.com/articles/s41467-020-19160-7)). Simulación propia de deuteranopia: a L 0.55 la distancia rojo–verde cae de 0.228 a 0.014; con rojo L 0.45 y verde L 0.75 queda en 0.291.
- **No aplica:** cuando la forma o el texto ya llevan todo el significado.
- **Comprobar:** en DevTools, «Emular deficiencias de visión» → deuteranopia y protanopia. ¿Sigues sabiendo qué está mal?

## 9. El color nunca va solo
- **Dice:** si el color es lo único que avisa (error, serie, estado, enlace dentro del texto), no cumple nivel A.
- **Fuente y firmeza:** norma ([WCAG 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)).
- **No aplica:** color decorativo que repite algo ya dicho.
- **Comprobar:** imprime en grises. Cada estado debe tener además icono, palabra, posición o trazo.

## 10. Armonía: mismo tono con otra claridad es la apuesta segura
- **Dice:** la armonía y el gusto por el par fueron máximos con **el mismo tono** en distinta claridad o saturación, y bajaron conforme se alejaban los tonos. Los complementarios **no** salieron armónicos. En cambio, una figura gusta más sobre fondo de tono contrastante.
- **Fuente y firmeza:** estudio, n = 48, 992 pares ([Schloss y Palmer 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3037488/)). Hay un modelo con 1,431 pares ([Ou y Luo 2006, solo resumen](https://doi.org/10.1002/col.20208)) que los autores citan en la misma línea.
- **No aplica:** fueron cuadros de color sobre gris en EE. UU., no interfaces completas ni marcas.
- **Comprobar:** base de un tono en 4–6 claridades más un acento lejano usado en poca área. ¿El acento aparece solo en lo que se quiere tocar?

## 11. De Itten, quédate con dos contrastes
- **Dice:** propuso siete: tono, claro-oscuro, cálido-frío, complementarios, simultáneo, saturación y extensión (área). **Aguantan** claro-oscuro (es lo que hace legible) y simultáneo (fenómeno real de percepción). **No aguanta** que los complementarios sean armónicos por serlo.
- **Fuente y firmeza:** lista, de [fuente secundaria](http://www.worqx.com/color/itten.htm) (no pude abrir el libro); el desmentido, del estudio de la regla 10, que pone a prueba la misma idea en Chevreul, no a Itten por nombre.
- **No aplica:** como ejercicio de taller sigue siendo útil para variar una paleta.
- **Comprobar:** si alguien justifica una paleta con la rueda de color, pide la tabla de contrastes y una prueba con gente.

## 12. El mismo color cambia según lo que lo rodea (Albers)
- **Dice:** no elijas un color en la muestra, sino en su lugar y a su tamaño real. Un gris sobre azul se ve cálido; un trazo fino se ve más pálido que el mismo color en bloque.
- **Fuente y firmeza:** el contraste simultáneo es fenómeno conocido (lo usa como tal Schloss 2011). lo que Albers escribió sobre esto en *Interaction of Color* está citado en `../estilos/bauhaus.md`.
- **No aplica:** cálculos de contraste, que no dependen del entorno.
- **Comprobar:** recorta el color de la captura junto a su vecino, en el tamaño final, en claro y en oscuro. Si dos series «iguales» se ven distintas, da el mismo fondo a ambas: «mismo color, mismo fondo» ([Few, regla 1](https://www.perceptualedge.com/articles/visual_business_intelligence/rules_for_using_color.pdf)).

## 13. Color en datos: gris de base y un acento
- **Dice:** usa color solo si responde a una diferencia de significado; lo demás, suave o gris. Ejes y cuadrícula, apenas visibles.
- **Fuente y firmeza:** texto del autor ([Few, reglas 3, 4, 5 y 7](https://www.perceptualedge.com/articles/visual_business_intelligence/rules_for_using_color.pdf)).
- **No aplica:** mapas temáticos o series que la gente reconoce por color (líneas del Metro).
- **Comprobar:** ¿qué significa cada color? Si la respuesta es «nada, para que no se vea triste», va en gris.

## 14. Escala de cantidad: que la claridad suba siempre
- **Dice:** para de menos a más, una rampa donde la claridad cambie en un solo sentido. El arcoíris inventa saltos que no están en los datos y se rompe con daltonismo y en grises.
- **Fuente y firmeza:** consenso con matices ([Crameri 2020](https://www.nature.com/articles/s41467-020-19160-7); [Liu y Heer 2018, solo resumen](https://doi.org/10.1145/3173574.3174172)). **En contra:** escalas que forman categorías ayudan a distinguir rasgos globales de la distribución ([2022, tres experimentos, solo resumen](https://doi.org/10.1109/tvcg.2022.3214771)).
- **No aplica:** datos con centro real (meta, cero): escala de dos brazos con centro neutro.
- **Comprobar:** pasa la leyenda a grises: ¿sigue ordenada? Ya probadas: viridis, cividis y las de Crameri.

## 15. Categorías: entre 6 y 12 colores como tope
- **Dice:** en marcas pequeñas y separadas solo se distinguen de 6 a 12 colores, contando fondo y grises.
- **Fuente y firmeza:** texto del autor ([Munzner, diapositivas](https://www.cs.ubc.ca/~tmm/talks/minicourse14/vad16bryan.pdf)). En la práctica, apunta a 5 o 6 (costumbre).
- **No aplica:** si cada serie lleva su nombre al lado, el color deja de cargar el trabajo.
- **Comprobar:** tapa los nombres y empareja serie con leyenda. Más de un error: etiqueta directa, «Otros» o gráficas pequeñas repetidas.

## 16. Color y cultura en México: prueba, no recites listas
- **Dice:** las asociaciones entre color y emoción se parecen mucho entre países (r promedio = 0.88 en 30 naciones, 4,598 personas), con ajustes por lengua y cercanía. Las tablas de «qué significa el morado en México» que circulan no traen datos.
- **Fuente y firmeza:** estudio ([Jonauskaite 2020](https://journals.sagepub.com/doi/10.1177/0956797620948810)); en el texto que obtuve **no aparece México**, así que no afirmo que esté en la muestra. Un estudio exploratorio con 57 personas de México entre 599 de ocho países halló diferencias en armonía ([2024, solo resumen](https://doi.org/10.3390/arts13020053)). **No encontré** un estudio sólido sobre color y marcas en México.
- **No aplica:** símbolos con uso fijado (bandera, señales, semáforo): ahí sí hay código.
- **Comprobar:** enseña la pieza a cinco personas del público y pregunta «¿a qué te recuerda?» antes de explicar. Anota si alguien dice un partido, un banco o una tienda (esto último es precaución mía).
