# Piloto de `kit-estudio` — guía rigurosa de credibilidad de Bühlmann (2026-11-26)

## Qué se hizo
Una guía de 5 páginas con el estándar de la skill (mapa de dependencias, dos lemas, teorema de Bühlmann con demostración
completa y cada paso justificado, credibilidad exacta Poisson–Gamma, Bühlmann–Straub, cuatro «Predice», un «Explícalo
tú», práctica intercalada de 5 ejercicios, tarjetas y apéndices de respuestas), sobre el material real de un curso
universitario de estadística actuarial, con la notación de sus notas.

## Rieles
- `verificar_pasos.py`: 15 derivaciones, **21 pasos simbólicos probados por sympy, 0 MAL, 0 sin decidir** (tras el council,
  sin aceptar evaluaciones al azar como prueba) (desarrollo del error cuadrático,
  condiciones de primer orden con `diff`, despeje con `solve`, segunda derivada, credibilidad exacta, posterior por
  proporcionalidad, varianza del promedio ponderado, cifras del ejemplo en fracciones exactas).
- Prueba de que detecta errores: con la errata histórica (233/64 en lugar de 107/32) reinyectada en el paso de `a`,
  `total_mal` = 1.
- Script de comprobación del curso: 11 comprobaciones, entre ellas el Teorema por simulación (400,000 asegurados: pendiente
  de mínimos cuadrados 0.7130 contra Z = 0.7143).
- `revisar_igualdades.py` (kit-calculo) sobre el `.tex`: 3 igualdades numéricas, 0 mal. Que solo haya 3 es lo esperado:
  la guía es casi toda simbólica, que es justo lo que el revisor numérico no cubre. En el acervo de 372 notas de estudio,
  ese revisor reportó 6,040 igualdades «saltadas» (con letras): el hueco que llena `verificar_pasos.py`.
- Render: `pdflatex` sin errores; 5 páginas revisadas a la vista.

## Qué no prueba
- Que se aprenda más con la guía que sin ella. El criterio de retiro mide uso y falsos OK, no aprendizaje; el aprendizaje
  lo mide el A/B pendiente (DECISIONES 2026-11-26).
- Lo no verificado por programa se declara en la propia guía (desigualdades de un ejercicio; Bühlmann–Straub para n años,
  verificado para dos).

## Council del PR #125 (2026-11-26)
Anthropic y OpenAI «con cambios», Kimi «rechazada». Encontraron falsos OK reales en el verificador (la evaluación en 12
puntos aceptaba `Max(0, x-14) = 0`; `a·x ∝ x` con `a` real; variable de «∝» ausente). Corregido: solo cuenta como OK lo
que sympy prueba; las muestras solo refutan; seis casos de falso OK como regresión. Citas ajustadas a lo que dicen los
resúmenes. Pendiente para salir de experimental: A/B de aprendizaje (Kimi y OpenAI).
