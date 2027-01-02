# Patrones: estructura

Puntos de partida para las pantallas que más se piden. Lee solo la que te toca, y suéltalo si el encargo pide otra cosa. Letra de 16 px y aire: lo que sigue es qué va dónde, no cuánto cabe.

## Bandeja: algo espera mi decisión

```
Bandeja   6 por decidir · 3 en curso · 4 sin leer                          título grande; cada número lleva a lo suyo
┌ Esperan tu decisión ─────────────────────────────┐   En curso
│ La que más lleva esperando, ABIERTA:             │   nombre · lleva 1 h 12 min
│ qué se decide, lo necesario para decidir,        │   en qué paso va; «sin avance desde hace 26 min»
│ [Opción que recomiendo] [Otra]  nota opcional    │
└──────────────────────────────────────────────────┘   Terminadas hoy
  la siguiente · su dato clave · 35 min                nombre · qué salió · 13:20
  otra · 3 opciones, de $180 a $10,200 · 31 min
```
- La primera llega abierta y con sus botones, también en el celular. Al decidir, se abre la siguiente ahí mismo y queda «Deshacer».
- Las demás dicen su tipo en una columna aparte (Permiso, Elección, Cambio) y lo que hace decidir: costo, riesgo, si las pruebas pasaron. Orden: la que más espera, con «hace 35 min»; la hora sola obliga a restar.
- Lista y panel aparte solo si lo que se lee es largo (un cambio de código, un documento) y llena el panel. Si queda medio vacío, no era panel.
- Flechas o `J K`, `1–9` la opción, `Z` deshacer: visibles, junto a su botón. Lo que llega no mueve lo que se está leyendo.
- **Falla típica:** la lista completa y ninguna decisión a la vista.

## Monitor: algo está corriendo

- Arriba, la respuesta en una frase: «Va a tiempo: 4 de 9 listos, termina cerca de las 7:20» o «Necesita que hagas algo: …». Es lo único grande.
- Luego los renglones, primero lo atorado. Cada uno: qué es, en qué paso va, cuánto lleva y desde cuándo no avanza. «Sin avance desde hace 12 min» vale más que un porcentaje.
- Lo que ya terminó se pliega. Los números que cambian no mueven a nadie (`tabular-nums`, ancho fijo).
- **Falla típica:** seis medidores que no dicen si hay que preocuparse.

## Tablero: cómo vamos

```
Entregamos más y llegamos más tarde                      la conclusión, en una frase; es lo más grande
9,140 entregas  +12 %       81 % a tiempo  −6 puntos     dos cifras que la prueban; las demás, chicas o en otro nivel
[una gráfica, con la semana que importa marcada]

La ruta norte perdió dos     El retén suma 40 min        por qué: un hecho por columna
camionetas  [su gráfica]     [su gráfica]                con su prueba justo debajo
¿Rentamos otra?              ¿Salimos a las 5:30?        y ahí mismo lo que hay que decidir
```
- **Tres niveles y ya:** qué pasó, por qué, qué decides. Si todo está en la misma vista y al mismo tamaño, nadie sabe por dónde empezar. Es la queja más común de un tablero: «difícil entender todo lo que se está comunicando».
- **Cada hecho con su gráfica y su decisión,** en la misma columna. Si el texto está en una esquina y la prueba en otra, la persona tiene que armarlo sola.
- Cada cifra con su comparación (meta, mes pasado) y su fecha. Una cifra sola no dice nada. El título de una gráfica dice lo que prueba, no «Ventas por mes».
- **El color señala:** uno para lo que está mal, uno para el periodo de hoy, y todo lo demás en gris con temperatura. Un fondo lleno de color compite con los datos.
- Compara en la misma escala y en el mismo lugar: una tabla con barra dentro de la celda le gana a ocho tarjetas con ocho gráficas.
- Lo raro se explica ahí mismo («cerró 3 h por falla eléctrica»); si no, manda a gente a investigar lo ya sabido.
- Lo que no cabe en los tres niveles va en «Ver detalle», no más chico.
- **Falla típica:** la fila de cuatro números enormes, y la conclusión en ningún lado.

## Tabla de trabajo: filtrar, elegir, cambiar

- Título de la página y su resumen («27 por atender») arriba, con tamaño de título. Luego buscar, 2 o 3 filtros que se usan a diario y cuántos quedan («18 de 60 · Quitar filtros»). Los filtros viven en la dirección, para volver y compartir.
- Al marcar un renglón, la barra se vuelve la del lote: «6 elegidos · Pedir resurtido · Cancelar». Di si «todos» son los de la página o los 300.
- Filas de 48 px; de 32 a 40 si se trabaja todo el día con ratón y hacen falta más renglones a la vista. Nombre fuerte y su presentación debajo. El aviso va pegado a su cifra, no en otra columna. Cantidades con − y + y también escribiendo.
- Editar en la celda: Enter guarda y baja, Escape regresa, lo cambiado se distingue hasta que se confirma. Deshacer para todo.
- Ordenar desde el encabezado con `aria-sort`; el orden inicial es el útil (lo que se acaba primero), no el alfabético.
- **Falla típica:** tres botones por renglón, repetidos 60 veces.

