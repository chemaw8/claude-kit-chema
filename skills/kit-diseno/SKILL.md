---
name: kit-diseno
license: MIT
description: 'Estándar Kit Chema para dirección visual: páginas, pantallas de trabajo, tableros, tiendas, reportes en HTML, carteles, logotipos, láminas que deban verse distintas y piezas o escenas 3D en Blender. Propone tres ideas en imagen, la persona escoge mirando y se termina esa; recuerda su gusto para la siguiente. Úsala al pedir "haz una página", "un dashboard que se vea bien", "mejora la UI/UX", "que se vea premium", "minimalista", "que no se vea como IA", "un cartel", "estilo Bauhaus", "suizo", "mexicano", "algo en 3D", "una escena en Blender", y antes de diseñar cualquier página o pieza que alguien va a ver (no para un arreglo técnico de CSS). Baja logotipos reales, consigue fotos, prueba letras y mide la página; trae 35 fichas de estilo y recetas 3D. Cuándo no: qué dice cada lámina y su narrativa → kit-presentaciones; qué dice el dato o qué gráfica lo prueba → kit-analisis-datos. Si también está frontend-design, no cargues las dos: esta parte de lo mismo.'
---

# Diseño: estándar Kit Chema

**La idea sale del tema y la escoge la persona.** Esta skill quiso primero acertar sola y luego repartir estilos de catálogo (minimalista,
editorial, suizo…). A ciegas, quien la pidió prefirió las piezas cuya idea venía del asunto: un anaquel con lo que falta, la cortina de un
local cerrado. Así que: su gusto a la vista, una idea del tema, material de verdad, tres propuestas, y se termina la que escogió.

Los programas se corren con la ruta completa de esta skill (abajo, `$K`) y dejan sus archivos en tu carpeta de trabajo.

## 0. ¿Qué te pidieron?

| Encargo | Camino |
|---|---|
| **Un arreglo puntual** («cámbiale el color», «se encima») | Conserva identidad y composición, cambia eso, pasa por la sección 6 y enseña el antes y el después. Sin propuestas. |
| **Rediseñar algo que ya existe** | Todo lo de abajo, con su misma marca, letra y componentes en las tres. Un sistema visual nuevo, solo si lo piden. |
| **Algo nuevo** | Todo lo de abajo. |
| **Nadie puede contestar** (de noche, un subagente) | Igual, pero en el paso 4 escoges como ahí dice. Si no sabes el giro, el nombre o para qué es, ni está en sus archivos, deja la pregunta y un borrador marcado: no una página final inventada. |

## 1. Entiende (unos renglones, a la vista)

- **Quién y cuándo:** la persona, el momento, la prisa, y lo primero que viene a saber o a hacer.
- **Qué es y a qué medida:** pantalla, tablero, lámina, página, tienda, cartel. Si va en celular, dilo desde aquí.
- **Qué ya existe:** logotipo, colores, letra, otras pantallas. Si hay identidad, esa manda y las propuestas varían dentro de ella.
- **Qué le gusta a quien te lo pide:** `python3 $K/scripts/propuestas.py gusto <pieza>` arma hojas con lo que ha escogido y lo que ha
  dejado, en imagen. Ábrelas todas antes de pensar en nada y di en dos renglones qué tienen en común. Sirven para empezar
  cerca, no para decidir por ella (`referencias/teoria/evidencia.md`). Si dice que todavía no hay, sigue. Si existe
  `~/.claude/contexto/GUSTO-VISUAL.md`, léelo.

## 2. Junta material de verdad, antes de dibujar

- **Logotipos reales.** Donde ayude a reconocer una marca va su logotipo, no un dibujo parecido ni su inicial en un círculo:
  `python3 $K/scripts/logo.py WhatsApp OXXO "BBVA México" --en logos`. Abre `logos/hoja.png`: ahí se ve si es la empresa correcta y si se
  pierde en fondo oscuro. Poder bajarlo no es permiso: no lo uses para insinuar una alianza o un cliente que no consta. El logotipo de la
  persona está en sus archivos o se le pide; si no hay, va su nombre en letra y lo dices.
- **Fotos.** Si hay producto, gente o lugar, una foto real dice más que un dibujo: `referencias/fotos.md`. Una generada es ambiente o muestra;
  nunca el producto que se vende, el local, un cliente o un testimonio de verdad.
