# Vidrio (glassmorphism y Liquid Glass)

## 1. En una frase

**Persigue** que los controles floten sin borrar lo que hay debajo; **rechaza** la barra opaca que corta el contenido. Es una **capa de función**, no un acabado para tarjetas.

## 2. La teoría, con sus palabras

- **Capa separada.** «Liquid Glass forms a distinct functional layer for controls and navigation elements»; y «Don't use Liquid Glass in the content layer» ([Apple HIG, Materials](https://developer.apple.com/design/human-interface-guidelines/materials)).
- **Con moderación.** «Use Liquid Glass effects sparingly» ([Apple HIG, Materials](https://developer.apple.com/design/human-interface-guidelines/materials)); «always avoid glass on glass» ([Apple, WWDC25 sesión 219](https://developer.apple.com/videos/play/wwdc2025/219/)).
- **Dobla la luz, no la difumina.** Apple llama *lensing* a lo que lo define; antes «materials scattered light» ([Apple, WWDC25 sesión 219](https://developer.apple.com/videos/play/wwdc2025/219/)). Ahí está la diferencia con el glassmorphism de 2020.
- **Dos variantes.** *Regular* se adapta y cuida lo legible; *clear* es más transparente, exige fondo rico y una capa que oscurezca: sobre contenido brillante Apple sugiere 35 % ([Apple HIG, Materials](https://developer.apple.com/design/human-interface-guidelines/materials)).
- **Más desenfoque es mejor** sobre fondos complejos, y que el usuario pueda ajustar la transparencia ([NN/g, 2024](https://www.nngroup.com/articles/glassmorphism/)).
- **La crítica.** NN/g: «anything placed on top of something else becomes harder to see»; iOS 26 «obscures content instead of letting it take the spotlight» ([NN/g, Budiu, 2025](https://www.nngroup.com/articles/liquid-glass/)). Es revisión de experto, sin muestra de usuarios.
- **Qué pasó después.** En la WWDC 2026 Apple redujo la transparencia por defecto y añadió un control de translucidez en iOS 27 ([Wikipedia, Liquid Glass](https://en.wikipedia.org/wiki/Liquid_Glass), [Wikipedia, iOS 27](https://en.wikipedia.org/wiki/IOS_27)). La guía ya habla de «a preferred look for Liquid Glass» en ajustes ([Apple HIG, Materials](https://developer.apple.com/design/human-interface-guidelines/materials)): la queja de legibilidad movió el diseño.

## 3. Traducido a decisiones medibles

*Las medidas sin enlace son punto de partida mío, no norma del estilo. Origen del color: **medido** = muestreado de una foto de la obra (la luz y la cámara lo desvían); **guía** = publicado por su autor; **costumbre** = uso extendido; **propuesta** = elegido por mí.*
- **Retícula:** el contenido va a sangre; el vidrio, en 1 o 2 piezas flotantes a 8–16 px del borde. Máximo 15 % de la pantalla.
- **Concentricidad:** radio interior = radio exterior − separación (24 − 8 = 16 px).
- **Tipografía:** Inter o Instrument Sans (OFL), peso 500–600 sobre vidrio, 15 px o más; nunca 300.

| Color | Hex | OKLCH | Uso | Origen | Contra #f6f8fb | Contra #101418 |
|---|---|---|---|---|---|---|
| Fondo claro | `#f6f8fb` | `oklch(97.8% 0.005 258)` | respaldo opaco claro, 10 % | propuesta | — | 17.38:1 |
| Tinta | `#101418` | `oklch(18.9% 0.010 248)` | texto sobre velo claro, 5 % | propuesta | 17.38:1 | — |
| Cielo | `#7fb4e6` | `oklch(75.2% 0.092 248)` | contenido de ejemplo, 50 % | propuesta | 2.06:1 | 8.43:1 |
| Durazno | `#f3b08c` | `oklch(81.2% 0.093 49)` | contenido de ejemplo, 30 % | propuesta | 1.73:1 | 10.04:1 |
| Acento | `#0b5cc4` | `oklch(49.5% 0.178 258)` | un solo botón principal, relleno sólido, 2 % | propuesta | 5.90:1 | 2.94:1 |
| Noche | `#1b2430` | `oklch(25.7% 0.026 256)` | respaldo opaco oscuro, 3 % | propuesta | 14.71:1 | 1.18:1 |

- **Receta mínima:** `backdrop-filter: blur(24px) saturate(1.4)`, velo blanco al 70 % o más, filo interior blanco al 40 % de 1 px, sombra suave. Con `@supports` y respaldo sólido.
- **El desenfoque no arregla el contraste:** un fondo blanco desenfocado sigue blanco. Peor caso calculado (mezcla en sRGB):

| Texto | Velo | Peor fondo | Contraste |
|---|---|---|---|
| blanco | negro 35 % (la cifra de Apple) | blanco | 2.44:1 |
| blanco | negro 42 % | blanco | 3.03:1 |
| blanco | negro 54 % | blanco | 4.58:1 |
| #111111 | blanco 30 % (ejemplo de NN/g) | negro | 2.21:1 |
| #111111 | blanco 49 % | negro | 4.58:1 |
| #111111 | blanco 70 % | negro | 8.95:1 |


- **Lectura:** si no controlas el fondo, velo de 54 % (oscuro) o 49 % (claro) como piso; 70 % da margen. El 35 % de Apple es para símbolos grandes sobre medios y no alcanza solo.
- **Movimiento:** aparece modulando la refracción, 200–300 ms; con `prefers-reduced-motion`, corte simple. Con `prefers-reduced-transparency` o `prefers-contrast`, fondo sólido.

## 4. En cada medio

- **Interfaz:** barra, menú o reproductor sobre foto, mapa o video. Tablas y formularios, opacos.
- **Lámina o documento:** casi nunca: proyector y PDF lo ensucian. Si acaso, una banda con velo de 70 % sobre foto.
- **Cartel:** vidrio real fotografiado o simulado con refracción de borde; el texto va fuera.
- **Logotipo:** formas llenas y superpuestas por capas, legibles en plano; el efecto lo pone el sistema.
- **Escena 3D:** transmisión con IOR 1.45–1.5, grosor y bisel reales; rugosidad 0–0.1 (claro) o 0.3–0.5 (esmerilado). Necesita entorno que refractar.

## 5. Cuándo sí y cuándo no

- **Sí:** controles breves sobre contenido visual; realidad mixta.
- **No:** texto largo, tableros, lectura bajo el sol, equipos modestos: Microsoft avisa que Acrylic usa mucha GPU y gasta batería ([Microsoft, Acrylic](https://learn.microsoft.com/en-us/windows/apps/design/style/acrylic)).
- **Números:** 4.5:1 en texto, 3:1 en iconos y controles ([W3C, WCAG 1.4.11](https://raw.githubusercontent.com/w3c/wcag/main/understanding/21/non-text-contrast.html)), medidos contra el **peor** fondo que pueda pasar.

## 6. Lo que lo vuelve disfraz

- Tarjetas de vidrio sobre manchas moradas y azules → pon contenido real detrás o quita el vidrio.
- Vidrio sobre vidrio → una capa; encima, rellenos.
- Borde blanco brillante en todo → filo solo donde pega la luz.
- Texto gris claro al 60 % → tinta plena y velo mayor.
- Probarlo solo con el fondo bonito → pásale blanco, negro, texto y una foto ruidosa.

## 7. Tres obras o productos para mirar

- [Meet Liquid Glass, WWDC25](https://developer.apple.com/videos/play/wwdc2025/219/): la teoría con ejemplos de qué no hacer.
- [Acrylic de Microsoft](https://learn.microsoft.com/en-us/windows/apps/design/style/acrylic): vidrio esmerilado sobrio, con respaldos.
- [Análisis de NN/g a iOS 26](https://www.nngroup.com/articles/liquid-glass/): los mismos elementos cuando fallan.

## 8. Prueba de 30 segundos

1. ¿Lo de vidrio es control y no contenido?
2. ¿Pasa 4.5:1 con fondo blanco y con fondo negro?
3. ¿Hay una sola capa?
4. ¿Existe versión opaca y se activa sola?
5. ¿Ver lo de atrás le sirve de algo al usuario?