## Formulario

- Ancho de 480–640 px, una columna, grupos con título si pasa de unos siete campos. El ancho de cada campo dice cuánto cabe: código postal, corto.
- Lo que se repite se llena de una («mismo horario de lunes a viernes»). Lo que se puede deducir, se deduce y se puede corregir.
- Avance honesto: «faltan 3 datos y 1 documento», con salto a cada uno. Botón siempre activo y abajo, pegado en celular.
- **Falla típica:** pedirlo todo en rojo antes de que la persona escriba nada.

## Revisar cambios de un texto

- Se lee como documento, no como código: texto corrido con lo quitado tachado y lo nuevo subrayado, además del color. Junto a cada cambio, qué significa: «El plazo baja de 30 a 15 días».
- Lo que mueve dinero, fechas u obligaciones va primero y marcado; la redacción, después y se puede aceptar junta.
- Avance a la vista («3 de 7 decididos») y saltos entre pendientes. Si el texto cambia, lo revisado de esa parte vuelve a pendiente.
- **Falla típica:** dos columnas iguales donde hay que jugar a encontrar la diferencia.

## Buscador

- Antes de escribir: lo reciente y dos o tres ejemplos de lo que se puede buscar. Al escribir: resultados desde la segunda letra, sin acentos ni mayúsculas, con el fragmento donde aparece resaltado y su fecha.
- Flechas y Enter desde el cuadro; el resultado se abre al lado sin perder la lista. Escape limpia; otra vez, sale.
- Sin resultados: qué se buscó, qué filtro estorba, la palabra parecida que sí existe.
- **Falla típica:** «No hay resultados» y una lupa triste.

## Ajustes

- Agrupa por lo que la gente quiere lograr («Que no me despierten»), no por módulo. Cada opción dice en un renglón qué pasa si la prendes.
- Interruptor = efecto inmediato, y se nota que quedó. Casilla = parte de algo que se guarda. No los mezcles.
- Una matriz (qué aviso, por dónde) necesita encabezado fijo, toda la celda como blanco y forma de cambiar una columna entera. En celular se vuelve lista por aviso.
- Lo que no se puede apagar se ve prendido y dice por qué. **Falla típica:** interruptores sin saber si «prendido» es silencio o ruido.

## Informe de una página

- Título con la respuesta: «Conviene abrir en Querétaro en abril». Debajo, dos renglones con el porqué y qué se pide aprobar. Quien lea solo eso ya puede decidir.
- Después, las cuentas en una tabla que cuadra a la vista, el riesgo con su tamaño y qué haría cambiar de opinión.
- 65–70 caracteres por renglón, 17–18 px, notas al margen si caben. Se imprime: `@media print` sin fondos, sin cortar tablas, con fecha y página.
- **Falla típica:** cinco secciones del mismo peso y la recomendación en la última.

## Documentación

- Dos lectores: quien llega (del cero al primer resultado en menos de 5 minutos, con la salida que debe ver) y quien vuelve (tabla de opciones, buscador, índice a la vista). No los mezcles en el mismo texto.
- La primera orden que se copia está a la vista al abrir. Un dibujo que explique qué hace la herramienta ayuda si cabe junto a esa orden, no antes.
- Código con botón de copiar, sin el `$` en lo copiado, y con su salida aparte. Lo que falla, con el mensaje exacto para que se encuentre.
- Contenido de 70–80 caracteres, índice de la página a la derecha desde 1200 px, título con ancla.

## Página pública

- En la primera pantalla: qué es, para quién y qué hago, dicho como lo diría una persona, con el precio o la fecha si es lo que se pregunta. Una acción principal, la misma en toda la página; el formulario largo va después.
- Una sola idea visual sacada del tema (su material, su oficio, su dato), hecha con cuidado; lo demás, callado. Si la idea sirve igual para un banco y una panadería, no es la idea.
- Contesta en orden lo que esa persona se pregunta: ¿me sirve?, ¿cómo funciona?, ¿cuánto y cuándo?, ¿y si…?, ¿cómo empiezo? Lo práctico (precio, horario, lugar) se encuentra en 5 segundos.
- Lo que no se sabe no se inventa: ni clientes, ni testimonios, ni cifras.
- **Falla típica:** título grande, tres columnas de ícono y frase, y un botón que dice «Conoce más».
