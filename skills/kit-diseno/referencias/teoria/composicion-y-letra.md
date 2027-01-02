# Composición y letra

Fuentes consultadas el 2027-01-01. «Solo resumen» = leí el resumen, no el artículo completo. «Medición propia» = la corrí en esta máquina; detalle en `evidencia.md`.
Firmeza: **norma**, **estudio**, **texto del autor**, **costumbre**, **opinión**.

## 1. Tamaño de lectura: 18 px o más en texto largo
- **Dice:** en lectura de Wikipedia la legibilidad mejoró con el tamaño; las preguntas se contestaron mejor con 18 y 26 puntos que con tamaños menores. Los autores recomiendan 18 puntos o más en sitios de mucho texto.
- **Fuente y firmeza:** estudio con seguimiento ocular, n = 104, Arial, monitor de 17″ a 1024×768 a 60–70 cm ([Rello 2016](https://pielot.org/pubs/Rello2016-Fontsize.pdf)). Ojo: son **puntos** en un monitor viejo; no se traducen exacto a px de hoy. Bajarlo a «18 px como piso razonable» es criterio mío.
- **No aplica:** tableros, tablas, etiquetas y herramientas densas: 13–15 px es costumbre ahí. En láminas proyectadas manda la distancia, no los px.
- **Comprobar:** corre el fragmento 1 (al final). ¿El párrafo principal está en 16 px o menos y es lectura larga? Súbelo.

## 2. Interlineado: 1.35 a 1.6 en párrafo
- **Dice:** solo los extremos dañan: apretado a 0.96 veces el tamaño y abierto a 2.16. Entre 1.2 y 1.7 no hubo diferencia clara.
- **Fuente y firmeza:** mismo estudio (sus niveles «0.8 a 1.8» equivalen a 96 %–216 % del tamaño; efecto marginal). El oficio pide 1.20–1.45 ([Butterick](https://practicaltypography.com/line-spacing.html)). En otra prueba el interlineado no cambió el rendimiento pero sí la preferencia ([Chaparro 2004, solo resumen](https://openalex.org/works?search=Reading%20Online%20Text%20Four%20White%20Space%20Layouts)).
- **No aplica:** títulos grandes (1.05–1.2, costumbre) y celdas de una línea.
- **Comprobar:** fragmento 1, columna `inter`. Además, **norma** AA: al forzar interlineado 1.5, letra 0.12 em, palabra 0.16 em y párrafo 2 em, nada se corta ni se encima ([WCAG 1.4.12](https://www.w3.org/TR/WCAG22/)).

## 3. Ancho de renglón: 45 a 90 caracteres, por gusto más que por velocidad
- **Dice:** el rango 45–75 (ideal 66) y el 45–90 son **costumbre**. En pantalla, varios estudios hallaron que el renglón largo se lee igual o más rápido; los datos clásicos en contra (Tinker) tienen un defecto de método. Lo constante es que el largo **gusta menos**.
- **Fuente y firmeza:** revisión de la propia investigadora del tema ([Dyson 2021](https://designregression.com/article/line-length-revisited-following-the-research)); su estudio de 2001 favorecía 55 por comprensión ([solo extracto](https://www.sciencedirect.com/science/article/pii/S1071581901904586)); oficio: [Bringhurst citado](http://webtypography.net/2.1.2), [Butterick](https://practicaltypography.com/line-length.html).
- **No aplica:** código, tablas, registros. Con dislexia conviene más corto: en pantalla chica leyeron 27 % más rápido ([Schneps 2013, solo resumen](https://doi.org/10.1371/journal.pone.0071161)).
- **Comprobar:** fragmento 1, columna `cpl`. Arriba de 90 en lectura corrida, pon `max-width: 65ch` y vuelve a medir: `ch` es el ancho del cero, casi siempre salen más caracteres reales que el número.

## 4. En español, prueba con el texto real
- **Dice:** el español ocupa más. Medición propia con la Declaración Universal de Derechos Humanos: **12 % más caracteres** que en inglés y 13.4 % de palabras de diez letras o más, contra 8.9 %. En etiquetas cortas crece mucho más: hasta 10 caracteres en inglés pueden pedir 200–300 % al traducir.
- **Fuente y firmeza:** medición propia (un solo texto, registro legal); tabla de IBM citada por [W3C](https://www.w3.org/International/articles/article-text-size) (promedio a lenguas europeas, vieja, sin muestra).
- **No aplica:** si diseñas directo en español con el texto final.
- **Comprobar:** mete «Configuración de notificaciones» donde la plantilla decía «Settings». A 320 px de ancho, ¿se corta, se encima o aparece barra horizontal?

## 5. Partir palabras: sin idioma declarado no funciona
- **Dice:** `hyphens: auto` exige `lang` en el HTML **y** que el navegador tenga el diccionario.
- **Fuente y firmeza:** documentación ([MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/hyphens)) y medición propia: Firefox 162 partió bien con `es-MX` y `es`, y nada sin `lang`. **Chromium 159 sin ventana y con perfil recién creado no partió ninguna palabra**; al copiarle la carpeta `hyphen-data` de un perfil usado, sí.
- **No aplica:** títulos, botones, menús, nombres propios y cifras: ahí `hyphens: manual`.
- **Comprobar:** `document.documentElement.lang` debe empezar con `es`. En PDF generado con Chromium sin ventana, **abre el PDF y busca guiones**; si no hay, usa un perfil con `hyphen-data` o mete `&shy;`.

## 6. Reglas del guion que un partidor malo rompe
- **Dice:** no se separan vocales seguidas (cau-sa, nunca ca-usa), no se deja sola la vocal inicial (no a-mistad), y *ch, ll, rr* no se parten, salvo prefijo en -r (hiper-realismo).
- **Fuente y firmeza:** norma del idioma ([RAE, *guion* 2.1–2.7](https://www.rae.es/dpd/guion)).
- **No aplica:** direcciones web y código: usa `overflow-wrap: anywhere`, sin guion.
- **Comprobar:** revisa a ojo cada guion de los PDF y láminas que vayan a dirección o cliente.

## 7. Justificar solo si hay partición de palabras
- **Dice:** sin partición, el justificado abre huecos entre palabras; con palabras largas del español, más. En web y Word, alinea a la izquierda.
- **Fuente y firmeza:** costumbre ([Butterick](https://practicaltypography.com/justified-text.html)). No encontré un estudio en español; uno en chino (2024) casi no halló cambio en el tiempo total ([solo resumen](https://doi.org/10.1186/s41235-024-00559-5)).
- **No aplica:** libro o informe maquetado con motor serio (LaTeX, InDesign) y partición activa.
- **Comprobar:** busca `text-align: justify`. Si no va con `hyphens: auto` funcionando (regla 5), quítalo.

## 8. Mayúsculas con tilde y títulos en minúscula
- **Dice:** las mayúsculas llevan tilde (LEÓN, ANTIGÜEDAD); en títulos, solo la primera palabra y los nombres propios van con mayúscula. «Panel De Ventas Mensuales» es calco del inglés.
- **Fuente y firmeza:** norma del idioma ([RAE, *mayúsculas* 2 y 5.2.25](https://www.rae.es/dpd/may%C3%BAsculas)).
- **No aplica:** siglas escritas enteras en mayúsculas (CIA) no llevan tilde; los títulos de publicaciones periódicas siguen su propia regla.
- **Comprobar:** escribe «ÁÉÍÓÚÑÜ» en cada estilo de título y botón. Con interlineado de 1 y `overflow: hidden`, ¿se corta la tilde? Revisa también `text-transform: capitalize`.

## 9. Con remates o sin remates: da casi igual
- **Dice:** cambiando solo los remates en una misma letra, la velocidad de lectura no cambió. Elige por carácter, no por «legibilidad».
- **Fuente y firmeza:** estudio controlado ([Arditi y Cho 2005](https://pmc.ncbi.nlm.nih.gov/articles/PMC4612630/)); [NN/g](https://www.nngroup.com/articles/serif-vs-sans-serif-fonts-hd-screens/) concluye que no hay regla firme en pantallas densas.
- **No aplica:** tamaños mínimos o pantallas de baja densidad, donde los trazos finos se pierden.
- **Comprobar:** captura al tamaño real más chico. ¿Se distinguen I, l y 1; 0 y O; rn y m?

## 10. No hay «la letra más legible»: deja cambiarla
- **Dice:** entre la letra más rápida y la más lenta **de cada persona** hubo 35 % de diferencia en palabras por minuto, sin perder comprensión; y la mejor no es la misma para todos.
- **Fuente y firmeza:** estudio en línea con cientos de personas ([Wallace 2022, solo resumen](https://doi.org/10.1145/3502222)).
- **No aplica:** piezas cerradas: cartel, lámina, PDF.
- **Comprobar:** en producto de lectura, ¿respeta el zoom a 200 % y la letra del sistema, o hay ajuste de tamaño?

## 11. Lectura de un vistazo: letra abierta, no cuadrada
- **Dice:** la letra humanista (formas abiertas) necesitó menos tiempo que una cuadrada tipo grotesca; el tamaño y el fondo claro también ayudan, y la edad agranda la diferencia.
- **Fuente y firmeza:** estudio con dos letras en tarea de vistazo ([Dobres 2016, solo resumen](https://doi.org/10.1080/00140139.2015.1137637)). El resumen dice que hay diferencia; la dirección a favor de la humanista viene de sus estudios previos en auto, que no abrí: **trátalo como probable**.
- **No aplica:** títulos de marca vistos sin prisa.
- **Comprobar:** para tablero en pared o textos dentro de un juego: muestra la cifra 250 ms y pide repetirla.

## 12. Una familia basta; dos, con papel fijo
- **Dice:** una segunda letra es opcional, la tercera casi nunca cabe. Si combinas, que se noten distintas y cada una tenga siempre el mismo papel. Atajo: dos letras del mismo diseñador.
- **Fuente y firmeza:** opinión experta ([Butterick](https://practicaltypography.com/mixing-fonts.html)); él mismo desmiente que deba ser una con remates y otra sin.
- **No aplica:** la letra de ancho fijo para código y cifras no cuenta como tercera si solo hace eso.
- **Comprobar:** lista las `font-family` calculadas. Por cada una, ¿puedes decir su papel en cinco palabras?

## 13. Escala de tamaños: pocos escalones y bien separados
- **Dice:** la razón (1.2, 1.25, 1.333) es gusto; lo que importa es que dos niveles vecinos no se confundan. Con 15, 16 y 17 px en la misma pantalla no hay jerarquía.
- **Fuente y firmeza:** costumbre ([Mortensen](https://spencermortensen.com/articles/typographic-scale/) describe la escala clásica). **No encontré estudio que compare razones.** Mínimo de 1.2 entre niveles: criterio mío.
- **No aplica:** si el nivel se marca con peso o color, el tamaño puede repetirse.
- **Comprobar:** fragmento 1, `tamaños`. Más de seis distintos, o dos a menos de 15 %, pide limpieza.

## 14. Retícula: sirve para decidir una vez
- **Dice:** columnas y márgenes fijos evitan decidir cada caja. El beneficio medido es el de alinear, no el de tener 12 columnas.
- **Fuente y firmeza:** alineación, estudio ([Parush 1998, solo resumen](https://doi.org/10.1207/s15327590ijhc1004_3)). Müller-Brockmann (*Grid Systems*, 1981) es el texto de origen; solo leí extractos (`../estilos/suizo-internacional.md`), así que no le atribuyo cifras.
- **No aplica / cuándo romperla:** un solo elemento por pantalla, el que más importa, y rompiendo mucho (sangrado completo), no 8 px. Si se rompe en todos lados ya no hay regla que romper. (Costumbre.)
- **Comprobar:** superpón las columnas. Cada elemento fuera de ellas, ¿es el mensaje principal o un descuido?

## 15. Proporción áurea: no la uses como argumento
- **Dice:** no hay preferencia automática por 1.618. Da una proporción aceptable, como 3:2 o 16:9.
- **Fuente y firmeza:** estudios en contra: tres pruebas con arte real ([2015, solo resumen](https://doi.org/10.1037/a0038506)) y otra con patrones tipo Mondrian sin preferencia ([PLOS ONE 2015, solo resumen](https://doi.org/10.1371/journal.pone.0131045)). El primero deja abierta una posible preferencia en gente formada en arte.
- **No aplica:** como punto de partida rápido está bien; el error es justificar con ella.
- **Comprobar:** cambia 62/38 por 60/40 o 2/3. ¿Alguien nota la diferencia? Elige lo que case con el contenido.

## 16. Regla de tercios: punto de partida, no garantía
- **Dice:** qué tanto cumple una foto con los tercios casi no predice cuánto gusta.
- **Fuente y firmeza:** estudio, n = 30 ([Amirshahi 2014, solo resumen](https://doi.org/10.1163/22134913-00002024)): correlación débil con la nota estética.
- **No aplica:** en portadas con texto, descentrar al sujeto sí ayuda por otra razón: deja lugar a la letra.
- **Comprobar:** ¿el sujeto queda tapado por el título al recortar a 16:9, 1:1 y 9:16?

## 17. Espacio en blanco: margen sí, vacío no
- **Dice:** tener márgenes alrededor del texto cambió velocidad y comprensión frente a no tenerlos, y gustó más. De ahí no se sigue que más vacío sea siempre mejor.
- **Fuente y firmeza:** estudio pequeño, sin arbitraje formal ([Chaparro 2004](https://openalex.org/works?search=Reading%20Online%20Text%20Four%20White%20Space%20Layouts), solo resumen; no dice ahí la muestra ni aclara la dirección de la velocidad).
- **No aplica:** tableros y tablas que se comparan: alejar lo comparable estorba.
- **Comprobar:** ¿el espacio separa grupos (`percepcion.md`, regla 3) o solo obliga a bajar? Cuenta cuántas filas útiles caben en 1080 px.

## Fragmento 1: letra en la página (probado en Chromium 159)
```js
(()=>{const r=[],t={};document.querySelectorAll('p,li,h1,h2,h3,h4,td,th,label,button,a,span').forEach(e=>{
if(!e.innerText?.trim()||!e.offsetWidth)return;const s=getComputedStyle(e);t[s.fontSize]=(t[s.fontSize]||0)+1;
if(e.matches('p,li')){const g=document.createRange();g.selectNodeContents(e);
const n=new Set([...g.getClientRects()].map(q=>Math.round(q.top))).size;if(n>1)r.push({cpl:Math.round(e.innerText.length/n),
px:s.fontSize,inter:+(parseFloat(s.lineHeight)/parseFloat(s.fontSize)).toFixed(2),txt:e.innerText.slice(0,30)})}});
return JSON.stringify({tamaños:t,parrafos:r.sort((a,b)=>b.cpl-a.cpl).slice(0,8)},null,1)})()
```
`cpl` es promedio e incluye el último renglón corto: el ancho real es algo mayor. `inter` sale vacío si el interlineado es `normal`.
