---
name: kit-diseno
license: MIT
description: 'Estándar Kit Chema para dirección visual: páginas, pantallas de trabajo, tableros, tiendas, reportes en HTML, carteles, logotipos, láminas que deban verse distintas y piezas o escenas 3D en Blender. Propone tres versiones en imagen, la persona escoge mirando y se termina esa; recuerda su gusto para la siguiente. Úsala al pedir "haz una página", "un dashboard que se vea bien", "mejora la UI/UX", "que se vea premium", "minimalista", "que no se vea como IA", "un cartel", "estilo Bauhaus", "suizo", "mexicano", "algo en 3D", "una escena en Blender", y antes de diseñar cualquier página o pieza que alguien va a ver (no para un arreglo técnico de CSS). Trae siete direcciones listas para usar, 35 fichas de estilo con su teoría, recetas 3D probadas y un programa que mide la página. Cuándo no: qué dice cada lámina y su narrativa → kit-presentaciones; qué dice el dato o qué gráfica lo prueba → kit-analisis-datos. Si también está frontend-design, no cargues las dos: esta cubre lo mismo.'
---

# Diseño: estándar Kit Chema

**El gusto no se adivina: se enseña y se escoge.** Dos versiones de esta skill quisieron acertar solas y, a ciegas, a quien la
pidió le gustaron 1 de 8 y 5 de 10. Ningún rasgo medible predijo qué escogería, y los modelos puestos de jueces tampoco. Por eso
aquí primero se propone, en imagen y con contenido de verdad, y se termina lo que la persona escogió.

## 1. Entiende (tres renglones, a la vista)

- **Quién y cuándo:** la persona, el momento, la prisa, y lo primero que viene a saber o a hacer.
- **Qué es y a qué medida:** pantalla, tablero, lámina, página, tienda, cartel. Si va en celular, dilo desde aquí.
- **Qué ya existe:** logotipo, colores, letra, otras pantallas, fotos. Si hay identidad, esa manda y las propuestas varían dentro
  de ella. Busca las fotos y los datos reales antes de inventar nada.

## 2. Propón tres, en imagen

1. **Lo que ya se sabe de su gusto:** `python3 scripts/propuestas.py gusto <pieza>` y, si existe, `~/.claude/contexto/gusto-visual.md`.
2. **Escoge tres direcciones que de verdad se distingan** en `referencias/direcciones/`: la que más le gusta a esa persona, la que
   mejor le queda al tema y una que no esperaría. Si te nombran un estilo (Bauhaus, suizo, mexicano…), las tres son lecturas de
   ése: estricta, contemporánea y con foto; sus señas están en `referencias/estilos/INDICE.md` y en su ficha.
3. **Solo la primera vista,** a su medida, con los mismos textos y datos en las tres. Son dos o tres minutos cada una; si puedes
   lanzar subagentes, una cada quien y a la vez. Cada una lee su dirección completa y el «Oficio» de abajo.
4. **Míralas tú primero,** grandes y a una cuarta parte. La que no firmarías se rehace; no rellenes con una mala para que gane otra.
5. **Enséñalas:** `python3 scripts/propuestas.py hacer escoge.html "Qué es" minimal=a.html premium=b.html fotografia=c.html`. En pi,
   ábrela con `mostrar`; en otro lado, di la ruta. **Ahí te detienes y esperas.** No sigas con la que a ti te gustó.
6. Cuando escoja: `propuestas.py anotar <pieza> --escogio … --entre …`, con sus palabras en `--nota`. Si no le gustó ninguna,
   también se anota; pregunta qué le faltó y propón otras tres.

**Sin proponer** cuando es un arreglo a algo que ya existe, cuando pide «hazlo directo» o cuando la identidad no deja de dónde
escoger: usa la dirección que más le gusta y di cuál fue.

## 3. Termina la que escogió

- **Respétala.** Misma letra, mismo color, misma composición. Lo que pidió cambiar se cambia; lo demás no se «mejora».
- **Complétala:** las demás secciones y los estados (vacío, cargando, error con salida, éxito), con datos feos: nombres de 60 letras,
  cero, negativos, uno solo, trescientos.
