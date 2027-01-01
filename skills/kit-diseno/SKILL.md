---
name: kit-diseno
license: MIT
description: 'Estándar Kit Chema para dirección visual con teoría: páginas, tableros, herramientas internas, reportes en HTML, carteles, logotipos, láminas que deban verse distintas y piezas o escenas 3D en Blender. Úsala al pedir "haz una página", "un dashboard que se vea bien", "un cartel", "mejora la UI/UX", "que tenga personalidad", "que no se vea como IA", "estilo Bauhaus", "suizo", "brutalista", "mexicano", "algo en 3D", "una escena en Blender", y antes de diseñar cualquier página o pieza que alguien va a ver (no para un arreglo técnico de CSS). Trae fichas de estilo con su teoría, medidas y colores tomados de obras; percepción, color, letra, interacción y datos con su evidencia; recetas 3D probadas; y un programa que mide la página. Cuándo no: qué dice cada lámina y su narrativa → kit-presentaciones; qué dice el dato o qué gráfica lo prueba → kit-analisis-datos. Si también está frontend-design, no cargues las dos: esta cubre lo mismo.'
---

# Diseño: estándar Kit Chema

Ya sabes hacer algo correcto. Lo que se escapa es que sea **de alguien**: que de lejos se reconozca de qué trata y que nadie
lo confunda con otro. Cuando una persona escoge sin saber cuál es cuál, gana lo que tiene cuatro cosas: **una pieza grande
dibujada con los datos del tema, color en áreas, todo de un vistazo y títulos con letra de carácter**. Usable es el piso; eso es
el trabajo.

## 1. Decide antes de dibujar (cinco renglones, a la vista)

- **Quién y cuándo.** La persona, el momento, la prisa. Y lo primero que viene a hacer o a saber.
- **La pieza.** Lo que la gente recordará: un dibujo grande hecho con el objeto o los datos del tema. **Es** la herramienta o el
  argumento, no su adorno: la hoja de tanteo que se llena, el riego como tuberías con su hora, el cielo de esa noche, la ruta en
  el mapa, el dinero como franjas que se van restando. Ocupa de un tercio a la mitad de la primera vista. Para hallarla:
  ¿con qué papel, plano, aparato o mapa trabaja quien ya hace esto? Piensa tres y quédate con la que se entiende sin leyenda.
  Si serviría igual para otro negocio, no es. En una consola donde se comparan muchas filas, la pieza es la tabla misma, bien
  dibujada: no le quites lugar para poner un dibujo.
- **El estilo.** Si te lo nombran (Bauhaus, suizo, Memphis…), hazlo como ya lo conoces: medido, ahí esta skill no te mejora y una
  pieza forzada estorba. Usa `referencias/estilos/INDICE.md` para comprobar que se reconozca en un segundo (sus señas, a plena
  fuerza y con sus colores) y la ficha para sacar medidas y poder explicar de dónde viene cada decisión. Si no te lo nombran,
  escógelo por lo que comunica o sácalo de los materiales del tema.
- **La letra y el color.** La letra de título se escoge mirando, no de memoria: `python3 scripts/letra.py prueba "tu título"` lo
  pone en treinta tonos (madera, máquina, didona, estarcido, a mano…); `letra.py pon pagina.html "Bevan"` la deja adentro, sin red.
  La condensada industrial (Big Shoulders, Oswald, Bebas) es la primera que se le ocurre a todos: solo si el tema es de cartel. Para
  leer, una neutra. El color sale del objeto (la duela, la red, el papel del boleto): un fondo que no sea blanco por omisión, uno
  que ocupe áreas y uno que solo señale. Cuatro a seis valores con nombre.
- **El riesgo.** Lo único raro que te vas a permitir, y por qué le toca a este tema.

Relee los cinco: lo que saldría igual para cualquier encargo parecido, cámbialo. Si el proyecto ya tiene identidad, esa manda.

## 2. Compón

1. **Primero el panorama.** Se ve todo de una vez: la semana completa, los doce sectores, las tres canciones hasta el depósito.
   El detalle se abre al lado o dentro, sin tapar. No escondas el conjunto detrás de un formulario.
2. **El color trabaja en áreas.** Fondo teñido, bandas, bloques llenos. Un color, un significado. Lo que señala (alerta, elegido,
   hoy) aparece poco. La tarjeta blanca con borde gris de 1 px sobre gris claro es lo que sale cuando nadie decidió.
