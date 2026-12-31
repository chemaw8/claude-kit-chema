<!-- Plantilla: sustituye las lecturas ficticias de Pluvia por evidencia reproducible y quita este comentario. -->
# ¿Cayeron al menos 6 mm en los dos primeros días de abril?

Sí. El pluviómetro registró **7 mm**, uno más que la meta de la práctica.

## Fuente y definiciones

Registro simulado del huerto, corte 2026-04-02. Cada fecha identifica las 24 horas
que terminan a las 08:00 locales. El acumulado es la suma de ambas lecturas.

| Fecha | Lluvia (mm) |
|---|---:|
| 2026-04-01 | 2 |
| 2026-04-02 | 5 |

## Supuestos y reproducción

Se supone que se vació el recipiente tras cada lectura. Se requieren dos fechas
distintas sin faltantes; un día ausente no equivale a cero. Ejecuta las tres
[órdenes de inicio](../README.md#cómo-correr) con Python 3.11.

## Prueba y límites

El validador acepta dos días. La suma manual, 2 + 5 = 7 mm, coincide con la
salida del programa. Un solo punto de medición no permite inferir cuánta agua
recibió cada planta ni decidir si conviene suspender el riego.
