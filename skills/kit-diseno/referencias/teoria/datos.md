# Datos: gráficas, tablas y tableros

Fuentes consultadas el 2027-01-01. «Solo resumen» = leí el resumen, no el artículo. Color en datos: `color.md`, reglas 13 a 15.
Firmeza: **norma**, **estudio**, **texto del autor**, **costumbre**, **opinión**.

## 1. El título dice la conclusión
- **Dice:** el título y el texto de apoyo son lo que la gente mira y recuerda; deben llevar el mensaje. Repetir la idea en título, marca y nota ayuda.
- **Fuente y firmeza:** estudio, 393 gráficas, 33 personas con seguimiento ocular y miles de descripciones ([Borkin 2015, solo resumen](https://doi.org/10.1109/tvcg.2015.2467732)).
- **No aplica:** tablero que cambia solo: un título fijo con conclusión miente mañana. Ahí, título descriptivo y la conclusión calculada.
- **Comprobar:** tapa la gráfica y lee el título. ¿Sabes qué pasó, cuánto y cuándo? «Ventas por mes» no pasa.

## 2. Primero la pregunta, luego la gráfica
| Pregunta | Usa | Evita |
|---|---|---|
| ¿Cuánto vale exactamente X? | tabla o barra con número | línea |
| ¿Quién es mayor, en qué orden? | barras horizontales ordenadas | pastel, burbujas |
| ¿Cómo cambió en el tiempo? | línea | barras si son muchas fechas |
| ¿Van juntas dos variables? | dispersión o línea | tabla, pastel |
| ¿Hay algo raro? | dispersión | tabla |
| ¿Qué parte del total? | una barra apilada; pastel con pocas partes | varios pasteles |
- **Fuente y firmeza:** estudio en línea, 10 tareas, 5 tipos de gráfica, 5 a 34 puntos ([Saket 2018](https://arxiv.org/pdf/1709.08546)); ninguna ganó en todo. Las filas de orden, tiempo y parte del total mezclan esto con costumbre.
- **No aplica:** cientos de puntos; los autores avisan que puede cambiar.
- **Comprobar:** escribe la pregunta en una línea y cronometra a alguien contestándola. Más de 10 s: otra gráfica (umbral mío).

## 3. Posición gana a largo y ángulo; área, al final
- **Dice:** la gente lee con más exactitud posiciones sobre una misma escala; peor, ángulos; peor aún, áreas de círculo. Si un dato importa, ponlo sobre un eje común.
- **Fuente y firmeza:** estudio replicado ([Cleveland y McGill 1984, solo resumen](https://doi.org/10.1080/01621459.1984.10478080); [Heer y Bostock 2010](https://vis.stanford.edu/files/2010-MTurk-CHI.pdf)). Detalle que se omite: el ángulo **no** salió peor que el largo.
- **No aplica:** si el fin es impresión general (mapa de calor, mapa de áreas), no lectura exacta.
- **Comprobar:** ¿los dos valores que hay que comparar comparten línea base? Si no, reordena o separa en gráficas repetidas.

## 4. Barras desde cero; en líneas, decide y avisa
- **Dice:** cortar el eje exagera la diferencia **en barras y también en líneas**, aun con la marca de «eje cortado» y aunque la gente lea bien los números. El área pintada debe ser proporcional al dato.
- **Fuente y firmeza:** estudio, tres experimentos de 40, 32 y 25 personas ([Correll 2020](https://arxiv.org/pdf/1907.02035)); principio de tinta proporcional ([Wilke](https://clauswilke.com/dataviz/proportional-ink.html)).
- **No aplica:** temperatura, índices, tipo de cambio: el cero no significa nada; usa línea y el rango que importa. Los autores rechazan el «siempre desde cero».
- **Comprobar:** mide en px la razón entre dos barras y compárala con la de los datos. En líneas: ¿el cambio que se ve enorme es enorme para el negocio? Escribe el % al lado.

## 5. Tabla que se compara
- **Dice:** cifras a la derecha, mismos decimales, dígitos de ancho fijo, unidad en el encabezado; lo comparable, en la misma columna y cerca.
- **Fuente y firmeza:** guía pública ([GOV.UK: alinear cifras a la derecha](https://design-system.service.gov.uk/components/table/)); `tabular-nums` ([MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/font-variant-numeric)); lo demás, costumbre.
- **No aplica:** códigos, teléfonos y años son etiquetas: a la izquierda. Con decimales distintos, alinea por punto.
- **Comprobar:** `font-variant-numeric: tabular-nums` en celdas. Pon 1,111.00 sobre 8,888.00: ¿las comas caen juntas? Formato de México: coma de miles, punto decimal, moneda explícita (MXN/USD).

## 6. Filas con fondo alterno: ayudan poco, gustan más
- **Dice:** en el primer estudio no mejoraron de forma constante exactitud ni velocidad. En el segundo, con presión de tiempo, fueron mejores en 3 de 8 preguntas. Un solo color y fila por medio fue lo preferido (31 %); líneas finas quedaron en 20 %.
- **Fuente y firmeza:** estudios de una misma autora ([2007, solo resumen](https://doi.org/10.1145/1324892.1324958); [2008](https://alistapart.com/article/zebrastripingmoredataforthecase/)).
- **No aplica:** si el fondo ya significa algo (selección, alerta): el alterno se confunde con eso.
- **Comprobar:** en tablas anchas sigue una fila con el dedo de lado a lado. ¿Te pierdes? Prueba antes línea tenue y resaltado al pasar el puntero.

## 7. Tabla o gráfica según la tarea
- **Dice:** la gráfica sirve para relaciones y forma; la tabla, para valores. Rinde más la que coincide con la tarea.
- **Fuente y firmeza:** teoría con revisión de estudios ([Vessey 1991, solo resumen](https://doi.org/10.1111/j.1540-5915.1991.tb00344.x)); la apoya Saket 2018.
- **No aplica:** para dirección, a menudo van ambas: gráfica con la idea y tabla chica con las cifras que van a citar.
- **Comprobar:** ¿en la junta van a preguntar «¿cuánto exactamente?»? Entonces el número tiene que estar escrito.

## 8. Cada número del tablero, con su comparación
- **Dice:** una cifra sola no informa. Contra qué: meta, periodo anterior, rango normal. Muestra la variación directa, no dos montos para restar; y redondea: 3.8 M, no 3,848,305.93.
- **Fuente y firmeza:** texto del autor, sin experimento ([Few 2005, errores 2, 3 y 4](https://www.perceptualedge.com/articles/Whitepapers/Common_Pitfalls.pdf); papel patrocinado por un proveedor).
- **No aplica:** contabilidad, conciliación o auditoría: ahí van los centavos.
- **Comprobar:** por cada tarjeta: ¿es bueno o malo?, ¿respecto a qué?, ¿de qué fecha es? Tres respuestas a la vista o la tarjeta está incompleta.

## 9. Un tablero, una pantalla… si es de vigilar
- **Dice:** lo que se vigila junto debe verse junto; al bajar o cambiar de pestaña se pierde la comparación.
- **Fuente y firmeza:** texto del autor ([Few 2005, error 1](https://www.perceptualedge.com/articles/Whitepapers/Common_Pitfalls.pdf)). Pero «tablero» nombra cosas distintas: revisiones de uso real hallan varios tipos y géneros, como narrativo y analítico ([Sarikaya 2018](https://doi.org/10.1109/tvcg.2018.2864903) y [Bach 2022, 144 tableros](https://doi.org/10.1109/TVCG.2022.3209448), solo resumen).
- **No aplica:** tablero narrativo o de análisis: se puede bajar.
- **Comprobar:** pregunta qué decisión se toma y cada cuándo. Abre a 1366×768 (laptop común): ¿lo decisivo cabe sin bajar? Por cada gráfica sin decisión asociada: fuera.

## 10. Medidor de aguja: cámbialo por barra con meta
- **Dice:** una barra con marca de meta y de 2 a 5 franjas de estado dice más en menos espacio que un medidor redondo.
- **Fuente y firmeza:** texto del autor de la propia alternativa ([Few, *bullet graph*](https://www.perceptualedge.com/articles/misc/Bullet_Graph_Design_Spec.pdf)); **no encontré la prueba medida**.
- **No aplica:** juegos, simuladores o equipos donde la aguja es convención y hay espacio.
- **Comprobar:** en el espacio de un medidor, ¿cabrían cinco indicadores en barra? Franjas en tonos de un mismo color, no semáforo.

## 11. Doble eje: casi siempre no
- **Dice:** dos escalas en una gráfica invitan a comparar alturas y cruces que no significan nada. Mejor dos gráficas apiladas con el mismo eje de tiempo, o índice 100 en la fecha inicial.
- **Fuente y firmeza:** texto del autor ([Few](https://www.perceptualedge.com/articles/visual_business_intelligence/dual-scaled_axes.pdf)), que admite no poder descartar todo caso. El estudio de Isenberg (2011) que suele citarse trata de **otra cosa**: dos resoluciones en un eje.
- **No aplica:** la misma medida en dos unidades (°C y °F).
- **Comprobar:** cambia el rango del eje derecho. Si el «mensaje» cambia, no era de los datos.

## 12. Pastel: permitido con pocas partes
- **Dice:** el ángulo fue la pista **menos** importante al leerlo, y la dona salió igual de exacta. Pierde al comparar rebanadas parecidas.
- **Fuente y firmeza:** estudio ([Skau y Kosara 2016, solo resumen](https://doi.org/10.1111/cgf.12888)); en Saket 2018 quedó bien en algunas tareas y mal en correlación.
- **No aplica:** partes que no suman 100 %, varias fechas, más de unas 5 rebanadas (costumbre).
- **Comprobar:** quita los números. Si ya no sabes cuál es mayor, usa barras.

## 13. Adorno: que signifique algo o que no estorbe
- **Dice:** «máxima tinta de datos» no está respaldada como ley. Quitar tinta no mejoró exactitud ni esfuerzo en un experimento; a 87 estudiantes les **gustó menos** la versión de Tufte; y gráficas ilustradas se recordaron mejor a las 2–3 semanas sin perder exactitud.
- **Fuente y firmeza:** estudios, solo resumen ([tesis RIT 2015](https://repository.rit.edu/cgi/viewcontent.cgi?article=9824&context=theses), [Inbar 2007](https://doi.org/10.1145/1362550.1362587), [Bateman 2010](https://doi.org/10.1145/1753326.1753716)).
- **No aplica:** esas ilustradas tenían pocos datos y dibujo ligado al tema. No defiende sombras ni degradados, y no sirve para tableros de uso diario.
- **Comprobar:** por cada adorno: ¿refuerza el tema o solo llena? Quita bordes, fondo y 3D; conserva lo que ayude a recordar.

## 14. Cuadrícula y tamaño: los números existen
- **Dice:** líneas de cuadrícula a 8 px o más entre sí; pasar de 80 px de alto casi no mejora la lectura en escala 0–100.
- **Fuente y firmeza:** estudio en línea ([Heer y Bostock 2010, exp. 3](https://vis.stanford.edu/files/2010-MTurk-CHI.pdf)).
- **No aplica:** leer cifras proyectadas o con varias series encimadas: pide más alto.
- **Comprobar:** mide el paso de la cuadrícula. Sirve para apretar gráficas repetidas: 80 px de área útil bastan.

## 15. Promedios: no los pintes como barra sin más
- **Dice:** ante una barra que termina en el promedio, la gente cree más probables los valores **dentro** de la barra que los de arriba a igual distancia.
- **Fuente y firmeza:** estudio con varias poblaciones ([Newman y Scholl 2012, solo resumen](https://doi.org/10.3758/s13423-012-0247-5)).
- **No aplica:** totales y conteos: la barra sí «contiene» eso.
- **Comprobar:** si la barra es promedio, cambia a punto con intervalo, o muestra los datos. Pon n.

## 16. Animar para contar, no para analizar
- **Dice:** la tendencia animada fue lo más rápido y divertido al presentar, pero con muchos errores; para analizar fue lo peor. Gráficas repetidas: más exactas. Una transición animada simple entre dos gráficas sí ayuda a seguir el cambio; en demasiados pasos, aumenta el error.
- **Fuente y firmeza:** estudios ([Robertson 2008, solo resumen](https://doi.org/10.1109/tvcg.2008.125); [Heer y Robertson 2007, n = 24](https://vis.stanford.edu/files/2007-AnimatedTransitions-InfoVis.pdf)).
- **No aplica:** datos que son movimiento (rutas, simulación).
- **Comprobar:** detén la animación en el último cuadro. ¿Se entiende el mensaje? Si no, falta la versión fija (y es la que irá al PDF).

## 17. Señala la comparación que importa
- **Dice:** captar el panorama es rápido; comparar subconjuntos es lento. No dejes esa labor al lector: resalta, acerca o anota la diferencia, y nombra la serie junto a su línea.
- **Fuente y firmeza:** revisión ([Franconeri 2021, solo resumen](https://doi.org/10.1177/15291006211051956)); que la etiqueta directa gane a la leyenda es la aplicación usual de «no cargar la memoria».
- **No aplica:** gráfica exploratoria que el analista filtrará.
- **Comprobar:** ¿cuántos viajes de la vista hay entre línea y leyenda? Más de tres series: etiqueta directa.

## 18. Canal según el tipo de dato
- **Dice:** cantidades con posición, largo o claridad; categorías con lugar, tono o forma. Tono para cantidad inventa grupos; largo para categorías inventa orden.
- **Fuente y firmeza:** texto del autor ([Munzner, diapositivas](https://www.cs.ubc.ca/~tmm/talks/minicourse14/vad16bryan.pdf), «expresividad»); viene de Bertin, cuyo libro no abrí.
- **No aplica:** doble refuerzo intencional (tono y forma para daltonismo).
- **Comprobar:** haz la lista variable → canal. ¿Alguna cantidad está en tono? ¿Dos variables van en ancho y alto de la misma marca? Se leerán como área.

## 19. No cambies de tipo de gráfica por variar
- **Dice:** pasar de un tipo a otro cuesta tiempo de lectura; entre barra y línea, menos que entre cualquiera de ellas y pastel.
- **Fuente y firmeza:** estudio, tres experimentos ([Frontiers 2022](https://www.frontiersin.org/articles/10.3389/fpsyg.2022.991420/full)); Few lo llama «variedad sin sentido» (error 6).
- **No aplica:** si cambia la pregunta, cambia la gráfica.
- **Comprobar:** en el tablero, ¿la misma pregunta se contesta con dos tipos distintos? Unifica, con mismos colores y misma escala.

## 20. 3D solo si los datos tienen tres dimensiones en el espacio
- **Dice:** la profundidad está entre los canales que peor se leen, y lo de adelante tapa lo de atrás.
- **Fuente y firmeza:** texto del autor (orden de canales de Munzner, misma liga); un estudio citado en [Saket 2018](https://arxiv.org/pdf/1709.08546) halló barras 3D algo más lentas.
- **No aplica:** terreno, piezas, anatomía, escenas de juego.
- **Comprobar:** pásala a 2D. Si no se pierde información, déjala en 2D.
