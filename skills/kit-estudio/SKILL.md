---
name: kit-estudio
license: MIT
description: 'Estándar Kit Chema para estudiar y aprender a fondo un tema matemático o estadístico (bayesiana, frecuentista, actuaría, cálculo): guías rigurosas estilo paper en LaTeX con definiciones, teoremas y demostraciones sin saltos, cada paso verificado con álgebra simbólica, y actividad que obliga a recordar. Úsala al pedir "quiero aprender", "guía de estudio de", "explícame a fondo", "prepárame para el examen de". Cuándo no: solo resolver o revisar una cuenta → kit-calculo; dinero del negocio → kit-finanzas.'
---

# Estudiar a fondo: estándar Kit Chema

> Experimental desde 2026-11-26 (fase 1: modo Guía). El modo Tutor (sesión socrática) llega en la fase 2.

Esta skill produce material para **aprender**, no para leer. La diferencia importa: un estudio de campo con casi mil
estudiantes encontró que usar un chatbot sin restricciones como muleta subía la nota mientras se tenía y la bajaba 17 %
después, sin él; un tutor que no daba la respuesta evitó el daño (Bastani et al., PNAS 2025). Y la revisión clásica de
técnicas de estudio da utilidad **baja** a releer y subrayar, y **alta** a autoevaluarse y a repartir la práctica en el
tiempo (Dunlosky et al., 2013). Una guía impecable que solo se lee produce ilusión de aprender. Por eso cada guía
lleva actividad obligatoria, y por eso cada paso se verifica: quien aprende confía en el texto y copia sus errores.

## El estándar de una guía

Estructura de texto matemático, en este orden:

1. **Mapa de dependencias** (al inicio): qué hay que saber antes y qué conceptos llevan a cuáles, como diagrama.
   El orden de las secciones sigue el mapa: nada se usa antes de definirse.
2. **Motivación** de una o dos frases por sección: qué problema resuelve.
3. **Definición** → **Proposición/Teorema** → **Demostración** → **Interpretación** → **Ejemplo resuelto**.
   Con entornos LaTeX (`definition`, `theorem`, `proof`) en el PDF y callouts en Obsidian.
4. **Demostraciones sin saltos.** Cada igualdad lleva su justificación a la derecha («linealidad de la esperanza»,
   «núcleo Gamma(α+s, β+n)», «independencia condicional dada θ», «sustitución u = βθ»). Si un paso usa un resultado
   previo, se cita por número. Lo que se omite por estándar (p. ej. convergencia dominada) se dice explícitamente.
5. **Supuestos a la vista.** Cada teorema declara sus hipótesis; cada ejemplo, la parametrización (Gamma por tasa o
   por escala) y de dónde sale cada número.
6. **Bayesiano y frecuentista lado a lado** cuando el tema lo permite (estimador, intervalo, interpretación).

## Lo que la hace aprendible (obligatorio, no opcional)

- **Predice antes de leer.** Antes de cada paso clave de una demostración, una pregunta «¿cuál es el siguiente paso y
  por qué?» con la respuesta plegada (`[!pregunta]-` en Obsidian, caja plegable o al reverso en el PDF).
- **Ejemplo resuelto → ejemplo a medias → ejercicio.** El primero completo; el segundo con huecos que completas; luego
  uno solo. Para procedimientos nuevos los ejemplos resueltos rinden más; para retenerlos a una semana, practicar
  recordando con problemas distintos rinde igual o más (Yeo y Fazio, 2019): la guía trae los dos.
- **Práctica intercalada** al final: ejercicios mezclados de varias secciones, sin decir de cuál son, para que el
  reconocer qué herramienta usar sea parte del ejercicio.
- **Explícalo tú**: al cierre de cada teorema, una línea que pide reconstruir la idea de la demostración sin ver.
- **Tarjetas** para repaso espaciado (formato del plugin Spaced Repetition de Obsidian): definiciones, enunciados,
  condiciones de cada teorema y los errores típicos. Nunca tarjetas de «copia la fórmula» sin su condición.
- **Script que mecaniza** cada procedimiento (Python o R): calcula el ejemplo, permite cambiar los datos y sirve para
  autocomprobar los ejercicios. Se entrega junto a la guía.

## Rieles de corrección (nada se entrega sin pasarlos)

1. **Pasos simbólicos:** cada demostración y derivación se escribe también como cadena de pasos en un JSON y se
   comprueba con `scripts/verificar_pasos.py` (sympy: cada paso igual al anterior, o proporcional en la variable para
   posteriores «∝»). Correr con `uv run --with sympy python <carpeta de esta skill>/scripts/verificar_pasos.py pasos.json`
   (con `instalar.sh`, `~/.claude/skills/kit-estudio/`). `total_mal` = 0; lo `NO_DECIDIDO` se revisa a mano o se
   reformula, y si queda, se declara en la guía como «paso no verificado por programa».
2. **Pasos numéricos:** `revisar_igualdades.py` de kit-calculo sobre el `.md`/`.tex` final: `total_mal` = 0.
3. **Resultados:** un script de comprobación por guía (`assert` contra cada cifra escrita) y, si hay simulación, la
   comparación contra la fórmula cerrada.
4. **Render:** compilar el LaTeX (`pdflatex`, dos pasadas) y mirar cada página; en Obsidian, que todo el LaTeX
   renderice con MathJax.
5. **Fuentes:** definiciones y teoremas del temario se contrastan contra las notas del curso (con página); si la guía
   se aparta de la notación del curso, lo dice.

## Flujo

1. Pide (o encuentra en la carpeta) temario, notas del curso y exámenes pasados; ahí se decide el 20 % que más pesa.
2. Mapa de dependencias y plan de secciones; si el tema es largo, confirma el alcance antes de escribir.
3. Escribe cada sección con el estándar; a la vez, su JSON de pasos y su script.
4. Corre los rieles 1–5 y corrige hasta cero.
5. Entrega: `.md` para Obsidian, `.pdf` estilo artículo, `codigo/` con pasos y scripts, tarjetas. Dice qué quedó sin
   verificar y qué conviene estudiar primero.

## Errores que cuestan

- Una guía brillante sin preguntas: se lee de corrido y no se aprende.
- «Es fácil ver que…», «análogamente…»: son saltos. Se escriben.
- Verificar el resultado y no los pasos (la errata 233/64 que originó kit-calculo).
- Teorema sin hipótesis, o ejemplo que las viola sin decirlo.
- Mezclar parametrizaciones entre la fórmula, el ejemplo y el script.
- Dar la respuesta del ejercicio sin plegar.

## Antes de entregar

- [ ] Mapa de dependencias y orden coherente con él.
- [ ] Cada paso de demostración justificado; `verificar_pasos.py` con `total_mal` = 0 y lo no decidido declarado.
- [ ] `revisar_igualdades.py` con `total_mal` = 0.
- [ ] Preguntas «predice» plegadas, ejemplo a medias, práctica intercalada, «explícalo tú» y tarjetas.
- [ ] Script del procedimiento corrido; PDF y Obsidian revisados visualmente.