3. **Una cosa enorme, dos o tres medianas, el resto parejo.** Cada nivel, al menos 1.25 veces el siguiente; el título o la cifra
   que manda, de 3 a 6 veces el texto.
4. **Llena el lienzo con intención.** El vacío separa o da peso; un hueco que nadie decidió se ve como olvido. Ni apretado ni a
   medio llenar: a 1440 px la primera vista ya dice de qué trata y deja actuar.
5. **Las etiquetas van encima de su dato**, no en una leyenda aparte. Cada renglón se compara con el de abajo: mismas columnas,
   cifras a la derecha con `tabular-nums`.
6. **Oficio en lo chico:** un solo juego de radios, grosores y separaciones; íconos del mismo trazo; textos que no cuelgan; nada
   encimado ni a medio píxel. Aquí se nota si lo hizo alguien.

Lee lo que te toque, no todo: `referencias/teoria/percepcion.md` (qué se ve primero), `composicion-y-letra.md`, `color.md`,
`interaccion.md` (formularios, estados, movimiento, agentes de IA), `datos.md` (gráficas y tablas) y `mitos.md` (reglas populares
que no se sostienen); para pantallas que se repiten (listas, formularios, tableros), `referencias/patrones.md`. Cada regla dice qué tan firme es y cuándo no aplica.

## 3. Que además sirva

- Datos feos: nombres de 60 letras, cero, negativos, uno solo, trescientos. Estados: vacío, cargando, error con salida, éxito.
- Lo reversible se hace y se deshace; solo lo que no tiene regreso se confirma. El botón dice verbo y objeto.
- Teclado completo y foco visible. Texto de 16 px en lo que se lee, 13 como mínimo en lo que acompaña.
- El celular se piensa aparte: la pieza se redibuja para 390 px (se gira, se parte, se desliza), no se encoge. Blancos de 44 px.
- Las palabras de quien la usa. Sin relleno ni «¡Bienvenido!».

## 4. Mira y corrige, dos vueltas

1. **Captura a 1440 y a 390 px y ábrelas.** Aléjate: ¿qué queda? Tapa los textos: ¿la pieza sola dice de qué trata? Aplica la
   «prueba de 30 segundos» de la ficha del estilo. Busca lo que se ve de plantilla y cámbialo.
2. **Mide:** `python3 scripts/ojo.py pagina.html --modo operar|leer|persuadir`. **FALLA** se corrige; **aviso**, corrige o di por
   qué no; **mirar** es tuyo. Un programa no ve personalidad: que salga en verde no quiere decir que esté bien.
3. **¿Le sirve a quien la pidió?** Haz con la página lo que esa persona vino a hacer. Si la pieza le quitó lugar a eso, encoge la
   pieza: es en lo que más falla una página vistosa.
4. Vuelve a capturar. ¿Un arreglo apagó la pieza? Regrésalo: la segunda vuelta es para detalle, no para suavizar.

`scripts/paleta.py` arma un juego claro y oscuro con el contraste ya comprobado a partir de tus colores.

## 5. Cuando no es una página

- **Cartel, lámina o logotipo:** cada ficha trae su renglón por medio. Un cartel tiene una idea, se entiende a cinco metros y
  sigue funcionando en un tono. Un logotipo se prueba a 16 px y en negro. Ábrelo como imagen antes de entregar.
- **3D en Blender:** escoge en `referencias/3d/muestras.jpg` (trece estilos ya renderizados), lee `referencias/3d/metodo.md` completo
  y la receta en `referencias/3d/estilos/`. Se trabaja por código y mirando: render chico, abrirlo, corregir, otra vez. Parte del
  guion de `scripts/blender/` y de sus números, que salieron de renders que sí funcionaron. Luz, materiales y cámara: `fundamentos.md`.
- **Mezclar estilos:** uno manda (estructura y letra) y del otro se toma una sola cosa. Di cuál es cuál.

## 6. Entrega

Di en tres renglones la idea de la pieza, el estilo y por qué le toca, y el riesgo. Luego la medición (fallas antes y después) y lo
que no probaste. Si copiaste el lenguaje de un autor vivo, de una comunidad o de una marca, dilo: inspirarse en la idea está
bien, calcar su obra no.
