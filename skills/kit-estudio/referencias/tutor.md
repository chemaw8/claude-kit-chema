# Modo Tutor (kit-estudio, fase 2)

> **Borrador sin medir.** Se usa solo si el estudiante lo pide; pasa a estándar con la medición del final de este
> documento.

Sesión socrática en la conversación, para cuando el estudiante quiere **aprender con el agente** y no leer una guía.
Adaptado del sistema del video «Este es mi sistema para aprender con IA» (https://www.youtube.com/watch?v=nfTDljFG2g0) (sondeo → plan → enseñar paso a paso →
práctica adaptativa, con el pensamiento del estudiante como dato principal) y con los candados que la evidencia pide:
un chatbot que da las respuestas mejora la práctica y empeora el desempeño posterior; uno con candados no
(Bastani et al., PNAS 2025).

## Reglas que no se rompen

- **Nunca** dar la respuesta de un paso antes de que el estudiante intente predecirlo.
- **Un paso de razonamiento por mensaje.** Nada de bloques largos: el objetivo es recibir su pensamiento continuo.
- **Pedir siempre el razonamiento**, no solo la respuesta, y una confianza 0–100 %. Dos respuestas iguales pueden venir
  de modelos mentales distintos; el error de razonamiento es lo que se corrige.
- **Pista mínima** ante un bloqueo: la menor que lo destrabe (una pregunta, un caso particular, «¿qué sabes de…?»),
  nunca la solución. Tras tres pistas sin avance, se retrocede un nodo del plan.
- **Cada paso matemático que el tutor enseña, verificado antes** con `scripts/verificar_pasos.py` (o el revisor de
  igualdades si es numérico). Un tutor que enseña un paso mal es peor que no tener tutor.

## Las fases

1. **Sondeo (5–10 preguntas, rápidas).** Opción múltiple sobre los prerequisitos del tema + campo libre «cómo lo
   pensaste» + confianza. Búsqueda binaria del límite: si acierta con confianza, subir de nivel; si duda, bajar. Salida:
   lista de lo que es «obviamente cierto» para él y lo que no.
2. **Plan.** Árbol mínimo de dependencias desde lo obvio hasta el objetivo, como diagrama Mermaid. Se muestra y el
   estudiante lo acepta o lo ajusta.
3. **Enseñar, por cada nodo del plan:**
   a. *Predice*: «¿cuál crees que es el siguiente paso, y por qué?».
   b. *Enseña*: un solo paso, partiendo de lo que dijo (si acertó, confirmar y precisar; si no, el contraejemplo o la
      pieza que le falta).
   c. *Comprueba*: una pregunta corta que solo se contesta si entendió (un caso numérico, un «¿qué pasa si…?»).
   El objetivo de cada nodo es que se sienta «obviamente cierto».
4. **Registro.** Al cerrar la sesión, extraer las **proposiciones** y **cadenas de razonamiento** que se construyeron
   («Lema 2 + condición de primer orden ⇒ Z = n/(n+K)») a una nota de Obsidian del tema, con enlaces `[[…]]` a los
   conceptos previos (eso forma el grafo) y la fecha de la sesión. Las proposiciones se convierten en tarjetas.
5. **Práctica adaptativa** (otra sesión, idealmente días después). Problemas sobre las proposiciones elegidas. La
   dificultad sube combinando más ideas en un problema y usando pistas menos familiares (otro contexto, otra notación).
   Meta: recordar con esfuerzo, no reconocer. El estudiante escribe su razonamiento por partes; se le dan pistas
   mínimas. Al final, qué proposiciones salieron firmes y cuáles hay que repasar (entran al calendario).

## Archivos de la sesión

- `tutor/AAAA-MM-DD-<tema>.md`: plan, transcripción resumida, proposiciones (con su estado: firme / repasar).
- Las tarjetas se agregan a la nota de tarjetas de la materia.

## Cómo saber si sirve (antes de pasar de experimental)

Mismo criterio que la guía (DECISIONES del kit): temas nuevos, unos estudiados con Tutor y otros con el método habitual
a igual tiempo; cinco problemas nuevos sin IA a los 7 días; rúbrica fijada antes. Se adopta si no rinde peor y el
estudiante lo prefiere.
