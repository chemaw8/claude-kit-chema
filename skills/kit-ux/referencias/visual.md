# Visual: reglas con número

Qué tan firme es cada una: **N** norma (WCAG, RAE) · **E** estudios · **C** costumbre de sistemas serios. Lo que dice N se cumple; de lo demás te puedes apartar si sabes por qué. Fuentes al final.

## Letra

| Regla | Valor | |
|---|---|---|
| Cuerpo | 16 px en herramienta, 18 en lectura y página pública. En pantalla de pared: 0.25 px por cada cm de distancia | C, E |
| Piso | 14 px para el apoyo; 13 solo en una tabla densa de verdad | C |
| Interlineado | párrafos 1.45–1.6; celdas y etiquetas 1.25–1.45; títulos 1.05–1.3 | C |
| Renglón | 45–80 caracteres contados, no `ch`. El óptimo exacto está en disputa: no lo fuerces | C |
| Escala | 5 a 7 tamaños, y que se distingan de lejos: el siguiente ≥ 1.25 veces. 14, 16, 20, 28, 36, 48 alcanza | C |
| Pesos | 400 y 600; máximo tres. Nada menor a 400 por debajo de 24 px | C |
| Espacio entre letras | 14 px −0.005 em; 20 px −0.015; ≥ 32 px −0.02. MAYÚSCULAS +0.05 a +0.1 | C |
| Familias | una de texto y, si hace falta, una monoespaciada o una de títulos. Que se note por qué | C |
| Cifras | `font-variant-numeric: tabular-nums` donde se comparan o cambian | C |
| Cortes | `text-wrap: balance` en títulos, `pretty` en párrafos; última línea con dos palabras o más | C |
| Tolerancia | nada se corta con interlineado 1.5, letra +0.12 em, palabra +0.16 em, párrafo 2 em | N |

**Español.** Mayúsculas con tilde (deja aire arriba: con interlineado menor a 1.1 se corta). Comillas « » y, dentro, “ ”. Inciso con raya —así—, nunca `--`. `…` y no tres puntos. Se abre con ¿ y ¡. Número y unidad van pegados
con espacio duro: 48 px, 12 %. Miles en producto mexicano: `1,234.50` (`es-MX`); menos de verdad: −5. `lang="es-MX"`.

## Color

- Texto ≥ 4.5:1; grande (≥ 24 px, o ≥ 18.7 px en negrita) ≥ 3:1. Bordes de campos, íconos que dicen algo y foco ≥ 3:1. (N)
- WCAG se queda corto en oscuro: un gris con 4.5:1 sobre `#121212` casi no se lee. Ahí mide APCA: cuerpo Lc 75 o más, apoyo Lc 60. (C)
- Nada se dice solo con color: suma palabra, forma o signo. Cerca de 8 de cada 100 hombres no distingue rojo de verde. (N)
- Neutros en casi todo; un acento para la acción; éxito, aviso, error e información para lo que son. Un color, un significado por pantalla. (C)
- Construye en OKLCH, por función y no por nombre: 1–2 fondo, 3–5 componente (reposo, encima, presionado), 6–8 borde, 9–10 sólido, 11–12 texto. (C)

**Oscuro no es invertir.** Fondo `#111`–`#181818`; texto `#e4e4e4`–`#eee`; lo más elevado es más claro (la sombra casi no se ve); colores con menos croma; vuelve a medir cada par. Ofrece los dos y sigue al sistema; claro se lee mejor, sobre todo
con letra chica. (E) `color-scheme: light dark` para que campos y barras del navegador acompañen.

## Espacio

