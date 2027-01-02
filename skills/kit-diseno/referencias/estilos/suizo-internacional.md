# Estilo Internacional / Suizo (1945-1975)
> Citas consultadas el 2027-01-01. **[T]** lo dice el autor · **[M]** medido por mí en una reproducción digital de la obra · **[P]** propuesta mía para hoy, no regla histórica. Los hex salen de fotos de museo: la tinta real cambia con papel, luz y cámara.

## 1. En una frase
Persigue que la información se entienda sola mediante un orden que otro diseñador pueda repetir; rechaza la expresión personal y el adorno puestos por delante del contenido.

## 2. La teoría, con sus palabras
- **Müller-Brockmann (la retícula es una postura):** usarla implica "the will to cultivate objectivity instead of subjectivity" y "the will to penetrate to the essentials". [*Grid Systems*, 1981, extracto](https://www.neugraphic.com/muller-brockmann/muller-brockmann-text2.html)
- **Müller-Brockmann (menos tamaños, más calma):** "The fewer the differences in the size of the illustrations, the quieter the impression created by the design." [mismo texto](https://www.neugraphic.com/muller-brockmann/muller-brockmann-text2.html)
- **Ruder (leer es el deber):** "Typography has one plain duty before it and that is to convey information in writing. […] A printed work which cannot be read becomes a product without purpose." [citado por iA](https://ia.net/topics/the-web-is-all-about-typography-period)
- **Ruder (el blanco trabaja):** la buena asimetría exige "the activation also of the unprinted plane"; centrar suele ser "the path of minimal resistance". [ensayo sobre el té](https://zhaojanelle.com/emil-ruder-on-tea-and-typography/)
- **Gerstner (diseña el programa, no la pieza):** "Instead of solutions for problems, programmes for solutions." La retícula busca "the maximum of constants with the greatest possible variability". [*Designing Programmes*, 1964](https://openlab.citytech.cuny.edu/langecomd3504sp2020/files/2018/10/Gerstner_DesigningProgrammes-1.pdf)
- **Hofmann (confrontar opuestos):** la tarea es "to bring together disparate values, to achieve equilibriums of every kind", sobre todo entre letra e imagen. [*Graphic Design Manual*, 1965](https://b.parsons.edu/~dejongo/12-fall/stuff/departmentalReadings/graphic-design-manual-principles-and-practice.pdf)
- **MITO: «suizo = Helvetica sobre blanco».** En *Grid Systems* Müller-Brockmann trata también la Garamond y la Berthold, y tiene carteles negros (*der Film*) y de rojo pleno (*Musica Viva*, 1959). El sistema es la relación entre medidas, no la fuente.
- **Cuidado:** él afirma que la información ordenada se recuerda mejor y que es "a scientifically proved fact", pero en ese texto no cita estudio. Trátalo como criterio de oficio.

## 3. Traducido a decisiones medibles
- **Retícula y proporciones:** campos cuya altura es un número entero de líneas de texto, separados por 1, 2 o más líneas [T]. En A4 él da ejemplos de 8, 20 y 32 campos [T]. Imágenes de 1, 2, 3 o 4 campos, nada intermedio [T]. En pantalla: base 8 px, interlínea 24 px, 12 columnas, medianil 24 px [P].
- **La retícula de Gerstner, lista para usar [T]:** 58 unidades de ancho y 2 de medianil se dividen exacto en 2×28, 3×18, 4×13 y 5×10 columnas.
- **Medido en *der Film* [M]:** el título empieza a 3/5 de la altura y ocupa 1/5; todo el texto arranca en la misma vertical (28 % del ancho), la de la «F». Título : texto chico ≈ 15 : 1.
- **Tipografía:** Inter u Hanken Grotesk (OFL); en impreso, TeX Gyre Heros (GUST Font License, reemplazo de Helvetica). Pesos 400 y 700. Dos tamaños, tres como máximo. Línea de 7 a 10 palabras [T]. Izquierda, sin justificar; interletra 0 en texto y -1 a -2 % en títulos grandes [P].
- **Color:**

| Rol | Hex | OKLCH | Uso | Tomado de |
|---|---|---|---|---|
| papel | `#E8E8DC` | `oklch(0.928 0.016 107)` | 60-75 % | Müller-Brockmann, *musica viva* de rombos, 1959 ([Commons](https://commons.wikimedia.org/wiki/File:Musica_Viva._M%C3%BCller-Brockmann.jpg)) |
| negro | `#150E16` | `oklch(0.177 0.020 322)` | 10-25 % (70 % si se invierte) | Müller-Brockmann, *der Film*, 1960 |
| gris claro | `#B8B9BD` | `oklch(0.786 0.006 275)` | 10-15 % | *musica viva*, 1959 |
| gris oliva | `#AAAC94` | `oklch(0.736 0.034 111)` | 5 % | «der» en *der Film* |
| rojo | `#C72C16` | `oklch(0.542 0.194 31)` | 2-5 % (30 % en cartel) | Hofmann, *Deutsche Gebrauchsgraphik*, h. 1955 |
| azul acento | `#1F9ED4` | `oklch(0.659 0.129 233)` | menos de 1 % | *musica viva*, 1959 |

- **Contraste WCAG 2.2 calculado (:1).** Texto normal (≥4.5): negro sobre papel 15.37; gris oliva sobre negro 8.16. Solo texto grande o iconos (3 a 4.49): rojo sobre papel 4.47; papel sobre rojo 4.47. Nunca texto (<3): azul acento sobre papel 2.46; gris claro sobre papel 1.58.
- **Forma y línea:** figuras que salen del tema (arco = ritmo, rombo = nota), repetidas con una regla numérica. Filete solo si separa datos.
- **Imagen:** fotografía objetiva, alto contraste, recortada al campo exacto; nada flota entre campos.
- **Espacio:** asimétrico y activo; deja campos completos vacíos en vez de márgenes parejos.
- **Textura y material:** tinta plana y papel mate. Ni sombras ni degradados.
- **Movimiento:** los bloques se mueven por campos completos de la retícula, 150-250 ms, sin rebote [P].

## 4. En cada medio
- **Interfaz:** jerarquía por posición y peso antes que por color; números tabulares; la misma vertical de arranque en todas las pantallas. Muy apto para tableros.
- **Lámina o documento:** una retícula de 8 campos por lámina, título siempre en el mismo campo, una afirmación y su prueba.
- **Cartel:** una confrontación (enorme/mínimo, negro/blanco) y todo el texto en una vertical.
- **Logotipo:** palabra compuesta con una sola alteración significativa (lo que Gerstner llama elegir un parámetro).
- **Escena 3D:** cámara ortogonal o de frente, objetos alineados a un módulo, fondo liso y un solo acento de color.

## 5. Cuándo sí y cuándo no
- **Sí:** informes a dirección, datos, documentación, señalización, banca, telecom, ciencia. Comunica control y franqueza.
- **No:** fiesta popular, niños, marca que vive de su calidez artesanal. Sin contenido fuerte se ve vacío.
- **Accesibilidad:** es de los más seguros, salvo por el vicio del gris claro y el texto diminuto. El azul y el gris de la tabla no sirven para texto.

## 6. Lo que lo vuelve disfraz
- Número gigante «01» que no numera nada → agranda el dato que decide.
- Cruces, coordenadas y líneas de retícula dibujadas → que se note en las alineaciones, no en rayas.
- Texto de 10 px en gris → 16 px y negro; el contraste va entre título y texto.
- Círculo rojo suelto → color solo donde señala.
- Tarjetas iguales en tres columnas → campos de distinto tamaño según importancia.
- Todo centrado con mucho aire → una vertical de arranque y vacío de un solo lado.

## 7. Tres obras para mirar
- **Josef Müller-Brockmann, *der Film*, 1960.** Quintos, traslape como fundido de cine y una sola vertical. [MoMA](https://www.moma.org/collection/works/4882)
- **Josef Müller-Brockmann, *Musica Viva*, 1959.** La geometría traduce música (teclas) sin ilustrarla. [V&A](https://collections.vam.ac.uk/item/O110243/)
- **Armin Hofmann, *Ausstellung deutsche Gebrauchsgraphik*, h. 1955.** Pluma, tinta y lápiz reducidos a fondo y figura de igual fuerza. [V&A](https://collections.vam.ac.uk/item/O120920/)

## 8. Prueba de 30 segundos
1. ¿Otra persona podría hacer la siguiente pieza con mis reglas escritas?
2. ¿Todo arranca en una o dos verticales?
3. ¿Uso tres tamaños de letra o menos?
4. ¿El espacio vacío está de un lado y hace algo?
5. ¿Cada color señala algo que puedo nombrar?
