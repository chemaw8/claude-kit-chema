# Spec NNN: <nombre de la feature>

## Contexto
<!-- Qué duele hoy y a quién. 2-4 frases. Si no puedes decir quién sufre el
     problema, la feature no está justificada todavía. -->

## Usuarios
<!-- Quién la usa. una persona concreta cuenta; "el equipo" exige decir cuál. -->

## Requisitos funcionales
<!-- Numerados y VERIFICABLES: una comprobación concreta debe poder decidir si
     se cumple. "El sistema es rápido" no es RF; "responde en <2s con la BD de
     90 tablas" sí. Para condiciones, la forma CUANDO X, DEBE Y ayuda, pero es
     opcional (el estándar no obliga EARS). -->

- **RF-1** ...
- **RF-2** ...

## Casos límite
<!-- Entradas vacías, duplicados, datos corruptos, concurrencia. Los que
     descubras después de implementar costaban 10x menos aquí. -->

## Lo que nunca debe pasar
<!-- Solo si no se puede deshacer, o corre sola y escribe fuera de su carpeta.
     Si no, borra esta sección. De 2 a 5 daños, el peor primero:
     qué no puede salir, perderse ni cobrarse, y qué no puede decir en falso.
     Es la lista que recibe quien ataque la entrega. -->

## Fuera de alcance
<!-- Tan importante como lo de adentro: qué NO hace esta feature, para que
     nadie (ni un agente) lo agregue de contrabando. -->

## Criterios de finalización
<!-- Cada criterio lleva comando + condición de éxito verificable, no un total
     fijo de pruebas. Para una suite: ejecución completa del alcance previsto,
     código de salida 0 y sin fallos ni errores. Conteos solo como evidencia
     con fecha YYYY-MM-DD, nunca como criterio. -->

## Dudas abiertas
<!-- Lo que no se pudo cerrar. Una duda abierta escrita vale más que un
     supuesto silencioso. -->
