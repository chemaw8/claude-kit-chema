# Brutalismo (arquitectura y web)

## 1. En una frase

**Persigue** que la estructura y el material se muestren como son; **rechaza** el acabado que disfraza. En arquitectura el material es concreto, acero, ladrillo; en web es **el contenido y el navegador**. Feo a propósito no es brutalismo.

## 2. La teoría, con sus palabras

- **Tres criterios.** «1, Memorability as an Image; 2, Clear exhibition of Structure; and 3, Valuation of Materials "as found"» ([Banham, 1955](https://artearquiteturadesign2.files.wordpress.com/2014/10/1955-december_-the-new-brutalism-by-reyner-banham-_-archive-_-architectural-review.pdf), versión final corregida por él mismo).
- **La imagen es lo que emociona.** «An Image is what affects the emotions», y estructura es «the relationship of parts» ([Banham, 1955](https://artearquiteturadesign2.files.wordpress.com/2014/10/1955-december_-the-new-brutalism-by-reyner-banham-_-archive-_-architectural-review.pdf)).
- **Reverencia por el material.** Los Smithson ponen en la raíz «this reverence for materials» y citan como vara la arquitectura japonesa; «it has nothing to do with craft» (en la antología de [Radice, 1984, en Jencks y Kropf](https://alice-ch3n81.net/files/data/manifestos/Jencks_Charles_Kropf_Karl_eds_Theories_and_Manifestoes_of_Contemporary_Architecture.pdf)).
- **En web:** «Raw content true to its construction»; los materiales de un sitio no son HTML ni CSS, son «its content and the context in which it's consumed» ([Copeland, 2025](https://brutalist-web.design/)).
- **Reglas de Copeland:** legible en toda pantalla; solo enlaces y botones responden al clic; enlaces subrayados, botones con cara de botón; «atrás» funciona; se lee con desplazamiento.
- **Distinción útil:** NN/g separa el *brutalismo* web (crudo, honesto) del *antidiseño* (feo y confuso a propósito) y desaconseja el segundo para la mayoría de productos ([NN/g, brutalismo](https://www.nngroup.com/articles/brutalism-antidesign/)).
- **Firmeza:** Banham y Smithson son textos originales; Copeland es opinión de un autor, no norma.

## 3. Traducido a decisiones medibles

*Las medidas sin enlace son punto de partida mío, no norma del estilo. Origen del color: **medido** = muestreado de una foto de la obra (la luz y la cámara lo desvían); **guía** = publicado por su autor; **costumbre** = uso extendido; **propuesta** = elegido por mí.*
- **Retícula:** la del contenido, a la vista. Una columna de 60–75 caracteres; tablas con líneas de 1 px reales. Los módulos salen del dato, no de una retícula decorativa.
- **Proporción:** una masa dominante (título, cifra, imagen) de 50 % o más; lo demás pequeño y parejo. Dos tamaños: 1 y 3–5 veces.
- **Tipografía:** la del sistema (`system-ui`, `ui-monospace`) es lo más «tal cual». Si eliges: Archivo 800 o IBM Plex Sans / Mono (OFL).

| Color | Hex | OKLCH | Uso | Origen | Contra #e0e3e7 | Contra #181612 |
|---|---|---|---|---|---|---|
| Cielo nublado | `#e0e3e7` | `oklch(91.5% 0.006 255)` | fondo, 60 % | medido, Barbican | — | 14.03:1 |
| Sombra profunda | `#181612` | `oklch(20.1% 0.008 85)` | texto y masa, 20 % | medido, Barbican | 14.03:1 | — |
| Concreto claro | `#a4a1a2` | `oklch(71.2% 0.004 355)` | planos, 8 % | medido, Barbican | 1.98:1 | 7.05:1 |
| Concreto medio | `#736d69` | `oklch(53.9% 0.010 56)` | planos, 6 % | medido, Barbican | 3.95:1 | 3.54:1 |
| Concreto en sombra | `#514e49` | `oklch(42.5% 0.009 81)` | planos y texto secundario, 4 % | medido, Barbican | 6.43:1 | 2.18:1 |
| Azul de enlace | `#0000ee` | `oklch(42.9% 0.297 264)` | enlaces, 2 % | costumbre de los navegadores | 7.29:1 | 1.92:1 |

- **Forma:** ángulo recto, radio 0. **Línea:** solo si separa algo. **Sombra:** ninguna en web; en 3D, la del sol.
- **Textura:** la del proceso: huella de cimbra en concreto, trama del escáner, código visible. Nunca una foto de concreto de fondo.
- **Imagen:** sin retoque, con pie y fuente. **Espacio:** el necesario para leer. **Movimiento:** ninguno.

## 4. En cada medio

- **Interfaz:** HTML nativo; estados por texto y subrayado; cero contenedores que no agrupen nada.
- **Lámina o documento:** título-conclusión enorme, tabla cruda, fuente al pie. Sirve muy bien en informes técnicos.
- **Cartel:** una palabra o foto a sangre y los datos en un tamaño.
- **Logotipo:** nombre compuesto sin ajustes, o masa simple que se reconozca en silueta.
- **Escena 3D:** volúmenes repetidos, estructura que se entienda, luz dura única; rugosidad 0.85–0.95 con marcas de cimbra por mapa de normales.

## 5. Cuándo sí y cuándo no

- **Sí:** documentación, archivos, medios, herramientas internas, portafolios, instituciones con contenido fuerte.
- **No:** si el contenido es débil: lo exhibe. Tampoco para primer contacto con público desconfiado.
- **Accesibilidad:** el brutalismo bien hecho gana. Texto 14.03:1; secundario 6.43:1; enlace 7.29:1. El concreto claro 1.98:1 no sirve para texto ni bordes de control.

## 6. Lo que lo vuelve disfraz

- «Brutalismo = concreto» → la escuela de Hunstanton, su obra fundadora según Banham, es de acero y vidrio. Muestra **tu** material.
- Bordes negros gruesos, amarillo y sombra dura → eso es neobrutalismo, otro estilo.
- Romper la navegación para verse rebelde → es antidiseño.
- Monoespaciada en todo sin que haya código ni columnas → úsala donde alinee algo.
- Textura de concreto de banco de imágenes → quítala; es lo contrario de «tal cual».

## 7. Tres obras o productos para mirar

- [Escuela de Hunstanton (Smithdon), Smithson, 1954](https://en.wikipedia.org/wiki/Smithdon_High_School): estructura e instalaciones a la vista.
- [Barbican Estate](https://en.wikipedia.org/wiki/Barbican_Estate): masa, repetición y concreto trabajado.
- [brutalist-web.design](https://brutalist-web.design/): la guía que cumple lo que pide.

## 8. Prueba de 30 segundos

1. ¿Recuerdas la imagen tras cerrar los ojos?
2. ¿Se ve cómo está organizado?
3. ¿Cada línea y caja sostiene algo?
4. ¿Funciona sin CSS?
5. ¿El contenido aguanta quedarse desnudo?