- Escala cerrada: 2, 4, 8, 12, 16, 24, 32, 48, 64, 96. Lo que no esté ahí, que sea a propósito. (C)
- Entre grupos ≥ 1.5 veces el espacio de adentro; mejor 2. Con 1.25 la gente ya duda qué va con qué. (E)
- Un título va más cerca de lo suyo que de lo anterior: arriba el doble que abajo. (C)
- Agrupa con espacio; luego con fondo; al último con borde. Máximo dos cajas una dentro de otra. (C)
- **Visto en esta skill (2026-12-31):** su primera versión pedía 14–15 px y filas de 32–44, y perdió en lectura contra no usar skill, 12 encargos a 1. La segunda pide 16 px y aire, y va 8 a 3. Cambiaron también los encargos y otras reglas: apunta a la letra, no lo prueba.
- Más denso se logra quitando, no apretando: buscar tarda más con más elementos en total, no con menos aire entre ellos. (E)
- Radio de adentro = radio de afuera − separación, nunca menos de 0. Dos o tres radios en todo el producto. (C)
- Sombras: una sola luz; al subir, más lejos y más difusa, menos opaca. En oscuro, superficie más clara. (C)

## Tablas

Texto a la izquierda, números a la derecha y su encabezado igual. Mismos decimales en la columna; la unidad, en el encabezado. Fila de 44–52 px; 36–40 solo si se comparan decenas a la vez. Línea tenue **o** cebra, no las dos. Encabezado fijo si no cabe en la
ventana; primera columna con nombre, no con un folio. Lo que cambia o preocupa se marca en la celda, no con otra columna. Total separado y en 600. En celular: primero decide qué dos datos importan; lo demás se abre.

## Gráficas (cómo se ven; cuál usar lo dice kit-analisis-datos)

- Comparar cantidades: posición y largo antes que ángulo, área o color. Barras desde cero siempre; líneas no hace falta. (E)
- Etiqueta junto a la línea hasta 5 series; leyenda solo si no cabe, en el mismo orden. Más de 6 o 7 colores: agrupa o separa en paneles. (E, C)
- Alto del área ≥ 80 px; retícula casi invisible (15–20 % de opacidad); 3 a 5 marcas en el eje; números redondos. (E, C)
- El título dice el hallazgo, no el nombre de los datos. Fecha y unidad, siempre. (C)

## Detalles que se notan sin saber por qué

Controles en la misma fila, mismo alto (±0.5 px). Bordes izquierdos alineados de verdad: 1 a 3 px de diferencia se ven como error. Ícono y texto centrados entre sí, trazo parejo con la letra, un solo juego. Pasar el ratón no cambia el peso ni mueve
a nadie. El foco sigue la forma del control, a 2 px, y nunca queda tapado. Barra de desplazamiento con lugar reservado (`scrollbar-gutter: stable`). Imágenes con `width` y `height`. El esqueleto mide lo mismo que lo que llega. Sin `transition: all`.
Texto cortado siempre recuperable (también con teclado). `::selection` y `accent-color` con tu color. Campos de 16 px en celular (si no, iOS acerca la página). Anclas con `scroll-margin-top`. Subrayado que no corta la g ni la p (`text-underline-offset: .15em`).

## Lo que se repite y no es cierto

La proporción áurea no gusta más (en un estudio con 301 personas ganó 1:1). «Nunca negro puro»: `#111` y `#000` casi miden igual; es gusto. «Siempre múltiplos de 8»: los sistemas que lo dicen usan 2, 4 y 12. «Máximo tres clics»: sin datos; importa que cada paso
sea obvio. «Serif para papel»: sin efecto general. «Oscuro descansa la vista»: no para leer.

**Fuentes** (consultadas el 2026-12-31): WCAG 2.2 y sus «Understanding» (w3.org/WAI/WCAG22); APCA (git.apcacontrast.com); RAE, Diccionario panhispánico de dudas; Carbon, Fluent, Primer, Radix, GOV.UK y USWDS; Kubovy, agrupación por distancia
relativa; Weller, densidad y búsqueda (2004, 10 personas); Piepenbrock y Palmén, claro contra oscuro; Heer y Bostock, réplica de Cleveland-McGill; Tseng, colores por categoría; Vercel Web Interface Guidelines; Rauno Freiberg, interfaces.rauno.me.
