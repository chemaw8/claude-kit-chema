# Neumorfismo

## 1. En una frase

**Persigue** controles que parecen salir del mismo material del fondo; **rechaza** tanto lo plano como lo realista. **Es moda sin teoría,** y la percepción lo contradice: un control que es del color del fondo no se distingue.

## 2. La teoría, con sus palabras

- **De dónde sale.** NN/g lo describe como mezcla de la limpieza plana y lo tridimensional del esqueuomorfismo, respuesta a las señales débiles del plano ([NN/g, esqueuomorfismo](https://www.nngroup.com/articles/skeuomorphism/)).
- **El problema central.** «Poor contrasts in almost every design out there»; «it would almost be better to call it "ghost UI"» ([Axess Lab, neumorfismo](https://axesslab.com/neumorphism/)). NN/g coincide: «The low contrast does not offer sufficient visual weight», y nunca llegó a ser de uso general ([NN/g, esqueuomorfismo](https://www.nngroup.com/articles/skeuomorphism/)).
- **La norma que rompe.** La información visual necesaria para reconocer un control pide 3:1 ([W3C, WCAG 1.4.11](https://raw.githubusercontent.com/w3c/wcag/main/understanding/21/non-text-contrast.html)). Si el texto o icono interior ya lo identifica, el borde puede no ser obligatorio; en deslizadores, casillas y campos vacíos sí suele serlo.
- **Firmeza:** norma para el umbral; los números de abajo son cálculo mío.

## 3. Traducido a decisiones medibles

*Las medidas sin enlace son punto de partida mío, no norma del estilo. Origen del color: **medido** = muestreado de una foto de la obra (la luz y la cámara lo desvían); **guía** = publicado por su autor; **costumbre** = uso extendido; **propuesta** = elegido por mí.*
- **Receta típica:** fondo y pieza `#e0e0e0`, sombra `9px 9px 18px #bebebe` y luz `-9px -9px 18px #ffffff`.
- **Lo que mide:** sombra contra fondo 1.40:1; luz contra fondo 1.32:1. Ninguna llega a 3:1 y, además, van difuminadas.

| Color | Hex | OKLCH | Uso | Origen | Contra #e0e0e0 | Contra #23262b |
|---|---|---|---|---|---|---|
| Material | `#e0e0e0` | `oklch(90.7% 0.000 90)` | fondo y piezas, 80 % | costumbre | — | 11.49:1 |
| Tinta | `#23262b` | `oklch(26.8% 0.010 261)` | texto e iconos, 8 % | propuesta | 11.49:1 | — |
| Sombra | `#bebebe` | `oklch(80.2% 0.000 90)` | relieve, 5 % | costumbre | 1.40:1 | 8.16:1 |
| Luz | `#ffffff` | `oklch(100.0% 0.000 90)` | relieve, 4 % | costumbre | 1.32:1 | 15.17:1 |
| Borde rescate | `#767b84` | `oklch(58.2% 0.015 262)` | filo de control, 1 % | propuesta | 3.22:1 | 3.56:1 |
| Activo | `#1f5fbf` | `oklch(50.2% 0.164 259)` | encendido, 2 % | propuesta | 4.61:1 | 2.49:1 |

- **Versión usable:** mismo relieve **más** filo de 1 px de rescate 3.22:1, texto en tinta y estado activo con color sólido 4.61:1 e icono.
- **Retícula:** pocos controles grandes (56 px o más), separados 24–32 px para que quepa la sombra.
- **Tipografía:** Nunito Sans o Figtree (OFL), 600. **Forma:** radio 16–24. **Imagen y textura:** ninguna.
- **Espacio:** obligado por la sombra; por eso no sirve en densidad. **Movimiento:** hundirse al presionar, 120 ms.

## 4. En cada medio

- **Interfaz:** un reproductor, un termostato, una perilla; nunca formularios.
- **Lámina o documento:** no: en proyector desaparece.
- **Cartel:** relieve en papel real fotografiado, que sí tiene luz.
- **Logotipo:** como grabado en seco en impreso; en pantalla, versión plana.
- **Escena 3D:** donde sí tiene sentido: material único, piezas con bisel y luz rasante reales.

## 5. Cuándo sí y cuándo no

- **Sí:** piezas de exhibición, control único, objeto 3D.
- **No:** producto de uso diario, público mayor, exteriores, modo de alto contraste (las sombras se pierden).
- **Números:** tinta 11.49:1; activo 4.61:1.

## 6. Lo que lo vuelve disfraz

- Todo inflado, hasta las tarjetas → relieve solo en lo que se presiona.
- Iconos grises sin etiqueta → tinta y palabra.
- Encendido y apagado que solo cambian la sombra → color, icono y texto.
- Degradado lila de fondo → un material sobrio y creíble.

## 7. Tres obras o productos para mirar

- [neumorphism.io](https://neumorphism.io/): generador; mide lo que produce.
- [Análisis de Axess Lab](https://axesslab.com/neumorphism/): ejemplos vistos con filtro de baja visión.
- [Teenage Engineering OP-1](https://teenage.engineering/products/op-1): relieve de verdad, con color que distingue funciones.

## 8. Prueba de 30 segundos

1. ¿Cada control se ve con la pantalla al 30 % de brillo?
2. ¿Encendido y apagado se distinguen en una foto en grises?
3. ¿Hay filo o icono de 3:1?
4. ¿Perderías algo si fuera plano?
