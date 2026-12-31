---
name: kit-ux
license: MIT
description: 'Estándar Kit Chema para diseñar, construir o revisar interfaces: páginas, tableros, herramientas internas, formularios, tablas, reportes en HTML, componentes y pantallas de terminal. Úsala al pedir "haz una página", "un dashboard", "mejora la UI/UX", "que se vea profesional", "revisa esta pantalla", "que no se vea como IA", y antes de escribir el HTML o CSS de cualquier entregable. Trae un programa que abre la página, la mide y dice qué falla. Cuándo no: láminas o deck → kit-presentaciones; qué gráfica o qué dice el dato → kit-analisis-datos (esta pone cómo se ve); una imagen, póster o video.'
---

# Interfaces: estándar Kit Chema

Ya sabes hacer algo que se ve bien en una captura. Lo que se escapa es que se use sin pensar, que aguante datos de
verdad, que sirva con teclado y en el celular, y que se sienta de ese negocio y no de cualquiera. Esta skill es corta a
propósito y **no te pide apretar ni adornar**: decide cuatro cosas, construye con soltura, mide y corrige una vez.

## 1. Decide antes de dibujar (cuatro renglones, a la vista)

- **Quién y cuándo.** La persona, el momento y la prisa: «la contadora, 40 minutos diarios», no «el usuario».
- **Lo primero.** La decisión o la acción por la que abre la pantalla. Llega **abierta**: con su contexto y sus botones a
  la vista, sin un clic de más, también en el celular. Es lo más grande de la pantalla.
- **La idea propia.** Una sola, sacada del tema, y **dentro de la pieza que se usa**: la repisa del taller que es el
  calendario, la diferencia por conciliar que baja a cero paso a paso. Se dibuja **una vez, donde se decide**: repetida
  en cada renglón es ruido, y si pide leyenda no se entendió. Si empuja el contenido, compite con la acción o sirve
  igual para otro negocio, es adorno: fuera.
- **El modo**, que cambia lo demás:

| | Operar (herramienta, tablero, formulario) | Leer (informe, guía) | Persuadir (página pública) |
|---|---|---|---|
| Letra | **16 px**; apoyo 14 | 18 px; apoyo 15–16 | 18 px; apoyo 16 |
| Títulos | página 28–32, sección 20–22 | 36–44 y 24–28 | 48–72 y 28–40 |
| Aire | renglón de dos líneas, 60–72 px; tabla, 44–52 | 60–70 caracteres por renglón | que guía a la acción |
| Primera pantalla | lo que toca hacer ya, abierto | qué es y la primera orden o la respuesta | una idea, una frase y un botón; lo demás, abajo |
| Falla típica | todo del mismo tamaño y apretado, o media pantalla vacía | texto antes de lo que se vino a buscar | plantilla que sirve para cualquiera, o todo encima |

Lo que se lee va a 16 px; lo que acompaña a un dato (fecha, nota), a 14; una tabla que de verdad necesita más columnas, a 15.
Nada baja de 13. Si el proyecto ya tiene identidad,
esa manda. Si no, sácala del tema: sus materiales, sus documentos, sus palabras. `scripts/paleta.py` da claro y oscuro ya
comprobados.

## 2. Construye

Si te toca una bandeja, un tablero, una tabla, un formulario, un buscador, ajustes, un informe o una página pública, lee
su parte en `referencias/patrones.md`. Para una duda puntual: `referencias/visual.md` (letra, color, gráficas),
`referencias/interaccion.md` (estados, teclado, movimiento, textos) o `referencias/terminal.md`.

1. **La jerarquía se ve de lejos.** Entrecierra los ojos: debe quedar una cosa, luego dos o tres, luego el resto. Cada
   nivel, al menos 1.25 veces el siguiente, con peso y aire distintos. Las secciones llevan título de verdad.
2. **Cada cosa junto a su dato.** El aviso, pegado a la cifra que lo causa; el botón, a lo que cambia; una cantidad se
   corrige ahí mismo, con − y + además de escribirla. El nombre y su presentación, en dos líneas, no partidos.
3. **Se decide sin abrir.** Cada renglón dice de qué tipo es (permiso, elección, cambio) y el dato que hace elegir: costo,
   riesgo, qué falta. En la misma columna, para bajar la vista y comparar.
4. **Ni hueco ni montón.** Usa el ancho: lo que se explica junto a su ejemplo, lado a lado. Un panel medio vacío sobra;
   cinco cosas compitiendo, también. Lo que no ayuda a la tarea se quita, no se achica.
