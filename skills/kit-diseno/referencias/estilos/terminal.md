# Terminal / TUI

## 1. En una frase

**Persigue** densidad, teclado y respuesta inmediata, con el texto como interfaz; **rechaza** la decoración que no informa. La rejilla de caracteres es su material real, no un disfraz de *hacker*.

## 2. La teoría, con sus palabras

- **Primero la persona.** «If a command is going to be used primarily by humans, it should be designed for humans first» ([clig.dev](https://clig.dev/)).
- **Decir lo justo.** «The terminal is a world of pure information»; dice de menos si se queda callado minutos, de más si vacía páginas de depuración ([clig.dev](https://clig.dev/)).
- **Piezas simples que se combinan** y consistencia con lo que la gente ya sabe ([clig.dev](https://clig.dev/)).
- **Color con intención.** «If everything is a different color, then the color means nothing» ([clig.dev](https://clig.dev/)). Apágalo si no hay terminal o si existe `NO_COLOR` ([no-color.org](https://no-color.org/)).
- **Firmeza:** guía abierta de practicantes, muy adoptada; no es norma ni estudio. Habla de comandos; las pantallas completas (TUI) son extensión mía.
- **En contra del «siempre oscuro»:** en la revisión de NN/g, con visión normal se lee y detecta mejor en claro, y la ventaja crece con letra pequeña; sin diferencia en fatiga ([NN/g, modo oscuro, 2020](https://www.nngroup.com/articles/dark-mode/)). Ofrece ambos.

## 3. Traducido a decisiones medibles

*Las medidas sin enlace son punto de partida mío, no norma del estilo. Origen del color: **medido** = muestreado de una foto de la obra (la luz y la cámara lo desvían); **guía** = publicado por su autor; **costumbre** = uso extendido; **propuesta** = elegido por mí.*
- **Retícula:** la celda. Diseña para 80 × 24 y crece a 120+; paneles en proporción 1:2; 1 celda de margen interior. En web: unidades `ch` y altura de línea entera.
- **Tipografía:** una sola monoespaciada: JetBrains Mono, IBM Plex Mono o Geist Mono (OFL). Un tamaño; la jerarquía sale de negrita, mayúscula, inverso y posición.

| Color | Hex | OKLCH | Uso | Origen | Contra #14171a | Contra #d8dee4 |
|---|---|---|---|---|---|---|
| Fondo | `#14171a` | `oklch(20.3% 0.008 248)` | 85 % | propuesta | — | 13.26:1 |
| Texto | `#d8dee4` | `oklch(89.8% 0.010 248)` | 10 % | propuesta | 13.26:1 | — |
| Atenuado | `#8b949e` | `oklch(66.2% 0.018 251)` | ayudas y unidades, 2 % | propuesta | 5.84:1 | 2.26:1 |
| Foco | `#6cb6ff` | `oklch(75.8% 0.129 250)` | panel activo y selección, 2 % | propuesta | 8.37:1 | 1.58:1 |
| Bien | `#6bc46d` | `oklch(74.4% 0.149 144)` | estado, con palabra o signo, 1 % entre los tres | propuesta | 8.34:1 | 1.58:1 |
| Aviso | `#daaa3f` | `oklch(76.3% 0.133 84)` | estado, con palabra o signo | propuesta | 8.39:1 | 1.58:1 |
| Error | `#ff7b72` | `oklch(73.4% 0.163 26)` | estado, con palabra o signo | propuesta | 7.13:1 | 1.85:1 |

- **Color real:** en una terminal usa los 16 colores ANSI del usuario; no impongas hex salvo que detectes color verdadero.
- **Línea:** caracteres de caja (`─ │ ┌`) solo para separar paneles; el activo cambia de color **y** de título. Sin sombra.
- **Imagen:** barras `▁▂▃▅▇`, minigráficas y tablas alineadas: números a la derecha, unidad en el encabezado.
- **Movimiento:** solo progreso real; responde en menos de 100 ms y di qué se está haciendo.

## 4. En cada medio

- **Interfaz:** lista a la izquierda, detalle a la derecha, atajos al pie, `?` abre ayuda, `/` busca, `q` sale. Siempre salida `--json` para agentes.
- **Lámina o documento:** un bloque de sesión real, recortado a lo que prueba el punto; el resto en letra normal.
- **Cartel:** una salida verdadera ampliada, con una línea resaltada.
- **Logotipo:** marca que quepa en 3 × 5 celdas o en un solo carácter.
- **Escena 3D:** pantalla legible primero; curvatura y brillo muy bajos, desactivables.

## 5. Cuándo sí y cuándo no

- **Sí:** herramientas internas, operación, agentes de código, un sistema operativo propio, uso diario experto.
- **No:** público general, primera vez, captura larga, lectura de textos.
- **Contraste:** texto 13.26:1; atenuado 5.84:1; error 7.13:1; foco 8.37:1. Las TUI suelen funcionar mal con lector de pantalla: ofrece salida lineal.

## 6. Lo que lo vuelve disfraz

- Verde fósforo sobre negro con líneas de barrido → color con significado y fondo legible.
- Texto que se teclea solo → muéstralo completo ya.
- `> INICIANDO SISTEMA…` falso → estado verdadero o nada.
- Marcos dentro de marcos → un nivel; lo demás, espacio.
- Monoespaciada en párrafos de una web común → solo código, datos y columnas.

## 7. Tres obras o productos para mirar

- [lazygit](https://github.com/jesseduffield/lazygit): paneles, atajos a la vista, contexto siempre presente.
- [btop](https://github.com/aristocratos/btop): gráfica densa dentro de la celda.
- [Charm](https://charm.sh/): muestra de cuánto carácter cabe en la terminal.

## 8. Prueba de 30 segundos

1. ¿Se usa completo sin ratón?
2. ¿Se entiende con `NO_COLOR=1`?
3. ¿Aguanta 80 × 24?
4. ¿Cada marco separa dos cosas distintas?
5. ¿Hay forma de pedir el dato sin la interfaz?
