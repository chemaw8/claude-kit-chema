# Neobrutalismo

## 1. En una frase

**Persigue** que la interfaz se vea dibujada, franca y con carácter; **rechaza** lo pulido e intercambiable. **No tiene teoría propia:** es una tendencia visual que toma el nombre, no los principios, del brutalismo.

## 2. La teoría, con sus palabras

- **Definición de NN/g:** «a visual-design trend defined by high contrast, blocky layouts, bold colors, thick borders, and "unpolished" elements»; frente al brutalismo web, es más colorido y ordenado ([NN/g, 2025](https://www.nngroup.com/articles/neobrutalism/)).
- **Sus consejos:** 2 o 3 colores fuertes, márgenes de 24–32 px, títulos al menos al doble del texto, letra neutra en párrafos ([NN/g, 2025](https://www.nngroup.com/articles/neobrutalism/)). Son recomendación de experto, no estudio.
- **Lo que sí lo sostiene:** señales claras de qué se puede tocar. Con señales débiles la gente tardó 22 % más y fijó la vista 25 % más (71 participantes, [NN/g, señales débiles](https://www.nngroup.com/articles/flat-ui-less-attention-cause-uncertainty/)). Borde y sombra dura son señal fuerte; ojo: el estudio no probó este estilo.
- **Lo que lo contradice:** si todo lleva borde grueso y color, nada destaca; lo distinto se recuerda solo si lo demás es parejo ([Laws of UX, Von Restorff](https://lawsofux.com/von-restorff-effect/)).

## 3. Traducido a decisiones medibles

*Las medidas sin enlace son punto de partida mío, no norma del estilo. Origen del color: **medido** = muestreado de una foto de la obra (la luz y la cámara lo desvían); **guía** = publicado por su autor; **costumbre** = uso extendido; **propuesta** = elegido por mí.*
- **Retícula:** 12 columnas rectas, bloques de tamaños claramente distintos (1:2), separación 24–32 px.
- **Tipografía:** Archivo Black o Bricolage Grotesque 800 en títulos; DM Sans 500 en texto (OFL). La biblioteca de referencia usa 700 y 500 ([código de neobrutalism.dev](https://raw.githubusercontent.com/ekmas/neobrutalism-components/main/src/styling/globals.css)).

| Color | Hex | OKLCH | Uso | Origen | Contra #dcebfe | Contra #000000 |
|---|---|---|---|---|---|---|
| Fondo | `#dcebfe` | `oklch(93.5% 0.030 254)` | página, 50 % | guía, neobrutalism.dev | — | 17.35:1 |
| Blanco | `#ffffff` | `oklch(100.0% 0.000 90)` | superficies, 25 % | guía, neobrutalism.dev | 1.20:1 | 21.00:1 |
| Negro | `#000000` | `oklch(0.0% 0.000 0)` | texto, borde, sombra, 12 % | guía, neobrutalism.dev | 17.35:1 | — |
| Azul | `#5294ff` | `oklch(67.5% 0.172 260)` | acción principal, 7 % | guía, neobrutalism.dev | 2.46:1 | 7.03:1 |
| Amarillo | `#facc00` | `oklch(86.0% 0.176 92)` | un aviso o destacado, 4 % | guía, neobrutalism.dev | 1.26:1 | 13.70:1 |
| Rojo | `#ff4d50` | `oklch(67.3% 0.214 24)` | error, 2 % | guía, neobrutalism.dev | 2.69:1 | 6.42:1 |

- **Borde:** 2 px parejo (3–4 px solo en la pieza principal). **Radio:** 5 px, o 0; uno solo.
- **Sombra:** `4px 4px 0 0 #000`, sin desenfoque ([código de neobrutalism.dev](https://raw.githubusercontent.com/ekmas/neobrutalism-components/main/src/styling/globals.css); NN/g da el mismo ejemplo). Misma dirección siempre.
- **Regla de altura:** lleva sombra **solo lo que se presiona**. Las tarjetas informativas llevan borde y nada más.
- **Imagen:** recorte con contorno o trama; sin foto de banco. **Textura:** ninguna.
- **Movimiento:** al presionar, el botón se mueve 4 px y tapa su sombra, 80–120 ms. Es física, no adorno.

## 4. En cada medio

- **Interfaz:** botones, selectores y fichas; en tablas, solo líneas de 1 px y encabezado fuerte.
- **Lámina o documento:** un bloque con borde por lámina para la conclusión. Para dirección, baja a un color.
- **Cartel:** tipografía enorme recortada en bloques, dos colores.
- **Logotipo:** palabra pesada dentro de forma simple; quita la sombra para comprobar que aguanta.
- **Escena 3D:** sombreado plano, contorno por casco invertido de grosor constante en pantalla, sombra proyectada dura.

## 5. Cuándo sí y cuándo no

- **Sí:** herramientas creativas, educación, comunidades, prototipos, productos con voz.
- **No:** banca seria, salud, lujo, trámites delicados; tampoco pantallas densas de 8 horas.
- **Contraste:** negro sobre azul 7.03:1; **blanco sobre azul 2.98:1: no pasa ni para texto grande**; negro sobre rojo 6.42:1; negro sobre amarillo 13.70:1. Regla: texto siempre negro. El foco debe distinguirse del borde: anillo separado 2–3 px.

## 6. Lo que lo vuelve disfraz

- Amarillo, rosa y verde limón con borde en todo → un color de acción, uno de aviso.
- Sombra dura en cada tarjeta → solo en lo que se presiona.
- Estrellas, caritas y cintas corridas → contenido propio o vacío.
- Rotaciones de 2° al azar → alinea; gira solo lo que de verdad es una nota pegada.
- Llamarlo «honesto» y esconder precios o acciones → la franqueza es de contenido.

## 7. Tres obras o productos para mirar

- [Gumroad](https://gumroad.com/): el caso que NN/g cita como coherente con su público.
- [neobrutalism.dev](https://www.neobrutalism.dev/): componentes abiertos con medidas exactas.
- [Tony's Chocolonely](https://tonyschocolonely.com/): tipografía peculiar que refuerza la marca (citado por NN/g).

## 8. Prueba de 30 segundos

1. ¿Solo lo presionable tiene sombra?
2. ¿Hay 3 colores fuertes o menos?
3. ¿Todo el texto sobre color es negro y pasa 4.5:1?
4. ¿Se distingue el foco con teclado?
5. ¿Seguiría teniendo voz sin bordes?
