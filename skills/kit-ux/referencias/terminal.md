# Terminal: órdenes y pantallas de texto

- **La primera línea contesta.** «3 archivos listos, 1 falló: ventas.csv (falta la columna fecha)». El detalle, después o con `-v`. Si todo salió bien, una línea basta.
- **Ancho:** no pases de 100 columnas y mide el que hay (`tput cols`, `process.stdout.columns`); si no hay terminal, texto plano. Nada se corta en silencio: `…` y cómo ver lo demás.
- **Tablas:** números a la derecha, dos espacios entre columnas, sin marcos. Encabezado tenue. Lo que preocupa, primero.
- **Color:** con los 16 de la terminal (así respeta el tema de quien lo usa) y solo para estado. Siempre con palabra o signo: `✓ ✗ !`. Respeta `NO_COLOR` y cuando la salida no es una terminal. El gris tenue debe leerse también en fondo claro.
- **Avance:** si pasa de un segundo, di qué está haciendo; si sabes cuánto falta, dilo; reescribe el renglón solo en una terminal de verdad.
- **Error:** qué pasó, dónde, y la orden exacta que lo arregla. Va a `stderr` y sale con código distinto de 0. Sin volcado de pila, salvo con `--debug`.
- **Preguntas:** el valor por omisión, a la vista: `¿Borrar 12 respaldos? [s/N]`. Todo lo que se pregunta se puede contestar con una opción, para que corra sin nadie.
- **`--help`:** para qué sirve en una frase, tres ejemplos reales y luego las opciones. Es la documentación que sí se lee.
- **Pantalla completa (TUI):** abajo las teclas que sirven ahí; `?` ayuda, `q` o Escape salen, `/` busca, flechas y `j k` mueven. Al salir, la terminal queda como estaba. Aguanta cambiar de tamaño y 80×24. Mide el ancho de verdad de cada letra: acentos, emojis e íconos no
  ocupan lo que dice `length`. No repintes todo por un número que cambió.
- **Se puede encadenar:** `--json` estable, un dato por renglón, sin adornos cuando va a otro programa.