- **Textos y datos** tal como son. Lo inventado se marca como ejemplo.

## 3. Encuentra la idea en el tema

Escribe tres, de una frase, que se distingan en **qué manda, cómo se acomoda y de qué está hecha**. Algunas puertas, no una lista para llenar:

- la foto o el objeto, y la información acomodada en él · la frase o la cifra que vino a buscar, enorme
- un objeto del tema que hace el trabajo: el anaquel que se vacía, los globos de chat que se llenan
- el recorrido, si hay un proceso: por dónde pasa, en qué va y dónde se atora · una comparación, un mapa, un plano, una línea de tiempo
- un documento de ese oficio: la comanda, el ticket, la bitácora · la pura letra · la herramienta misma, abierta en lo que toca hacer

Cada una pasa estas pruebas, o se cambia:

- **Habla de lo que se dice, no del giro.** Una lámina sobre cuánto cuesta transcribir llamadas no pide una carretera porque el cliente
  auxilia en carretera: pide que se vea el costo contra el tope.
- **La reconoce cualquiera, no solo quien es del oficio.** Una pieza técnica suelta le parece cualquier cosa a los demás,
  también a quien te hizo el encargo. Enséñale el puro objeto, recortado, a alguien sin contexto (un subagente): «¿qué es?». Si duda, o si es
  una pieza técnica y no tienes a quién preguntarle, usa otro o ninguno: para un cambio entre dos fechas basta una línea con sus puntos.
- **Lo más grande es lo que más importa.** Si el objeto hace ver más lo secundario que lo urgente, cambia el acomodo.
- Si le cambias el nombre al negocio y sirve igual, no es de este tema. Si la quitas y no se pierde información, es adorno.
- Con datos, respeta la escala y escribe la cifra. Cuando hay que comparar con precisión, gráfica o tabla.

No repitas el acomodo de la última pieza que hiciste. Si te nombran un estilo (Bauhaus, suizo, mexicano…), las tres son lecturas de ése; sus
señas, en `referencias/estilos/INDICE.md`.

## 4. Propón tres, en imagen

1. **Solo la primera vista,** a su medida, con los mismos textos en las tres. Si puedes lanzar subagentes, una cada quien y a la vez, con
   su idea, las hojas de gusto y las secciones 2, 5 y 6.
2. **Míralas tú primero,** grandes y a una cuarta parte. La que no firmarías se rehace; no rellenes con una mala para que gane otra.
3. **Júntalas:** `python3 $K/scripts/propuestas.py hacer escoge.html "Qué es" anaquel=a.html cifra=b.html comanda=c.html` (en celular,
   `--ancho 390 --alto 844`).
4. **¿Hay quién escoja?**
   - **Sí:** enséñale `escoge.html` (en pi, con `mostrar`; en otro lado, di la ruta). Ahí te detienes y esperas. Cuando conteste:
     `python3 $K/scripts/propuestas.py anotar <pieza> escoge.html --escogio 2 --nota "sus palabras"`. Si ninguna, `--escogio ninguna`: también
     enseña; pregunta qué faltó y propón otras. Una pieza confidencial no se anota.
   - **No:** abre `escoge.png`, que las trae juntas, al lado de las hojas de gusto. ¿Cuál escogería **esa persona**, no tú? Si dos
     le quedarían bien, la que se entiende antes. Termina esa, deja las otras a la mano, di que la escogiste tú y no anotes nada.

Si pide «hazlo directo», haz una sola: la que escogerías así.

## 5. Que se entienda y que tenga carácter

Primero, para qué es:

- **Operar** (pantalla, herramienta): manda la tarea. La densidad es válida: 13 a 15 px, renglones de 32 a 40 px con ratón. No quites una
  columna que se usa ni le pongas título de portada. Un tablero va con `referencias/patrones.md`, y ahí sus reglas de color mandan.
- **Leer** (informe, guía, contrato): manda el texto. Columna de 60 a 75 letras, índice si es largo, y nada que interrumpa.
- **Persuadir** (página, tienda, lámina, cartel): manda una idea, tres veces más grande que lo demás. Luego dos a cuatro cosas.

Y en las tres:

