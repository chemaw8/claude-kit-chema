---
name: kit-diseno
license: MIT
description: 'Estándar Kit Chema para dirección visual: páginas, pantallas de trabajo, tableros, tiendas, reportes en HTML, carteles, logotipos, láminas que deban verse distintas y piezas o escenas 3D en Blender. Propone tres ideas en imagen, la persona escoge mirando y se termina esa; recuerda su gusto para la siguiente. Úsala al pedir "haz una página", "un dashboard que se vea bien", "mejora la UI/UX", "que se vea premium", "minimalista", "que no se vea como IA", "un cartel", "estilo Bauhaus", "suizo", "mexicano", "algo en 3D", "una escena en Blender", y antes de diseñar cualquier página o pieza que alguien va a ver (no para un arreglo técnico de CSS). Baja logotipos reales, consigue fotos, prueba letras y mide la página; trae 35 fichas de estilo y recetas 3D. Cuándo no: qué dice cada lámina y su narrativa → kit-presentaciones; qué dice el dato o qué gráfica lo prueba → kit-analisis-datos. Si también está frontend-design, no cargues las dos: esta parte de lo mismo.'
---

# Diseño: estándar Kit Chema

**La idea sale del tema y la escoge la persona.** Esta skill quiso primero acertar sola y luego repartir estilos de catálogo (minimalista,
editorial, suizo…). A ciegas, quien la pidió prefirió las piezas cuya idea venía del asunto: un anaquel con lo que falta, la cortina de un
local cerrado. Ningún programa ni modelo supo predecir qué le gustaría. Así que: idea del tema, material de verdad, tres propuestas a la
vista, y se termina la que escogió.

## 1. Entiende (unos renglones, a la vista)

- **Quién y cuándo:** la persona, el momento, la prisa, y lo primero que viene a saber o a hacer.
- **Qué es y a qué medida:** pantalla, tablero, lámina, página, tienda, cartel. Si va en celular, dilo desde aquí.
- **Qué ya existe:** logotipo, colores, letra, otras pantallas. Si hay identidad, esa manda y las propuestas varían dentro de ella.
- **Qué le gusta a quien te lo pide:** `python3 scripts/propuestas.py gusto <pieza>` arma hojas con lo que ha escogido y lo que ha dejado, en
  imagen. **Ábrelas todas antes de pensar en nada** y di en dos renglones qué tienen en común. Es lo único que ha servido para acertarle:
  sin verlas, tres modelos predijeron su elección 26 de 60 veces; viéndolas, 73 de 108. Si existe `~/.claude/contexto/GUSTO-VISUAL.md`, léelo.

## 2. Junta material de verdad, antes de dibujar

- **Logotipos reales.** Si la pieza nombra una marca, va su logotipo, no un dibujo parecido ni su inicial en un círculo:
  `python3 scripts/logo.py WhatsApp OXXO "BBVA México" --en logos`. Abre `logos/hoja.png`: ahí se ve si es la empresa correcta y si se
  pierde en fondo oscuro. El de la persona está en sus archivos o se le pide; nunca se inventa.
- **Fotos.** Si hay producto, gente o lugar, va foto y va grande. Primero las suyas; si no hay, se generan: `referencias/fotos.md`.
- **Textos y datos** tal como son. Lo inventado se dice.

## 3. Encuentra la idea en el tema

Escribe tres, de una frase, que no se parezcan entre sí:

1. **Lo real manda.** La foto o el objeto ocupa de la mitad a todo el lienzo y la información se acomoda en él.
2. **La respuesta manda.** La frase o la cifra que vino a buscar, enorme, con un solo color fuerte y lo demás en orden.
3. **Un objeto del tema hace el trabajo.** El anaquel que se vacía, la cortina que baja, los globos de chat que se llenan: con los datos
   adentro, no de adorno.

Dos pruebas. Si le cambias el nombre al negocio y la idea sirve igual, no es de este tema. Si la quitas y no se pierde información, es
adorno. Si te nombran un estilo (Bauhaus, suizo, mexicano…), las tres son lecturas de ése; sus señas, en `referencias/estilos/INDICE.md`.

