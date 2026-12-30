---
name: kit-finanzas
license: MIT
description: 'Estándar Kit Chema para trabajo con dinero y números de negocio: cotizaciones, presupuestos, proyecciones, márgenes, costos, análisis financiero. Úsala al pedir "cotiza", "presupuesto para", "proyección de", "cuánto nos cuesta", "margen de". Obliga a recalcular toda cifra (nunca confiar en números de memoria o del prompt), declarar supuestos y presentar escenarios.'
---

# Finanzas y números de negocio: estándar Kit Chema

Playbook para trabajar con dinero: cotizaciones, presupuestos, proyecciones,
márgenes y costos. La regla que sostiene todo lo demás es que ninguna cifra se
confía a ojo: toda la que entra al entregable se recalcula aquí, nunca se copia
del prompt ni se recupera de memoria. Un número que suena razonable pero no
recomputaste es una adivinanza con formato de dato.

## Bien hecho significa

- Toda cifra está recalculada, no copiada ni recordada. Cada monto del entregable
  salió de una operación que hiciste en esta sesión, no de un número que traía el
  prompt ni de uno que "recuerdas" de otro trabajo. Los modelos de lenguaje
  inventan cifras que suenan bien; la única defensa es volver a computar cada una.
- Se verifican los pasos, no solo el resultado. Si el entregable muestra un
  desarrollo (A = B = C), cada igualdad escrita se comprueba con un programa, no
  solo la cifra final: un script que confirma el resultado no ve un paso
  intermedio mal transcrito, y el lector sí. Pasó: un desarrollo decía
  (5/8)(4) + (3/8)(2.25) = 233/64 (lo correcto es 107/32) con el resultado final
  bien, porque solo se había verificado el final. Antes de entregar, corre el
  revisor de kit-calculo con `--dinero`: `scripts/revisar_igualdades.py` dentro de
  la carpeta de esa skill (con `instalar.sh`, `~/.claude/skills/kit-calculo/`; como
  plugin, en la carpeta del plugin), `python3 <ruta>/revisar_igualdades.py --dinero <archivo>`:
  los montos de hasta 2 decimales cuentan como exactos y precio × cantidad
  cuadra al centavo. En pi, `verificar_cifras` lo hace (parámetro `dinero`) y el
  arnés lo corre solo.
- Una cifra que no cuadra gobierna el renglón; no se queda en una nota. Si un
  documento declara un total que dice salir de un cálculo (cantidad × precio,
  suma de partidas) y el cálculo no da, o el insumo prueba que parte de los datos
  no pertenece a lo que se calcula, eso decide el resultado. Si el propio insumo
  prueba cuál lectura vale, corrige antes de calcular y el resultado principal
  sale corregido, diciendo qué cambiaste y cuánto movió. Si no alcanza para
  saberlo, no escojas la cifra que te parece más defendible ni inventes otra con
  una hipótesis que el documento no dice (IVA incluido, un descuento): el renglón
  queda como discrepancia por aclarar, con las dos cifras y la diferencia a la
  vista. Las hipótesis van como posibles explicaciones, no como monto.
- Los supuestos están listados y son cuestionables. Precios, tasas, plazos y
  volúmenes que usaste aparecen escritos aparte, donde el lector puede verlos y
  discutirlos. Un supuesto que nadie puede señalar es un supuesto que nadie puede
  corregir.
- Las proyecciones traen escenarios. Nada que mire al futuro se entrega como un
  solo número: hay al menos un rango que refleja que el futuro no se conoce. Una
  cifra única para lo que aún no pasa finge una precisión que no existe.
- Los totales cuadran. Cada suma se verificó dos veces, idealmente por caminos
  distintos (por fila y por columna, o con una segunda fórmula), de modo que un
  error de dedo no llegue al entregable. Un total sin verificar es donde se
  esconden los errores más caros.

## Proceso

Este es el orden; el primer paso es el que más se salta y el que decide si el
resto sirve.

1. Listar supuestos primero. Antes de calcular nada, escribe los supuestos con su
   valor: precios unitarios, tasas (interés, impuestos, comisión), plazos y el
   tipo de cambio con su fecha. Si los números de entrada vienen de fuera (el
   Excel del cliente, una lista de precios, un estado financiero), revísalos
   antes de calcular: sin campos vacíos ni valores implausibles (costo en cero,
   margen negativo sin explicación): recalcular perfecto sobre entrada corrupta
   da resultado corrupto. Sin esta lista, el cálculo es una caja negra que
   nadie puede auditar ni actualizar.
2. Construir el cálculo con pasos visibles. Haz las operaciones en una tabla o un
   script que quede a la vista, no en aritmética mental. Cada monto debe poder
   rastrearse hasta la operación que lo produjo; un número sin su cálculo detrás
   no es verificable.
3. Escenarios para las proyecciones. Cuando el entregable mira al futuro, arma
   tres versiones —base, optimista y pesimista— cambiando los supuestos que más
   pesan. Así el lector ve el rango de resultados posibles y de qué dependen, no
   una sola apuesta disfrazada de certeza.
4. Verificación: recomputar los totales por otra vía. Antes de entregar, vuelve a
   sumar por un camino distinto al que usaste. Si las dos vías no dan lo mismo,
   hay un error: encuéntralo, no promedies. Si entregas Excel con fórmulas:
   - Recalcúlalo con `recalc.py` de la skill `xlsx`: exige `status: success` y
     revisa `not_computed` (sale con 0 aunque haya celdas con error). Si no está,
     ábrelo en LibreOffice o Excel; si no puedes, dilo.
   - Pon una celda de control que resuma los cuadres. En una copia, cambia el
     plazo, lleva un supuesto a un extremo creíble (los totales se mueven solos)
     y rompe una celda (la de control lo dice).
5. Presentar con formato consistente. Toda cifra sale con la misma moneda, los
   mismos decimales y separadores de miles. Mezclar formatos hace que el lector
   compare mal y desconfíe del resto.

## Checklist final

Antes de entregar, con los números y el cálculo delante:

- ¿Los supuestos están explícitos y listados aparte?
- ¿Los cálculos están a la vista y se pueden reejecutar? Si el entregable es
  una hoja de cálculo: ¿fórmulas vivas, no valores pegados, recalculada y
  forzada (plazo, supuesto extremo, celda rota en una copia)?
- ¿Los totales se verificaron dos veces, por caminos distintos?
- Si una cifra declarada no cuadra con su propio cálculo, ¿el resultado sale
  corregido cuando el insumo prueba cuál lectura vale y, si no alcanza, queda como
  discrepancia con las dos cifras y su diferencia, sin escoger una ni inventar otra?
- ¿Las proyecciones traen escenarios, no una sola cifra?
- ¿Están declaradas la moneda y la fecha del tipo de cambio?

## Errores típicos

- Supuestos enterrados en el texto. Meter el precio o la tasa en medio de un
  párrafo en vez de listarlos: el lector no los encuentra para discutirlos y el
  cálculo queda imposible de actualizar.
- Mezclar monedas o IVA sin decirlo. Sumar pesos con dólares, o montos con IVA
  incluido junto a otros sin IVA, sin declararlo: el total resultante no
  significa nada.
