# Bauhaus (1919-1933)
> Citas consultadas el 2027-01-01. **[T]** lo dice el autor · **[M]** medido por mí en una reproducción digital de la obra · **[P]** propuesta mía para hoy, no regla histórica. Los hex salen de fotos de museo: la tinta real cambia con papel, luz y cámara.

## 1. En una frase
Persigue que arte, oficio e industria resuelvan juntos objetos para muchos, partiendo del material y de la función; rechaza el adorno heredado y la jerarquía entre artista y artesano. No es una sola estética: Itten, Klee, Kandinsky, Albers, Moholy-Nagy y Bayer se contradicen, así que elige a cuál sigues.

## 2. La teoría, con sus palabras
- **Gropius, 1919 (arte y oficio sin clases):** "Let us create a new guild of craftsmen, without the class distinctions which raise an arrogant barrier between craftsman and artist." [MoMA, *Bauhaus 1919-1928*](https://www.moma.org/documents/moma_catalogue_2735_300190238.pdf)
- **Albers (primero el material, luego la forma):** "Economy of form depends on function and material. The study of the material must, naturally, precede the investigation of function." [mismo catálogo, p. 116](https://www.moma.org/documents/moma_catalogue_2735_300190238.pdf). Y sobre color: "color deceives continually" ("el color engaña siempre"): se prueba en contexto, no se deduce de una rueda. [*Interaction of Color*](https://static1.squarespace.com/static/58584cab9f7456737a53b75a/t/64a19937919d5e02c85a743e/1688312126264/Josef/+Albers-/+Interaction/+of/+Color.pdf)
- **Moholy-Nagy, 1923 (claridad antes que estética):** "Legibility-communication must never be impaired by an a priori esthetics. Letters may never be forced into a preconceived framework, for instance a square." Pide también usar todas las direcciones de línea, "not only horizontal". [*The New Typography*](https://t-y-p-o-g-r-a-p-h-y.org/media/pdf/The-New-Typography.pdf)
- **Bayer (un solo alfabeto):** "why should we write and print with two alphabets? […] we do not speak a capital A and a small a." Es un argumento de economía de taller, no de lectura. [mismo catálogo](https://www.moma.org/documents/moma_catalogue_2735_300190238.pdf)
- **Klee (la línea es un punto que camina):** "An active line on a walk, moving freely, without goal." [*Pedagogical Sketchbook*](https://monoskop.org/images/0/07/Klee_Paul_Pedagogical_Sketchbook_1953.pdf)
- **Tschichold, el puente (1925 y 1930):** "The new typography is oriented towards purpose" ([cita de *Elementare Typographie*](https://medium.com/backtovisuals/the-design-principles-that-annoyed-hitler-a2bb0580b727), fuente secundaria). En 1930: el blanco deja de ser fondo pasivo y es "un élément actif"; prefiere el rojo por su contraste con el negro. [AMG 19](https://productiontype.com/article/jan-tschichold-what-is-new-typography-and-what-does-it-want). No fue maestro del Bauhaus.
- **MITO: «triángulo = amarillo, cuadrado = rojo, círculo = azul».** Kandinsky sí lo escribió ("the acute angle has a yellow colour within", [*Point and Line to Plane*, pp. 72-74](https://archive.org/details/pointlinetoplane00kand)), pero no es ley de percepción. Dos pruebas de asociación no la hallaron ([n=36](https://www.frontiersin.org/articles/10.3389/fpsyg.2013.00616/full); [réplica, n=38](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0116954)) y los resultados del cuestionario de 1923 nunca se publicaron ([tesis de Oxford](https://ora.ox.ac.uk/objects/uuid:04e2073a-b64d-406d-b87c-5e17d88ed5ad/files/dft848q674)). Moholy pintó ese año un medio disco amarillo.
- **MITO: «la forma sigue a la función» es del Bauhaus.** Es de Louis Sullivan, 1896: "form ever follows function". [texto](https://www.giarts.org/article/tall-office-building-artistically-considered-excerpt)
- **Ojo con Itten:** sus siete contrastes (tono, claro-oscuro, frío-cálido, complementario, simultáneo, saturación, extensión) sirven como lista de ejercicios. Una [revisión de 2023](https://www.aic-publishing.org/ojs/index.php/JAIC/article/download/287/274/548) reconoce su valor, pero recoge la crítica de que muchas de sus afirmaciones no resisten la ciencia del color actual.

## 3. Traducido a decisiones medibles
- **Retícula y proporciones:** un eje dominante girado y todo lo demás a 90° de él. [M] En el cartel de Schmidt el texto sube unos 29-30°. [P] Usa un solo ángulo (30° o 45°) por pieza; en pantallas de trabajo, 0° y 12 columnas.
- **Tipografía:** Jost (OFL, inspirada en palos secos alemanes de los años 20) 400/700; para texto largo, Work Sans (OFL). [P] Título = 4 a 6 veces el cuerpo; máximo 2 tamaños más. Alineación a la izquierda. Minúsculas solo en títulos cortos: en español quitan nombres propios y siglas. Albers mismo desaconsejaba el palo seco en texto corrido.
- **Color:**

| Rol | Hex | OKLCH | Uso | Tomado de |
|---|---|---|---|---|
| fondo cálido | `#F4B549` | `oklch(0.813 0.141 78)` | 45 % (en cartel) o 0 % | J. Schmidt, cartel 1923 |
| negro | `#100B11` | `oklch(0.159 0.015 321)` | 20-25 % | J. Schmidt, cartel 1923 |
| rojo | `#B92F1B` | `oklch(0.520 0.178 31)` | 5-8 % | J. Schmidt, cartel 1923 |
| papel | `#F9F2D6` | `oklch(0.959 0.037 95)` | 60-70 % (en documento) | Moholy-Nagy, postal 7, 1923 |
| amarillo | `#FED514` | `oklch(0.882 0.178 95)` | hasta 12 % | Moholy-Nagy, postal 7 |
| azul | `#457E94` | `oklch(0.563 0.069 225)` | 1-3 % | Kandinsky, postal de la exposición, 1923 |

- **Contraste WCAG 2.2 calculado (:1).** Texto normal (≥4.5): negro sobre papel 17.34; negro sobre fondo cálido 10.71; rojo sobre papel 5.36. Solo texto grande o iconos (3 a 4.49): papel sobre azul 4.0; rojo sobre fondo cálido 3.31. Nunca texto (<3): amarillo sobre papel 1.26.
- **Forma y línea:** círculo, barra y cuarto de círculo que *se cruzan* y muestran el traslape con otro color o una trama. Línea de un grosor; la segunda línea, 4 veces más gruesa o más delgada, nunca «casi igual» [P].
- **Imagen:** fotografía o fotomontaje recortado sobre plano liso, no ilustración dibujada (Moholy y Tschichold lo piden).
- **Espacio:** asimétrico; el vacío mayor queda junto al elemento mayor. [P] 40 % o más sin ocupar.
- **Textura y material:** el real (papel, tubo de acero, vidrio) o trama de puntos litográfica; sin vetas falsas.
- **Movimiento:** giro o traslación de una pieza rígida, 200-400 ms, sin rebote [P].

## 4. En cada medio
- **Interfaz:** una acción por pantalla en rojo; componentes sin sombra, separados por plano de color. El color codifica tipo de dato, no decora.
- **Lámina o documento:** barra negra estructural a un tercio, título a la izquierda y una figura que *es* la gráfica (arco = porcentaje real).
- **Cartel:** una diagonal, tres elementos, texto girado con ella en un solo bloque legible.
- **Logotipo:** construido con compás y regla; debe sobrevivir en un color a 16 px.
- **Escena 3D:** primitivas que cargan unas a otras (cilindro sostiene losa), materiales mate, una luz dura que dibuje la sombra como otra figura.

## 5. Cuándo sí y cuándo no
- **Sí:** educación, cultura, talleres, lanzamiento de un método, tablero con pocas categorías. Comunica método y optimismo constructivo.
- **No:** salud, duelo, lujo clásico o textos legales largos. Choca con pantallas de mucha densidad.
- **Accesibilidad:** rojo sobre amarillo no alcanza para texto; texto girado solo en piezas que no haya que leer para operar.

## 6. Lo que lo vuelve disfraz
- Triángulo, cuadrado y círculo primarios regados → una figura con trabajo que hacer (contener, señalar, medir).
- Rojo, amarillo y azul en partes iguales → un color dominante y otro mínimo.
- Todo en minúsculas geométricas, incluso párrafos → solo el título.
- Mosaico de cuartos de círculo de plantilla → un solo cruce grande con traslape.
- Textura «papel viejo» → plano limpio; la época no es el método.
- Frase «form follows function» como adorno → muestra qué función decidió la forma.

## 7. Tres obras para mirar
- **Joost Schmidt, cartel Staatliches Bauhaus Ausstellung, 1923.** Un eje girado ordena figura y texto. [MoMA](https://www.moma.org/collection/works/6235)
- **László Moholy-Nagy, postal 7, 1923.** Traslape, trama y un azul mínimo que tensa todo. [Letterform Archive](https://exhibitions.letterformarchive.org/bauhaus/artworks/postcard-7-weimar-state-bauhaus-exhibition-1923-karte-7-staatliches-bauhaus-weimar-ausstellung-1923)
- **Herbert Bayer, prueba del alfabeto Universal, h. 1926.** Pocas piezas generan todas las letras. [V&A](https://collections.vam.ac.uk/item/O1348589/)

## 8. Prueba de 30 segundos
1. ¿Puedo decir qué función cumple cada figura geométrica?
2. ¿Hay un eje dominante y un color dominante?
3. ¿Se lee el mensaje antes que el estilo?
4. ¿El material o la técnica se ven como son?
5. ¿Quité el amarillo-rojo-azul y la pieza sigue funcionando?