## 4. Propón tres, en imagen

1. **Solo la primera vista,** a su medida, con los mismos textos en las tres. Si puedes lanzar subagentes, una cada quien y a la vez, con
   su idea, las hojas de gusto y las secciones 2, 5 y 6.
2. **Míralas tú primero,** grandes y a una cuarta parte. La que no firmarías se rehace; no rellenes con una mala para que gane otra.
3. **Enséñalas:** `python3 scripts/propuestas.py hacer escoge.html "Qué es" anaquel=a.html cifra=b.html cortina=c.html`. En pi, ábrela
   con `mostrar`; en otro lado, di la ruta. **Ahí te detienes y esperas.**
4. Cuando escoja: `propuestas.py anotar <pieza> escoge.html --escogio 2`, con sus palabras en `--nota`. Si ninguna, `--escogio ninguna`:
   también enseña. Pregunta qué faltó y propón otras tres.

**Si nadie está para escoger** (de noche, sin pantalla, un subagente): haz las tres y abre `escoge.png`, que las trae juntas, al lado de las
hojas de gusto. ¿Cuál escogería **esa persona**, no tú? Termina esa, deja las otras dos a la mano y no anotes nada: no ha escogido.
**Sin proponer:** un arreglo a algo que ya existe, o cuando pide «hazlo directo».

## 5. Que se entienda y que tenga carácter

- **Una cosa manda.** Lo primero que se lee es lo que vino a saber o a hacer, tres veces más grande que lo demás. Luego dos a cuatro
  cosas; lo que sobra baja de nivel o se quita. Si hay que explicarla, está mal compuesta.
- **Junto lo que va junto.** Cada afirmación al lado de su gráfica y de lo que hay que decidir, no el texto en una esquina y la prueba
  en otra. Un tablero con seis zonas iguales no dice nada: `referencias/patrones.md`.
- **Color con motivo.** Uno fuerte que salga del tema o de la marca y uno para lo que se aprieta; lo demás, neutro con temperatura. El
  color dice qué es cada cosa. Tres o cuatro colores vivos en bloques se ven infantiles.
- **Que no sea plano.** Luz, sombra suave, textura o foto con una razón: el producto apoyado en su superficie, la cortina con su
  relieve. Rellenos lisos por todos lados se ven baratos.
- **Letra con voz.** Una con carácter para lo grande y una tranquila para leer, escogidas mirando: `python3 scripts/letra.py prueba "tu
  título"`; `letra.py pon pagina.html "Hanken Grotesk:300,500"` la deja adentro. Lo que se lee, 15 px o más; lo que acompaña, 13.
- **Que no se vea hecho por IA.** Fuera: tarjetas iguales en fila, íconos genéricos en círculos, degradado morado, píldoras y puntitos
  sin función, rótulos en mayúsculas espaciadas, crema con serifa y terracota porque sí, caricaturas de relleno, letra de sistema.
- **Oficio.** Dos o tres ejes que se notan; un juego de radios, grosores y separaciones; cifras alineadas; ninguna palabra sola en el
  último renglón; nada encimado, cortado ni aplastado; contraste de 4.5 a 1.

## 6. Mira y corrige, dos vueltas

1. **Captura y ábrela,** a su medida y a una cuarta parte: ¿qué queda? Haz con ella lo que esa persona vino a hacer.
2. **Señala qué la delata:** lo más genérico que tenga. Quítalo o cámbialo por algo del tema.
3. **Mide:** `python3 scripts/ojo.py pagina.html --modo operar|leer|persuadir`. **FALLA** se corrige; **aviso**, corrige o di por qué
   no; **mirar** es tuyo. Que salga en verde no quiere decir que guste.
4. Vuelve a capturar. ¿Un arreglo apagó la idea? Regrésalo.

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

Di qué idea se escogió y qué se cambió, la medición (fallas antes y después), de dónde salieron fotos y logotipos, y lo que no probaste. Si
copiaste el lenguaje de un autor vivo, de una comunidad o de una marca, dilo: inspirarse en la idea está bien, calcar su obra no.