- **Lo primero que se lee es lo que vino a saber o a hacer.** Si hay que explicarlo, está mal compuesto.
- **Junto lo que va junto.** Cada afirmación al lado de su gráfica y de lo que hay que decidir, no el texto en una esquina y la prueba
  en otra.
- **Color con motivo.** Uno fuerte que salga del tema o de la marca y uno para lo que se aprieta; lo demás, neutro con temperatura. El
  color dice qué es cada cosa.
- **Que no sea plano.** Luz, sombra suave, textura o foto con una razón: el producto apoyado en su superficie, la cortina con su relieve.
- **Letra con voz.** Una con carácter para lo grande y una tranquila para leer, escogidas mirando: `python3 $K/scripts/letra.py prueba "tu
  título"`; `python3 $K/scripts/letra.py pon pagina.html "Hanken Grotesk:300,500"` la deja adentro.
- **Que no se vea hecho por IA.** Sin un estilo pedido, fuera: tarjetas iguales en fila, íconos genéricos en círculos, degradado morado,
  píldoras y puntitos sin función, rótulos en mayúsculas espaciadas, crema con serifa y terracota porque sí, tres o cuatro colores vivos en
  bloques, caricaturas de relleno, letra de sistema. Si pidieron un estilo o ya hay identidad, mandan sus señas.
- **Oficio.** Dos o tres ejes que se notan; un juego de radios, grosores y separaciones; cifras alineadas; ninguna palabra sola en el
  último renglón; nada encimado, cortado ni aplastado. Los remates se ven terminados: una línea, una flecha o un cable llega a algo y
  acaba limpio. Contraste de 4.5 a 1, siempre.

## 6. Mira y corrige, dos vueltas completas

1. **Captura y ábrela,** a su medida y a una cuarta parte: ¿qué queda? Haz con ella lo que esa persona vino a hacer.
2. **Señala qué la delata:** lo más genérico que tenga. Quítalo o cámbialo por algo del tema.
3. **Mide:** `python3 $K/scripts/ojo.py pagina.html --modo operar` (o `leer`, o `persuadir`). **FALLA** se corrige; **aviso**, corrige o di
   por qué no; **mirar** es tuyo. Que salga en verde no quiere decir que guste.
4. **Otra vez desde el 1.** ¿Un arreglo apagó la idea? Regrésalo.

## 7. Termina la que escogió

- **Respétala.** Misma letra, mismo color, misma composición. Lo que pidió cambiar se cambia; lo demás no se «mejora».
- **Complétala:** las demás secciones y los estados (vacío, cargando, error con salida, éxito), con datos feos: nombres de 60 letras,
  cero, negativos, uno solo, trescientos.
- **El celular se piensa aparte:** a 390 px se redibuja, no se encoge. Blancos de 44 px. Teclado completo y foco visible.
- **Un poco de vida:** lo que se puede tocar responde, y una transición explica un cambio. Se apaga con `prefers-reduced-motion`.

`scripts/paleta.py` arma un juego claro y oscuro con el contraste ya comprobado. Si dudas de una regla, `referencias/teoria/`:
`percepcion.md`, `composicion-y-letra.md`, `color.md`, `interaccion.md`, `datos.md` y `mitos.md`. Lee lo que te toque, no todo.

## 8. Cuando no es una página

- **Cartel, lámina o logotipo:** también se proponen tres. Un cartel o una lámina tiene una idea y se entiende en cinco segundos
  desde la última silla. Un logotipo se prueba a 16 px y en negro.
- **3D en Blender:** escoge con la persona en `referencias/3d/muestras.jpg` (trece estilos ya renderizados), lee
  `referencias/3d/metodo.md` completo y la receta en `referencias/3d/estilos/`. Se trabaja por código y mirando: render chico, abrirlo,
  corregir, otra vez. Parte del guion de `scripts/blender/` y de sus números. Luz, materiales y cámara: `fundamentos.md`.
- **Mezclar estilos:** uno manda (estructura y letra) y del otro se toma una sola cosa. Di cuál es cuál.

## 9. Entrega

Di qué idea se escogió y quién la escogió, la medición (fallas antes y después), de dónde salieron fotos y logotipos, y lo que no probaste.
De un autor vivo o de una marca se toma el principio, no rasgos que se confundan con los suyos. Los motivos de una comunidad se usan con su
consentimiento; avisar no lo sustituye.