5. **Datos reales y feos:** nombres de 60 letras, cero, negativos, uno solo, trescientos. Diseña con el peor.
6. **Los estados existen:** vacío, cargando, error con salida, sin conexión, éxito. Cada uno dice qué pasó y qué hacer.
7. **Un botón fuerte por zona**, con verbo y objeto. Lo reversible se hace y se deshace; solo lo que no tiene regreso se confirma.
8. **Las cifras se comparan:** a la derecha, `tabular-nums`, mismos decimales, unidad en el encabezado.
9. **El teclado llega a todo**, el foco se ve y vuelve a donde estaba. Nada brinca; lo escrito y el lugar se conservan.
10. **El celular se piensa aparte:** qué va primero, qué se pliega, blancos de 44 px. La acción principal, sin desplazarse;
    nada fijo que tape el contenido, y nada que parta una orden o un nombre a la mitad.
11. **Las palabras son diseño.** Las de quien usa. Sin relleno, sin «¡Bienvenido!».

**Evita** (revisado 2026-12; salvo que lo pidan): una tarjeta para cada cosa; la etiqueta en MAYÚSCULAS espaciadas sobre
cada título; bordes izquierdos de color; el número gigante con su letrero chico repetido en fila; adornos ajenos al tema.

## 3. Mide y mira

```bash
python3 scripts/ojo.py pagina.html --modo operar      # o una dirección http://…
```

Abre la página de verdad en 375, 768 y 1440 px, en claro y oscuro; recorre con Tab y mide. **FALLA** se corrige
siempre. **Aviso** es convención: corrígelo o di por qué no. **Mirar** es lo que solo decide una persona.

- **Mira las capturas**, primero la de 375 px. ¿Se lee cómodo sin acercarse? ¿En 5 segundos se sabe qué hacer? ¿Qué hay
  grande que no importa, o chico que sí? ¿Qué zona sobra? ¿Podría ser de cualquier otro?
- Mide también lo que no se ve al abrir (un diálogo, un error, la lista vacía) con `--pasos`. Los clics son de verdad: en una
  aplicación con datos usa una copia. Con `--pasos` mide solo en claro (`--tema ambos` los repite en oscuro) y los diálogos se
  cancelan (`--acepta-dialogos` los acepta).
- Corrige una vez, vuelve a medir y comprueba que **la función sigue sirviendo**: un arreglo visual rompe cosas. Para ahí.

## 4. Entrega

Di qué puede hacer la persona, cómo quedó la medición (fallas antes y después), qué avisos dejaste a propósito y qué
no probaste. Lo que mide el programa no es lo mismo que gente usándola: no lo digas como si lo fuera.

Las reglas con número, su fuente y qué tan firmes son (norma, estudio o costumbre) están en las referencias.

## Qué tan buena es (experimental, medida el 2026-12-31)

A ciegas, tres familias de modelos, doce encargos que quien escribió la skill no conocía, una página por encargo:

| Contra | Tarea | Jerarquía | Lectura | Espacio | Celular | Detalle | Carácter | Preferida |
|---|---|---|---|---|---|---|---|---|
| Sin skill | **10 a 1** | 7 a 3 | 8 a 3 | 6 a 4 | 8 a 4 | 5 a 5 | 7 a 4 | 7 a 2 |
| `frontend-design` | **9 a 2** | 7 a 3 | **11 a 0** | 7 a 3 | 8 a 4 | **3 a 7** | **0 a 12** | 7 a 4 |
| `ui-ux-pro-max` | 7 a 4 | 4 a 4 | 9 a 3 | 8 a 3 | 7 a 5 | **2 a 8** | 7 a 5 | 7 a 4 |

La regla escrita antes pedía 9 de 12 en «preferida»: **no se alcanzó**. Lo demás es exploratorio: en negritas, p < 0.05 con la prueba que
se fijó, sin corregir por ser 24 comparaciones; solo el 11 a 0 y el 0 a 12 aguantan esa corrección. Regla, encargos y votos, en
`docs/pruebas/kit-ux-2026-12-31.md` del repo del kit.

**Dónde pierde:** en acabado fino y en carácter. Úsala para herramientas, tableros, formularios y lectura; antes de entregar, da una
vuelta solo a los detalles (alineación, bordes, íconos, estados). Si la página vive de su personalidad visual, suma `frontend-design`.
Los jueces fueron modelos viendo capturas, no personas usándolas.
