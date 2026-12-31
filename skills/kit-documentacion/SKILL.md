---
name: kit-documentacion
license: MIT
description: 'Estándar Kit Chema para documentar un proyecto o repositorio: README, arquitectura, referencia de comandos o API, cómo se reproduce un análisis, guía de instalación, y para revisar si lo escrito sigue siendo cierto. Úsala al pedir "documenta este proyecto", "hazle un README", "está mal documentado", "que otro lo pueda usar o heredar", "revisa la documentación", y al entregar un proyecto que alguien más va a correr. Trae un programa que encuentra enlaces, rutas y órdenes que ya no existen. Cuándo no: documentar un proceso o procedimiento del negocio, correo, minuta, memo o comunicado → kit-redaccion; informe, one-pager o brief → kit-entregables; láminas → kit-presentaciones; comentarios dentro del código → kit-codigo.'
---

# Documentar un proyecto: estándar Kit Chema

La documentación es buena si alguien que llega sin ti **logra lo que venía a hacer**. No por larga, ni por completa. Lo
que más la arruina es que diga algo que ya no es cierto, así que aquí se **corre antes de escribir** y se mide después.

## 1. Mide lo que hay

```bash
python3 scripts/docs.py revisar .            # --json para trabajarlo; --explica dice cómo puntúa
```

**FALLA** es algo falso o roto: enlace, ruta u orden que no existe, README que no dice qué es. Se corrige siempre.
**Aviso** es costumbre: arréglalo o déjalo a propósito. **Mirar** lo decide una persona. Un 100 quiere decir que no encontró
nada falso, no que la documentación esté bien; al final dice cuántas órdenes revisó y cuántas no supo comprobar.

## 2. Averigua antes de escribir

- Quién llega y a qué: usarlo, heredarlo, cambiarlo o confiar en su resultado. Si son dos personas, son dos documentos.
- Las órdenes de verdad salen del manifiesto, de CI y de los guiones, no de la memoria. **Córrelas** en una copia limpia y pega
  la salida real. Lo que no corriste se escribe como «sin probar».
- **Una copia no es una jaula:** lo que corras llega a tu red y a tus archivos. Lee cada orden antes, corre solo repos en los que confías, y
  pide permiso para lo que mande, publique, cobre o borre.
- Lo que ya está escrito en otro lado se enlaza. Cada dato vive en un solo lugar; lo que el código o un programa pueden decir, no
  se copia (versiones, árbol de carpetas, lista de funciones).

## 3. Escribe lo mínimo que alcanza

| Documento | Cuándo | Qué contesta, y hasta dónde |
|---|---|---|
| `README.md` | siempre | qué es y para quién en el primer párrafo; de cero al primer resultado, con su salida; cómo se prueba; dónde está lo demás. Una pantalla o dos |
| `docs/ARQUITECTURA.md` | varias piezas que se hablan | un diagrama de hasta 12 cajas y las decisiones que explican la forma. No el inventario |
| `docs/REFERENCIA.md` | hay órdenes, opciones o API | tabla completa: opción, qué hace, valor por omisión, ejemplo |
| `docs/ANALISIS.md` | el producto es una conclusión | pregunta, fuentes con fecha de corte, definiciones, supuestos, cómo se vuelve a correr, hallazgos con su prueba, límites |
| Ficha (`CLAUDE.md` o `AGENTS.md`) | trabajan agentes | solo lo que no se deduce: órdenes raras, límites y su porqué, lo prohibido. Se paga en cada conversación: hasta 40 líneas |
| `CONTINUAR.md`, `DECISIONES.md`, `specs/` | según `kit-codigo` | esta skill no los cambia |

Parte de `plantillas/`, que traen un ejemplo lleno. Una presentación o un guion de un solo uso no necesitan más que el README.

- **Primero lo que se copia.** La primera orden, a la vista. El porqué, después.
- **Dos lectores, dos ritmos.** Quien llega lee en orden; quien vuelve busca en una tabla. No los mezcles en el mismo texto.
- **Cada orden dice qué debe salir** y, si suele fallar, el mensaje exacto y el arreglo.
- **Palabras de quien lo usa.** Un término propio se explica con un ejemplo la primera vez. Fechas absolutas.
- **Un dibujo solo si ahorra un párrafo**, con una frase abajo que diga qué enseña.
- **Nada privado** en un repo que otros ven: ni clientes, ni cifras, ni rutas de tu máquina.

Marca lo que deba seguir corriendo con `<!-- docs:correr -->` arriba de su bloque; si el bloque que sigue trae la salida, también se
compara. `docs.py revisar . --correr` lo ejecuta en una copia temporal. Marca solo órdenes locales, cortas y sin efectos fuera; en un repo
ajeno, lee los bloques marcados antes de usar `--correr`.

## 4. Compruébalo con alguien que no estuvo

Lanza un agente **sin contexto** (`lector-fresco`) sobre una copia limpia, con cinco preguntas que un recién llegado haría y sus
respuestas guardadas aparte: qué es, cómo se corre, cómo sé que quedó, dónde se configura, qué hago si falla. Solo puede usar los
documentos. Cada vez que tenga que leer el código o adivinar, el defecto es del documento. Corrige y repite una vez.

## 5. Entrega

Di qué puede hacer ahora quien llega, el puntaje antes y después, qué órdenes corriste, qué contestó el lector y qué quedó sin
probar. Que un agente lo entienda no garantiza que una persona también: si lo van a heredar, pídele a una que lo intente.

**Experimental** (2026-12-31): se comprobó que lo que el programa marca como falso lo es; no, que un proyecto quede mejor documentado.
