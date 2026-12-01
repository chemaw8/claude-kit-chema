# Capa visual de una guía (kit-estudio)

Para quien aprende viendo. Cada pieza visual se **calcula** con las mismas fórmulas que la guía y se **revisa**
renderizada: una figura bonita con un número distinto al del texto enseña el error.

## Qué poner y dónde

| Pieza | Cuándo | Cómo | Dónde vive |
|---|---|---|---|
| **Mapa de dependencias** | siempre, al inicio | Mermaid `flowchart TD` (Obsidian lo dibuja solo); en el PDF, TikZ | nota `.md` y PDF |
| **Flujo de decisión** («¿qué fórmula uso?») | temas con varios casos o métodos | Mermaid con rombos `{¿…?}` y etiquetas en las flechas | nota `.md` |
| **Gráficas de comportamiento** (cómo cambia el resultado con un parámetro) | todo resultado con parámetros: Z con n, posterior al llegar datos, potencia de una prueba | `codigo/figuras.py` (matplotlib, PNG a 160 dpi), con los números del ejemplo anotados | `figuras/`, incrustadas con `![[figuras/x.png]]` y `\includegraphics` |
| **Simulación que ilustra el teorema** | teoremas sobre esperanzas, varianzas o estimadores | nube de puntos simulada + la curva teórica encima | `figuras/` |
| **Demo interactiva** | conceptos donde «mover un parámetro» enseña (credibilidad, a priori vs datos, intervalos) | un solo `.html` sin dependencias: controles deslizantes + resultado + gráfica en `<canvas>` + retos «predice antes de mover» | junto a la guía; enlazada desde la nota |
| **Dibujo a mano** | cuando el estudiante quiera rehacer el diagrama él mismo | Excalidraw (plugin de Obsidian) | `.excalidraw.md` |

## Rieles (también son verificación)

1. **Mismos números.** Los valores por defecto de la demo y los anotados en las figuras se comparan contra el script de
   resultados. Trampa real (2026-11-26): un control deslizante con `step="0.01"` redondeó 2.3333 a 2.33 y la demo mostró
   P = 1.9360 contra 1.9374 de la guía. Usa `step="any"` con valores exactos y `autocomplete="off"` (el navegador
   restaura posiciones viejas).
2. **La demo se abre y se lee en un navegador real** (servidor local, no `file://`): el texto del resultado por defecto
   debe coincidir con la guía, y al mover un control debe cambiar en la dirección que predice la teoría.
3. **Mermaid se valida renderizándolo** antes de entregar (un error de sintaxis no se ve hasta abrir Obsidian):
   `npx -y @mermaid-js/mermaid-cli@11 -p p.json -i d.mmd -o d.png` con `p.json` =
   `{"executablePath":"<salida de: command -v chromium || command -v google-chrome-stable>","args":["--no-sandbox","--headless=new"]}`;
   y se mira el PNG. Requiere Node (npx) y un Chromium; si la máquina no los tiene, se dice en la entrega que los
   diagramas no se validaron (no se dan por buenos).
4. **Figuras revisadas a la vista**: etiquetas que no se encimen, leyenda legible, ejes con nombre y unidad.
5. Etiquetas Mermaid con paréntesis, `=` o comas van entre comillas: `L2["Var x̄ = a + v/n"]`.

## Lo que no sustituye

Lo visual acompaña la demostración, no la reemplaza: ver la curva de Z no es saber derivarla. Cada figura lleva al lado
una pregunta de predicción o remite al teorema que ilustra.
