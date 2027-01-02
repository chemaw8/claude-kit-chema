# Bento (retícula de cajas)

## 1. En una frase

**Persigue** mostrar varias facetas de algo en una sola vista, con jerarquía por tamaño; **rechaza** la lista larga y pareja. **No tiene teoría propia:** es una disposición de moda sostenida por principios de agrupación.

## 2. La teoría, con sus palabras

- **Región común.** «Elements tend to be perceived into groups if they are sharing an area with a clearly defined boundary» ([Laws of UX, región común](https://lawsofux.com/law-of-common-region/)): por eso cada caja se lee como unidad.
- **Proximidad.** Lo cercano se percibe relacionado ([Laws of UX, proximidad](https://lawsofux.com/law-of-proximity/)): la separación entre cajas debe superar la de adentro.
- **Aislamiento.** Lo distinto se recuerda más ([Laws of UX, Von Restorff](https://lawsofux.com/von-restorff-effect/)): una caja diferente, no cinco.
- **Lo que lo contradice:** si todas son contenedor, ninguna agrupa; y no hay orden de lectura claro. No encontré un estudio que pruebe que mejora comprensión o ventas.
- **Firmeza:** principios de percepción conocidos; su aplicación al bento es inferencia mía.

## 3. Traducido a decisiones medibles

*Las medidas sin enlace son punto de partida mío, no norma del estilo. Origen del color: **medido** = muestreado de una foto de la obra (la luz y la cámara lo desvían); **guía** = publicado por su autor; **costumbre** = uso extendido; **propuesta** = elegido por mí.*
- **Retícula:** 12 columnas, filas de alto fijo; 4 a 7 cajas. Una grande (40–50 % del área), dos medianas, el resto chicas. Separación 16 px, interior 24–32 px.
- **Orden:** el del código debe coincidir con el visual (arriba-izquierda primero); en móvil, una columna por importancia.
- **Tipografía:** Geist o Figtree (OFL). Cifra o frase de 28–56 px; apoyo de 15–16 px, máximo 12 palabras.

| Color | Hex | OKLCH | Uso | Origen | Contra #f4f4f2 | Contra #17191c |
|---|---|---|---|---|---|---|
| Fondo | `#f4f4f2` | `oklch(96.7% 0.003 106)` | 30 % | propuesta | — | 15.99:1 |
| Caja | `#ffffff` | `oklch(100.0% 0.000 90)` | 50 % | propuesta | 1.10:1 | 17.61:1 |
| Tinta | `#17191c` | `oklch(21.3% 0.007 258)` | texto, 10 % | propuesta | 15.99:1 | — |
| Gris texto | `#5d636b` | `oklch(49.7% 0.015 256)` | apoyo, 3 % | propuesta | 5.50:1 | 2.90:1 |
| Caja distinta | `#1e4d3a` | `oklch(38.2% 0.061 164)` | la principal, 6 % | propuesta | 8.75:1 | 1.82:1 |
| Señal | `#e8b04a` | `oklch(79.1% 0.134 79)` | dato destacado en la caja oscura, 1 % | propuesta | 1.77:1 | 9.00:1 |

- **Forma:** radio 16–20 igual en todas; el interior, radio menos relleno. **Sombra:** ninguna; basta la diferencia de tono **o** un filo.
- **Imagen:** cada caja muestra algo que su texto no dice. **Textura:** ninguna.
- **Movimiento:** solo la caja que demuestra algo, en bucle pausable.

## 4. En cada medio

- **Interfaz:** resumen de producto, inicio de un tablero con 4–7 indicadores de distinto peso.
- **Lámina o documento:** buen cierre: «lo logrado» con una caja principal. Una por presentación.
- **Cartel:** feria o ficha de producto; la caja principal a 3 veces las demás.
- **Logotipo:** no aplica.
- **Escena 3D:** estante o charola con compartimentos reales; útil para inventario en un juego.

## 5. Cuándo sí y cuándo no

- **Sí:** facetas independientes que no piden orden.
- **No:** argumento paso a paso, comparación (usa tabla), textos largos, listas que crecen.
- **Contraste:** apoyo 6.06:1; blanco sobre caja principal 9.64:1; señal sobre ella 4.93:1. Caja contra fondo 1.10:1: casi nada; si el límite importa, pon filo.

## 6. Lo que lo vuelve disfraz

- Todas del mismo tamaño → es una cuadrícula; decide cuál manda.
- Icono, título y frase en cada una → muestra el producto o el dato.
- Cajas de relleno para cerrar el rectángulo → deja el hueco o une dos.
- «10x», «99.9 %» sin fuente → cifra real con periodo.

## 7. Tres obras o productos para mirar

- [MacBook Pro, Apple](https://www.apple.com/macbook-pro/): resúmenes de producto en mosaico.
- [bentogrids.com](https://bentogrids.com/): colección para ver lo repetido que está.
- [Windows Phone 7](https://en.wikipedia.org/wiki/Windows_Phone_7): antecedente con información viva en cada módulo.

## 8. Prueba de 30 segundos

1. ¿Se ve cuál caja importa más?
2. ¿Cada caja se entiende sola?
3. ¿Podrías cambiar el orden sin dañar el mensaje?
4. ¿Son 7 o menos?