- **El celular se piensa aparte:** a 390 px se redibuja, no se encoge. Blancos de 44 px. Teclado completo y foco visible.
- **Un poco de vida:** lo que se puede tocar responde, y una transición explica un cambio. Nada se mueve por adorno, y se apaga con
  `prefers-reduced-motion`.

## 4. Oficio, en cualquier dirección

- **Que no se vea hecho por IA.** Fuera: tarjetas iguales en fila, íconos genéricos en círculos, degradados, píldoras sin función,
  puntitos de estado, rótulos en mayúsculas espaciadas por todos lados, numeritos decorativos, letra de sistema o la de siempre.
- **Lo primero que se lee es lo que vino a saber o a hacer.** Lo demás espera. Si hay que explicarlo, está mal compuesto.
- **Fotos de verdad.** Si el tema trae gente, producto o lugar, va foto: primero la del dueño; si no hay y tienes con qué
  generarla (Higgsfield u otro), pídela con luz, lente y espacio libre, y «sin texto, sin letreros, sin logotipos». Ábrela y tírala si trae
  letras inventadas, manos raras o etiquetas. Sin foto, escoge una dirección que no la necesite: el dibujo plano de relleno se ve barato.
- **Una sola familia de decisiones:** la misma letra y la misma paleta de principio a fin; un juego de radios, grosores y separaciones;
  todo cae en un eje; nada encimado, cortado ni aplastado.
- **La letra se escoge mirando:** `python3 scripts/letra.py prueba "tu título"` y `letra.py pon pagina.html "Hanken Grotesk:300,500"` la deja
  adentro, sin red. Lo que se lee, de 15 px o más; lo que acompaña, 13. Contraste de 4.5 a 1.
- **Un detalle que solo tendría sentido en esta pieza:** los huevos que quedan dibujados en su charola, la hora a la que cierra el
  pedido. Uno, no cinco.

Si dudas de una regla, `referencias/teoria/`: `percepcion.md`, `composicion-y-letra.md`, `color.md`, `interaccion.md`, `datos.md` y `mitos.md`.
Para listas, formularios y tableros, `referencias/patrones.md`. Lee lo que te toque, no todo.

## 5. Mira y corrige, dos vueltas

1. **Captura y ábrela,** a su medida y a 390 px. Aléjate: ¿qué queda? Haz con ella lo que esa persona vino a hacer.
2. **Mide:** `python3 scripts/ojo.py pagina.html --modo operar|leer|persuadir`. **FALLA** se corrige; **aviso**, corrige o di por qué
   no; **mirar** es tuyo. Un programa no ve si está bonita: que salga en verde no quiere decir que guste.
3. Vuelve a capturar. ¿Un arreglo apagó lo que escogió? Regrésalo.

`scripts/paleta.py` arma un juego claro y oscuro con el contraste ya comprobado a partir de tus colores.

## 6. Cuando no es una página

- **Cartel, lámina o logotipo:** también se proponen tres. Un cartel o una lámina tiene una idea y se entiende en cinco segundos
  desde la última silla. Un logotipo se prueba a 16 px y en negro.
- **3D en Blender:** escoge con la persona en `referencias/3d/muestras.jpg` (trece estilos ya renderizados), lee
  `referencias/3d/metodo.md` completo y la receta en `referencias/3d/estilos/`. Se trabaja por código y mirando: render chico, abrirlo,
  corregir, otra vez. Parte del guion de `scripts/blender/` y de sus números. Luz, materiales y cámara: `fundamentos.md`.
- **Mezclar estilos:** uno manda (estructura y letra) y del otro se toma una sola cosa. Di cuál es cuál.

## 7. Entrega

Di qué dirección se escogió y qué se cambió, la medición (fallas antes y después) y lo que no probaste. Si copiaste el lenguaje de
un autor vivo, de una comunidad o de una marca, dilo: inspirarse en la idea está bien, calcar su obra no.
