# kit-documentacion: cómo se midió (2027-01-01)

**En corto:** escribir un README con esta skill no gana a pedirlo sin ella, así que la parte que escribe se retiró. Queda un revisor que no usa modelos y dice qué dejó de ser cierto.

## Qué se corrió

- **Proyectos:** 20, sorteados (`random.Random(20270101)`) entre 39 cuyo README se había escrito y contrastado con sus archivos el día anterior. Se trabajó en copias, sin archivos de llaves; ningún proyecto cambió.
- **Cuatro versiones del README de cada uno:** la de hoy; **A**, que lo escribe de nuevo y lo contrasta con archivos y decisiones; **B**, que además examina a un lector sin contexto y arregla lo que no pudo contestar; y la
  **genérica**, «revisa y mejora este README», con el mismo contraste.
- **Examen:** 24 hechos por proyecto, sacados de sus archivos, que cambian una acción de quien lo hereda. Doce solo los ve B, para corregir; con los otros doce se mide. Un lector que solo tiene los documentos contesta dos veces por versión.
- **Modelos:** solo Claude, porque los proyectos son privados. Opus 5.6 escribe, Sonnet 5.6 lee el examen, y Fable 5.2 saca los hechos, contrasta y califica sin saber qué versión es cuál.
- **Piloto:** los dos primeros proyectos se repitieron una vez, tras corregir cómo se extraen los hechos. El protocolo lo preveía.
- **Regla, escrita antes:** se adopta la que gane a la genérica por 7 puntos o más en promedio y en 15 de los 20, sin contradicciones nuevas y sin crecer más de 10 %.

## Resultado

| | Hoy | A: escribir y contrastar | B: además, examen | Genérica |
|---|---|---|---|---|
| **Aciertos del lector, de 100** | **68.0** | **68.1** | **66.3** | **68.2** |
| Solo con el README, sin los demás documentos | 35.3 | 39.5 | 36.1 | 37.5 |
| Respuestas que contradicen los archivos | 2 | 3 | 1 | 2 |
| Cuánto crece, en letras | | +4 % | +21 % | +10 % |
| Hacer uno: USD nominales y minutos | | 1.60 y 1.7 | 2.61 y 3.6 | 1.63 y 1.7 |

| Contra la genérica | Diferencia (intervalo de 95 %) | Gana, empata, pierde |
|---|---|---|
| A | −0.1 (−3.9 a +3.8) | 4, 14, 2 |
| B | −1.9 (−5.7 a +2.0) | 6, 8, 6 |

Ninguna cumple la regla, y el intervalo descarta los 7 puntos. Tampoco mejoran el README que ya estaba: contra el de hoy, A queda en +0.1 (−3.1 a +3.4) y B en −1.7 (−5.3 a +1.8).

Es la segunda medición que lo dice. La del 31 de diciembre, con seis proyectos y otra versión de la skill, empató 73 a 73.

## Qué cambiaba en un README

- **Una app de escritorio (A, 42 antes y después).** Puso arriba qué abrir primero, juntó en «Trampas» advertencias que estaban regadas y quitó una carpeta de animaciones. Se lee mejor, pero el lector contesta lo mismo.
- **Una presentación para un cliente (A, de 42 a 58).** Pasó «no la envíes sin completar esta lista» del final al renglón donde dice qué archivo abrir, y aclaró en qué lámina falta el contacto. Es de las pocas que mejoran.
- **Una herramienta de terminal (B, 83 antes y después).** Agregó cuatro razones de diseño que el examen había echado de menos. Todas ciertas; el segundo examen preguntó otras cosas y quedó igual, con un README más largo.

## Qué quedó en la skill

- **Se quitó** todo lo que escribe, examina y aplica: de 528 renglones a unos 140, sin llamadas a modelos.
- **Quedó `revisar`:** enlaces y archivos que no existen, y qué se agregó a decisiones y pendientes después del README.
- **En proyectos reales, la primera versión hacía ruido:** dio 16 avisos en cuatro proyectos y los 16 eran falsos, porque un README también nombra lo de otro repositorio o lo que se genera al correr algo. Ahora solo marca lo que estaría en
  una carpeta que sí existe. En doce proyectos ya no da avisos falsos, y señaló dos README que se quedaron atrás: uno tiene 3,327 renglones de decisiones posteriores.

## Límites

- **Se partió de README buenos.** Escribir uno donde no hay sí sirve: en 40 proyectos, un examen parecido pasó de 59 a 73 de 100 el día anterior. Lo que no aporta es más maquinaria encima.
- Un solo proveedor escribe, pregunta, lee y califica. Falta ver a una persona nueva haciendo una tarea.
- Con doce preguntas por proyecto no se puede decir si uno en particular mejoró; se concluye por los veinte.
- El revisor no halló ningún archivo faltante de verdad en esos doce proyectos. Su utilidad para eso está por verse; lo que ya sirvió es avisar qué README se quedó atrás.
- El experimento completo costó 185 USD nominales. Las copias y las respuestas se quedan fuera del repositorio porque son de proyectos privados.
