# kit-estudio — diseño (fases 1 y 2)

Fecha: 2026-11-26. Fuentes: dos videos que pasó el dueño ("Este es mi sistema para aprender con IA", youtu.be/nfTDljFG2g0,
el principal; "How I use AI to learn engineering", youtu.be/GPM5MgFEkpk, filtrar el 80/20 y buenos recursos),
Dunlosky et al. 2013 (PSPI, doi 10.1177/1529100612453266), Yeo y Fazio 2019 (J. Educ. Psych., doi 10.1037/edu0000268),
Bastani et al. 2025 (PNAS, doi 10.1073/pnas.2422633122). Resúmenes verificados contra OpenAlex el 2026-11-26.

## Principio
Maximizar comprensión por unidad de esfuerzo **sin saltarse el esfuerzo**: el riesgo de aprender con IA es la ilusión de
aprendizaje (video principal; Bastani: −17 % sin el chatbot tras usarlo como muleta, mitigado con un tutor con candados).

## Fase 1 — modo Guía (HECHA 2026-11-26)
Texto matemático (mapa de dependencias, definición → teorema → demostración con cada paso justificado) + actividad
obligatoria (predice, ejemplo a medias, práctica intercalada, explícalo tú, tarjetas) + rieles (verificar_pasos.py con
sympy, revisar_igualdades.py, script de resultados, render). Piloto: docs/pruebas/piloto-kit-estudio.md.

## Fase 2 — modo Tutor (PENDIENTE)
Del video principal, adaptado a pi/Claude Code y Obsidian:
1. **Sondeo**: preguntas rápidas (opción múltiple + campo de razonamiento libre + confianza 0–100 %) que hacen búsqueda
   binaria del límite de lo que el estudiante sabe sobre las dependencias del tema. Lo que importa es el razonamiento, no
   la respuesta: dos respuestas iguales pueden venir de modelos mentales distintos.
2. **Plan**: árbol mínimo de dependencias desde lo que ya es «obviamente cierto» para él hasta el objetivo; se muestra y
   se acepta.
3. **Enseñar paso a paso**: por cada paso, (a) el estudiante predice el siguiente movimiento, (b) el agente explica un
   solo paso de razonamiento, (c) pregunta de comprobación. Nunca bloques largos: el objetivo es recibir su pensamiento
   de forma continua. Subagentes: investigador para verificar hechos, lector de PDF de las notas del curso, figuras.
   Cada paso matemático pasa por verificar_pasos.py ANTES de enseñarlo.
4. **Registro**: al cerrar, se extraen proposiciones y cadenas de razonamiento («A y B ⇒ C») a notas de Obsidian
   enlazadas (grafo), con la sesión de origen.
5. **Práctica adaptativa**: problemas sobre las proposiciones elegidas; la dificultad se ajusta por cuántas ideas combina
   y qué tan familiares son las pistas; ante bloqueo, la pista mínima, nunca la solución. Meta: recordar con esfuerzo.
6. **Medición antes de adoptar**: el dueño estudia un tema con Guía y otro con Tutor; examen de 5 problemas nuevos a la
   semana, sin IA. Se adopta el Tutor si no rinde peor y el dueño lo prefiere.

Fuera de alcance: app propia (el video la tiene); aquí se usa la conversación de pi + archivos en el vault de estudios.
