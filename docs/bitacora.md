# Bitácora

Historia del proyecto. Se lee al retomar tras un hueco
largo o cuando CONTINUAR.md no basta. Append-only: no se edita.

## 2026-08-27 — rotado desde CONTINUAR.md

Actualizado: 2026-08-22
## SIGUIENTE PASO (leer esto primero)
Hay **tres ramas sin mergear** esperando decisión de José. Ninguna se subió ni
tiene PR abierto todavía.
| Rama | Qué trae | Qué necesita |
|---|---|---|
| `v1.11-mecanismo` | 3 subagentes + regla de presupuesto de contexto + puerta de delegación | **council** (toca el núcleo) |
| `spec-fichas-de-proyecto` | diseño de fichas de proyecto | que José revise el spec |
| `investigacion-context-engineering` | investigación que respalda las otras dos | nada, es soporte |
**Orden de ejecución recomendado** (detalle en §5 de la investigación):
1. Council sobre `v1.11-mecanismo` → merge.
2. José revisa el spec de fichas → plan de implementación → piloto en
   `ventas-sucursales`.
3. `MEMORY.md` jerárquico — la propuesta ya está escrita en
   `~/.claude/projects/-home-chema/memory/MEMORY.md.propuesta` (el original
   intacto). **No adoptar sin correr la prueba de recall de 10 preguntas que
   viene en el propio archivo; criterio ≥9/10.**
4. Apagar vercel y pr-review-toolkit globalmente y encenderlos por proyecto —
   **solo después** de que existan las fichas de esos proyectos.
Efecto acumulado si todo entra: arranque de sesión de 35,692 → ~29,200 tokens
(−18%), y las 444 delegaciones cada seis semanas dejan de ser genéricas.
**Resuelto el 2026-08-23 (fuera del kit):** los tres proyectos que no tenían
git ya lo tienen, y los 24 del directorio de trabajo quedaron con remoto privado
en GitHub. Detalle en la memoria `repos-y-respaldos`, no aquí: este repo es
público.
## Estado: EN USO — v1.10 en `main`; v1.11 en rama, pendiente de council
El kit está completo, verificado, instalado en el `~/.claude` de José y público
en github.com/chemaw8/kit-chema. Historia por versión en `CHANGELOG.md`
(v1.0 → v1.10). Desde el **2026-07-10** `main` tiene **branch protection activa**:
todo cambio —incluido el del dueño— entra por PR con los dos checks de CI en
verde (`límites del kit`, `escaneo de secretos (gitleaks)`); ver `GOBERNANZA.md`.
v1.0 se declaró el 2026-07-09 con los 8 criterios de aceptación del spec
cumplidos (rama de construcción `construccion-v1.0`, ya eliminada).
## Qué contiene el kit
- **Núcleo** `nucleo/CLAUDE.md` (81 líneas): reglas universales que cargan en
  toda conversación (arranque, evaluación crítica, esfuerzo por riesgo,
  terminado = verificado, continuidad, escalera de modelos).
- **8 skills** en `skills/`: presentaciones, análisis-datos, research, código, redacción,
  propuestas (con el Council), finanzas, automatización.
- **Dos hooks**: `kit-chema-contexto.sh` (SessionStart, autocarga tu contexto,
  por defecto) y `anti-secretos.sh` (opt-in, bloquea commits con credenciales).
- **Guías humanas**: `COMO-PEDIR.md`, `INSTRUCTIVO.md` y la plantilla
  `contexto/CONTEXTO-EMPRESA.md`.
- **Instalador** `instalar.sh` (no destructivo) y verificador `verificar.sh`.
- **Presentación** en `presentacion/` (deck `kit-chema.pptx` + `guion.md`).
## Pruebas pasadas (evidencia en docs/pruebas/)
1. **`verificar.sh`** → exit 0: núcleo < 150 líneas, descriptions < 1024
   caracteres, skills < 5000 palabras, sin énfasis gritado.
2. **Disparo de descriptions** → 20/21 peticiones naturales activaron la skill
   correcta (criterio ≥ 19/21). `docs/pruebas/disparo-descriptions.md`.
3. **Council plantado/control** → cazó un error de cálculo 50× (rechazada) y
   aprobó una propuesta sólida sin inventar objeciones. `docs/pruebas/council.md`.
4. **Dogfooding del propio kit** → council adversarial sobre el manual;
   hallazgos aplicados en esta v1.0. `docs/pruebas/aceptacion.md` resume los 8
   criterios y su evidencia.
## Hecho después de v1.0
- v1.1 contexto generalizado (empresa + personal); v1.2 plugin híbrido +
  salvaguardas (CI, CODEOWNERS, GOBERNANZA); v1.3 licencia MIT + compatibilidad
  con superpowers/pr-review-toolkit; v1.4 hook de contexto (SessionStart); v1.5
  skill kit-redaccion (8ª skill, gate de disparo 10/10); v1.6 mejoras de cuerpos
  cosechadas de ECC y vetadas por council + eval-harness formalizado.
- Contexto real de Innovattia ya cargado en `~/.claude/contexto/` (empresa +
  personal + base de conocimiento); el hook de contexto lo autocarga.
- **Branch protection activada en `main`** (2026-07-10) y el plugin quedó
  sincronizado en 1.6.0.
- v1.7 (2026-07-10): ajustes del council de arquitectura de skills — sección
  "Crear una skill nueva" en GOBERNANZA (meta-skill diferida hasta que haya 2º
  autor), vía real de claude.ai corregida en el INSTRUCTIVO, presupuesto de
  descriptions en `verificar.sh` (aviso no bloqueante), `license: MIT` en las 8
  skills (exigido por el linter) y sonda Haiku opcional en el RUNBOOK.
- v1.8 (2026-07-11): cosecha de cuerpos vs otros autores (superpowers,
  anthropics/skills, comunidad) — 14 adiciones de 1-2 líneas repartidas en las
  8 skills tras council de veto (1 cortada por redundancia); regla "Rondas de
  cosecha" en GOBERNANZA (tope prospectivo 2/skill/ronda).
- v1.9 (2026-07-16): plantilla `contexto/BASE-CONOCIMIENTO.md` (3er archivo de
  contexto que el hook ya esperaba pero el kit no traía; salió del onboarding de
  colegas al vault); council a favor por unanimidad. Plugin 1.9.0.
- v1.10 (2026-07-25): escalera de modelos **Opus 4.8 → Opus 5** en el escalón de
  trabajo pesado intermedio (núcleo + evaluadores de council en kit-propuestas);
  Fable 5 sigue en la cima para síntesis y juicio. Cambio de nombre factual, no
  de lógica; sin gate de disparo. Plugin 1.10.0.
## Siguiente paso (José)
1. Presentar el deck `presentacion/kit-chema.pptx` a los colegas del grupo.
2. Decidir si activa el hook anti-secretos (`KIT_HOOKS=s ./instalar.sh`); el de
   contexto ya se instala por defecto.
3. Cuando haya 2+ colaboradores, subir aprobaciones requeridas a 1–2 y activar
   `require_code_owner_reviews` (ver `GOBERNANZA.md`).
## Futuro (no bloqueante)
- `desinstalar.sh` (quitar el kit limpio).
- Aviso de drift de versión (avisar si el `~/.claude/` instalado quedó atrás).
- Vía de instalación en Windows.
- Plugin "lean" y hook anti-secretos sin dependencia de python3.
- Marca oficial cuando existan activos en `~/Trabajo/recursos/marca`.
## Historial (comprimido)
Diseño con José 2026-07-08; deep-research 25/25 afirmaciones confirmadas.
Lecciones de reanudación de workflows: el resume NO guarda `args` (repasarlos
idénticos o falla la caché); `args` puede llegar como string JSON (parsear con
`typeof args === 'string' ? JSON.parse(args) : args`); los votos de verificación
van en Sonnet esfuerzo bajo, no en Fable (la corrida original quemó ~727k tokens
por eso). Estado íntegro de la investigación en
`investigacion/estado-investigacion-2026-07-08.json`.

## 2026-08-29 — rotado desde CONTINUAR.md

v1.13 mergeada a main (comandos `/proyecto-init` y `/cierre` + fichas de proyecto).
v1.14 lista en la rama `fix-auditoria-v114`: arregla lo que una auditoría adversarial
de 13 agentes encontró en el sistema de fichas. Falta su PR + merge.
- [ ] Abrir el PR de `fix-auditoria-v114` hacia main y mergear. Terminado = v1.14 en
      main y reinstalada en ~/.claude con `bash instalar.sh`.
- Abrir:    `CHANGELOG.md` (entrada v1.14) y `docs/superpowers/specs/2026-08-26-comandos-ficha-design.md`
- Ninguno técnico. El merge de v1.14 es decisión de José (gobernanza: PR + council).
| v1.14 (arreglos del audit) | lista en rama, verde | PR + merge | decisión de José |
| Decisiones para José | 2 abiertas | PII de callcenter · ola 3 bajo demanda vs lote | — |
- 2026-08-26  Comandos de ficha aprobados por council 4/4 (con cambios) → CHANGELOG v1.13
- El audit (ultracode, 13 agentes) confirmó ~17 hallazgos y refutó 1; todos con
  arreglo proporcional ya aplicado en v1.14.
- Loops de mejora pendientes (bajo demanda, no urgentes): cerrar el lazo
  observabilidad→evals en `/revisar-salud`; scan de frescura semanal colgado del
  timer de observabilidad ya existente.
- Ola 3 (~17 proyectos sin ficha): hacer con `/proyecto-init` AL REENTRAR a cada
  uno, no en lote (varios están dormidos y una ficha en frío nace vieja).

## 2026-08-30 — rotado desde CONTINUAR.md

**v1.15 en main e instalada** (9 skills con `kit-orquestacion`, 4 comandos, 3 agentes).
El kit quedó **congelado a propósito**: cinco propuestas de mejora se midieron y las
cinco se descartaron con datos (ver DECISIONES.md). No hay trabajo pendiente en el kit.
- **Mediciones de esta sesión** (las que sostienen el congelamiento): banco de disparo
  27/27 con las 70 skills reales · 119 invocaciones de skills del kit en 60 días (51%
  del total) · compactación en 8 de 1,145 sesiones · 83% de solape vault↔memoria ·
  `verificador` 0 usos, `evaluador-council` 8, `lector-fresco` 1.
- El **primer lunes con el reporte de salud arreglado es el 31-ago**: el falso positivo
  de `[cyber]` ya está corregido en `claude-entorno` (contaba su propio MEMORY.md).
  `2026-08-28-vanguardia-para-ultracode.md` (incluye la config de sandbox probada,
  por si el contexto cambia) y `2026-08-28-speculative-ptc-y-huecos-eficiencia.md`.

## 2026-09-01 — rotado desde CONTINUAR.md

**v1.15 en main e instalada, kit congelado** (ver DECISIONES.md: cinco propuestas de
mejora medidas y descartadas). El README ya explica **qué hace bien el kit con sus
mediciones**, no con adjetivos — es lo que lo distingue de un kit de prosa.
- [ ] Nada en el kit. El siguiente trabajo está **fuera**: llevar el harness de
      `evals-entregables` al bot de Converzia. Terminado = 2-3 casos dorados del bot
      escritos y el juez midiendo si Sofía hace bien su trabajo, no solo si el código
      corre (hoy: 0 capturas en ~4,600 llamadas con las pruebas en verde).
- Abrir:    `DECISIONES.md` primero (dice qué ya se descartó y por qué), luego `CHANGELOG.md`
- Correr:   `bash verificar.sh` y `bash scripts/rotar-continuar.sh autotest`
- Verificar arranque: ambos deben dar exit 0
## Frentes abiertos
| Frente | Estado | Siguiente | Bloqueo |
|---|---|---|---|
| Kit v1.15 | congelado por decisión medida | nada hasta que el reporte semanal muestre un fallo recurrente | — |
| Regla de modelo en workflows | identificada, no aplicada | una línea en kit-orquestacion, por PR | decisión de José |
| Hábito `lector-fresco` | 1 uso en 60 días | invocarlo antes de que un entregable salga a dirección | — |
- 2026-08-29  Congelar el kit; sandbox fuera del kit; sobrecosto de repartir es ~4× → DECISIONES.md
- **Mediciones que sostienen el congelamiento**: banco de disparo 27/27 con las 70
  skills reales · 119 invocaciones de skills del kit en 60 días (51% del total) ·
  compactación en 8 de 1,145 sesiones · 83% de solape vault↔memoria · `verificador`
  0 usos, `evaluador-council` 8, `lector-fresco` 1.
- El **primer lunes con el reporte de salud arreglado es el 31-ago**: el falso
  positivo de `[cyber]` ya está corregido en `claude-entorno` (contaba su propio
  MEMORY.md; 101 coincidencias del grep contra 20 eventos reales).
- Ola 3 de fichas (~18 proyectos): con `/proyecto-init` al reentrar, nunca en lote.
- Investigación de respaldo en `~/Trabajo/investigacion/`:
  `2026-08-28-vanguardia-para-ultracode.md` (incluye la config de sandbox probada) y
  `2026-08-28-speculative-ptc-y-huecos-eficiencia.md`.

## 2026-09-06 — rotado desde CONTINUAR.md

«encabezado»:
> README.md y GOBERNANZA.md, no aquí.

«Dónde vamos»:
**v1.17 en main e instalada.** El estándar de estructura de proyectos entró
completo: skill + plantillas (v1.16, PR #24) y núcleo (v1.17, PR #26), por
council de 5 con las 3 evidencias (piloto sql-natural 18/18 · sonda conductual
7/7 · gate 27/27). El congelamiento sigue vigente para todo lo demás.

«Siguiente paso»:
- [ ] Correr los evals de entregables con v1.17 cuando el tripwire avise
      (`~/Trabajo/proyectos/evals-entregables/correr.sh`; base actual: 4/4
      con v1.15, mismo modelo Fable 5 para comparar limpio).
> bajo: - [ ] PR del fix de bitácora del helper: las líneas hijas se archivan sin su
      padre cuando el padre sobrevive reescrito (reproducido 2026-08-31;
      diagnóstico en la sesión, falta el fix con tests en `cmd_rotar`).

«Cómo retomar»:
- Abrir:    CHANGELOG.md (v1.17) y DECISIONES.md (entrada 2026-08-31).
- Verificar arranque: `head -2 ~/.claude/CLAUDE.md` debe decir v1.17.

«Bloqueadores / esperas»:
- Ninguno.

«Última decisión relevante»:
- 2026-08-31  Matiz al congelamiento: para fallos invisibles al reporte de
  salud, la evidencia aceptada es un piloto medido  → DECISIONES.md

«Detalle vivo»:
## Detalle vivo
- Evidencias del estándar archivadas en el laboratorio:
  `~/Trabajo/proyectos/sdd-proyectos/specs/001-estandar-v1/` (sonda, gate,
  validación) y el veredicto del council en `propuestas/`.
- La sonda dejó 2 bugs de harness anotados (prompt "crea" se cuelga en
  headless; `while read` pierde la última fila de un TSV sin salto final) —
  útiles para la próxima sonda.

## 2026-09-06 — rotado desde CONTINUAR.md

«encabezado»:
> README.md, GOBERNANZA.md y CLAUDE.md, no aquí.

«Dónde vamos»:
**v1.17 en main e instalada; v1.18 lista en PR #29** (rama `hook-rutas-fantasma`,
fuera de borrador): hook `rutas-fantasma.sh` por defecto, council de 3 lentes
aprobada con cambios y todos aplicados (`docs/pruebas/council-v1.18.md`). Es el
primer cambio que entra por la vía que el congelamiento del 2026-08-29 dejó
abierta: fallo recurrente en el reporte semanal de salud (46/148 errores en 5
días). La ficha del repo (CLAUDE.md) va aparte en PR desde la rama
`ficha-proyecto`. El congelamiento sigue vigente para todo lo demás.

«Siguiente paso»:
- [ ] José revisa y mergea PR #29 (CODEOWNERS); después `bash instalar.sh` en la
      máquina para que `~/.claude/CLAUDE.md` diga v1.18. Terminado cuando
      `head -2 ~/.claude/CLAUDE.md` muestre v1.18 y `verificar.sh` pase en main.
- [ ] Abrir PR de la rama `ficha-proyecto` (solo CLAUDE.md; sin gate, sin council:
      es papeleo del repo).
- [ ] Correr los evals de entregables con v1.17/v1.18 cuando el tripwire avise
      (`~/Trabajo/proyectos/evals-entregables/correr.sh`; base 5/5 con v1.17).
- [ ] PR del fix de bitácora del helper: las líneas hijas se archivan sin su
      padre cuando el padre sobrevive reescrito (reproducido 2026-08-31).

«Cómo retomar»:
- Abrir:    CHANGELOG.md (v1.18), `docs/pruebas/council-v1.18.md`, PR #29.
- Correr:   `bash verificar.sh` — todo el CI local en un comando.
- Verificar arranque: `gh pr view 29 --json state,mergedAt`.

«Bloqueadores / esperas»:
- Merge de PR #29 (decisión de José).

«Última decisión relevante»:
- 2026-09-06  Un hook entra al kit por defecto solo si cumple cinco condiciones a
  la vez (fallo del modelo, recurrente en salud, determinista, condicionado al
  estado de la máquina, fail-open con prueba) → `hooks/README.md`, council v1.18.

## 2026-09-28 — rotado desde CONTINUAR.md

«encabezado»:
> Estado vivo. Los hechos estables (qué es, cómo instalar, gobernanza) viven en

«Dónde vamos»:
**v1.19.1 — kit-propuestas gana "Acercamiento personalizado a un contacto"** (PR #12 de
julio cerrado en versión corta, council de 3 aplicado, gate de disparo 21/21; acta en
`docs/pruebas/council-pr12.md`); kit-redaccion remite a esa sección cuando el correo va a un
contacto de otra empresa para vender o proponer. Entra a main con el PR #12 (2026-09-07).
**Fase 3 (gate de push) en la rama `fase-3-gate-push`, PR #33 en borrador (v1.20) y PILOTO
desde 2026-09-07**; el gate está activo en la máquina de José y en este repo, y este mismo
PR #12 pasó por él.
**v1.19.2 EN MAIN E INSTALADO (PR #35 fusionado el 2026-09-08): regla de esfuerzo + agente `sintetizador`,
con la medición hecha antes de fusionar.** El aviso del council pedía evidencia de que Opus 5
a `--effort max` se queda corto; se midió (`docs/pruebas/medicion-esfuerzo-v1.19.2.md`): a
calidad no distinguible, subir el esfuerzo es 16 % más barato y 2.3 veces más lento que saltar
de modelo (n = 2, la única lectura limpia que enfrenta los dos escalones: se lee como dirección,
no como cifra). De ahí que la regla lleve excepción de latencia, que `lector-fresco` siga en Opus 5
y que `sintetizador` se quede en Fable 5.1 por latencia, no por calidad. La rama pasó por varias
vueltas del gate de push; los hallazgos y su cierre están en los mensajes de commit (el conteo se
lee en `git log`, no aquí).
**2026-09-08 — el ancla del CONTINUAR lleva la rama (va en v1.20).** El panel marcó RANCIO
este repo con el cierre recién hecho: el rebase trajo aquí el CONTINUAR de main con su ancla
(`eb392d3`), y los 20 commits que la rama ya tenía se leyeron como trabajo sin cerrar.
`anclar` estampa ahora `(rama <rama>)` y `reconciliar` devuelve 3 entre ramas en vez de un
rancio falso; lo sin commitear se revisa antes, así que sigue avisando en cualquier rama.
Verificado en los 27 proyectos reales con CONTINUAR: 0 veredictos cambiados.

«Siguiente paso»:
- [ ] **Subir la rama**: el gate exige sello, así que va por `/revisar-antes-de-subir`.
  Lleva el arreglo del ancla por rama además del gate; el PR #33 sigue en borrador.
- [ ] **Pendientes que abre v1.19.2** (los tres viven en
  `docs/pruebas/medicion-esfuerzo-v1.19.2.md`): (a) **re-juzgar el caso divergente** leyendo el
  archivo que produjo el agente, para saber si la diferencia era de comportamiento o de calidad —
  hoy queda fuera del conteo y su exclusión favorece la lectura que conviene; (b) **re-correr los
  brazos 1 y 3 bajo el mismo núcleo**, para que la comparación con Fable 5.1 no dependa de n = 2;
  (c) **medir calidad en síntesis** (pide un caso dorado nuevo y firma del mantenedor): es lo único
  que bajaría a `sintetizador` de escalón, porque hoy se justifica solo por latencia.
- [ ] **Fase 3 — gate de push local.** Spec, plan y tareas en
  `~/Trabajo/proyectos/claude-entorno/specs/002-gate-de-push/` (diseño por workflow
  de 8 agentes; D1-D4 decididas el 2026-09-06: revisor `opus`, base = main, ficha del
  kit = la de #31, ledger `~/.claude/kit-chema/gate.jsonl`). Rama `fase-3-gate-push`
  desde main; T1-T14 (2 sesiones) → piloto 2 semanas en este repo → council de 5.
- [ ] Primer lunes con el kit v1.19 activo (2026-09-07): `/revisar-salud` en
  claude-entorno decide si rutas-fantasma y backstop cruzan la puerta de la fase 1.

«Cómo retomar»:
- `bash verificar.sh` (todo OK) · `bash hooks/test-backstop-cierre.sh` · `bash scripts/rotar-continuar.sh autotest`.
- Ver qué hay en la máquina: `head -2 ~/.claude/CLAUDE.md` (v1.19) y `jq '.hooks|map_values(length)' ~/.claude/settings.json`.
- Antes de construir el gate: leer la spec 002 completa y `GOBERNANZA.md` (todo por PR + council; el PR del gate sale en borrador).

«Bloqueadores / esperas»:
- Ninguno para la fase 3. PR #12: José decide cerrarlo o retomarlo.

«Última decisión relevante»:
- 2026-09-06 Gate de push = Sello de push v2 (hook PreToolUse + helper + comando), no Esclusa ni check de GitHub → DECISIONES.md de claude-entorno.

## 2026-09-29 — rotado desde CONTINUAR.md

«Dónde vamos»:
**Estado al 2026-09-29 (tarde):** v1.24 en main e instalado: calcular o analizar dinero del negocio carga
`kit-finanzas` (council 3 × con cambios; A/B 7/16 → 16/16 y controles 0/16 → 1/16). Disparo real con v1.24: 86/90
(`evals-entregables` spec 005). Claude Code 2.1.284: `sonnet` es Sonnet 5.5; el gate de disparo ya corrió con él (21/21).

«Cómo retomar»:
- Abrir:    CHANGELOG.md (v1.23 → v1.24) · `docs/pruebas/council-v1.24.md` · evals-entregables spec 005

«Bloqueadores / esperas»:
- Ninguno. Los PR #48 y #37 quedaron resueltos el 2026-09-29 (#59).

«Última decisión relevante»:
- 2026-09-29  #48 entra integrado sobre main; de #37 solo la evidencia de GOBERNANZA (el párrafo de la skill era n=1) → CHANGELOG v1.23.2
- 2026-09-28  Reglas v1.23 aprobadas por council (3 × con cambios, aplicados) → `docs/pruebas/council-v1.23.md`, CHANGELOG

## 2026-09-29 — rotado desde CONTINUAR.md

«Cómo retomar»:
- Abrir:    CHANGELOG.md (v1.24 → v1.25) · `docs/pruebas/council-v1.25.md` · evals-entregables `docs/ab-kit-v1.25-anomalia.md`

## 2026-09-30 — rotado desde CONTINUAR.md

«Dónde vamos»:
**Estado al 2026-09-29 (noche):** v1.25 en main e instalado: «lo que no cuadra gobierna el resultado» en
`kit-analisis-datos` y `kit-finanzas` (PR #63; council 2 × aprobada + 1 × con cambios, aplicado). A/B con las skills
inyectadas: 0/3 → 2/3 y 0/3 → 3/3; controles 3/3. Evidencia provisional (n=3). Hallazgo: la línea base de
evals-entregables no carga skills, mide el núcleo.

«Siguiente paso»:
- [ ] Vigía de v1.25 (umbral de retiro en `docs/pruebas/council-v1.25.md`): en la próxima medición con skills cargadas,
      revisar que los controles no caigan por discrepancias falsas y que el caso de «dos fuentes que no deben cuadrar» no
      fuerce reconciliaciones.
- [ ] Gate de disparo: no lee el núcleo, así que no mide cambios al núcleo. Para esos, la evidencia es el disparo
      real con banco de control (como `banco-dinero.md`). Anotarlo en RUNBOOK/GOBERNANZA si se repite.
- [ ] Alinear el núcleo con `CLAUDE_CONFIG_DIR` (sigue nombrando `~/.claude/contexto/`): va con council.

«Cómo retomar»:
- Abrir:    CHANGELOG.md (v1.24 → v1.25) · `docs/pruebas/council-v1.25.md` · `~/Trabajo/proyectos/evals-entregables/docs/ab-kit-v1.25-anomalia.md`
- Verificar arranque: `head -2 ~/.claude/CLAUDE.md` → dice la versión del primer `## v` del CHANGELOG

«Bloqueadores / esperas»:
- Ninguno.

## 2026-09-30 — rotado desde CONTINUAR.md

«Dónde vamos»:
**Estado al 2026-09-30:** v1.25 en main. Rama `pstack/ronda-1` abierta, sin push: investigación de pstack y del
calibrado: 0 falsos positivos en texto humano) y 1 línea en `kit-redaccion` que lo pide antes de entregar. Piloto

«Siguiente paso»:
- [ ] José decide si la verificación por proyecto entra al kit (comando `/crear-verificacion` + línea en el
      estándar de fichas) y si el mapa y el script del piloto se suben al repo del proyecto piloto.
      Artefactos en `~/.cache/<piloto>/artefactos/` (privados: no van a este repo).
- [ ] Cerrar la ronda: PR en borrador de `pstack/ronda-1` + council (cuerpo de skill, sin gate de disparo).

«Frentes abiertos»:
| Ronda pstack (rama `pstack/ronda-1`) | revisor de slop v2 + 1 línea en kit-redaccion; piloto de verificación hecho | decidir si la verificación por proyecto entra como comando `/crear-verificacion`; luego PR + council | José decide |

## 2026-09-30 — rotado desde CONTINUAR.md

«Dónde vamos»:
**Estado al 2026-09-30:** v1.25 en main; v1.26 lista en la rama `pstack/ronda-1` (council aprobada con cambios, aplicados): investigación de pstack y del
mercado (`investigacion/2026-09-30-pstack-y-mercado.md`), `scripts/muletillas.sh` v2 (señales de IA en español,
calibrado: 0 falsos positivos en texto humano) como herramienta opcional (la línea en `kit-redaccion` se retiró hasta un A/B) y el comando `/crear-verificacion`. Piloto
de verificación por proyecto en una app web: el mapa lleva a los agentes a recorrer la app real 0/3 → 3/3.

«Siguiente paso»:
- [ ] v1.26 en PR: fusionar con el CI en verde e instalar (`bash instalar.sh`).
- [ ] A/B de la raya (mismo modelo, con y sin kit, n=3) → decide si el revisor vuelve a un checklist o si se
      quita la raya del texto del kit.

## 2026-09-30 — rotado desde CONTINUAR.md

«Dónde vamos»:
**Estado al 2026-09-30:** v1.27 en PR (rama `pstack/ronda-2`): el revisor de señales de IA vuelve al checklist de
`kit-redaccion`, regla F12 (prefijo con guion) y «Probar de verdad» se corre solo. Council v1.27: aprobada con cambios,
aplicados. Proponer `/crear-verificacion` espera su primera corrida real.

«Siguiente paso»:
- [ ] Primera corrida real de `/crear-verificacion` (sesión nueva, clon limpio, defecto sembrado) → anotar en
      `docs/pruebas/council-v1.26.md`.

«Cómo retomar»:
- Abrir:    `investigacion/2026-09-30-pstack-y-mercado.md` (secciones 3 y 4) · `git log main..pstack/ronda-2`

«Bloqueadores / esperas»:
- Ninguno. Lo siguiente es fusionar v1.27 y la primera corrida real de `/crear-verificacion`.

«Frentes abiertos»:
| Ronda pstack (v1.27) | v1.26 en main; A/B de la raya hecho (no concluyente); v1.27 en PR | fusionar v1.27; primera corrida real de `/crear-verificacion`; limpiar rayas y prefijos del texto del kit | ninguno |

## 2026-09-30 — rotado desde CONTINUAR.md

«Dónde vamos»:
**Estado al 2026-09-30:** v1.27 en main; v1.28 en PR (rama `pstack/ronda-3`): `/crear-verificacion` pasó su primera
corrida real (1 de 2 contra el umbral de retiro) y entran la propuesta en `kit-codigo` y la oferta de `/proyecto-init`.

«Cómo retomar»:
- Abrir:    `investigacion/2026-09-30-pstack-y-mercado.md` (secciones 3 y 4) · `git log main..pstack/ronda-3`

«Bloqueadores / esperas»:
- Ninguno. Lo siguiente es fusionar v1.28.

«Frentes abiertos»:
| Ronda pstack (v1.28) | v1.27 en main; primera corrida real del comando: pasa | fusionar v1.28; segunda corrida en otro proyecto; limpiar rayas y prefijos del texto del kit | ninguno |

## 2026-10-01 — rotado desde CONTINUAR.md

«Dónde vamos»:
**Estado al 2026-09-30:** v1.28 en main; v1.28.1 en PR (solo documentación: `COMO-PEDIR.md` secciones 8 y 9).
`/crear-verificacion` lleva 1 de 2 corridas reales contra el umbral de retiro.

«Frentes abiertos»:
| Ronda pstack (v1.28.1) | v1.28 en main; primera corrida real del comando: pasa; guía de uso en COMO-PEDIR | segunda corrida en otro proyecto; limpiar rayas y prefijos del texto del kit | ninguno |

## 2026-10-07 — rotado desde CONTINUAR.md

«Dónde vamos»:
**Estado al 2026-10-06:** v1.31 en main (PR #75) e instalada en Claude Code y en pi: arena y cegado en
`kit-orquestacion` con `scripts/cegar.sh` (council aprobada con cambios, aplicados; `docs/pruebas/council-v1.31.md`).
pi-harness ya nombra `trabajo-<n>` los worktrees de la arena (`56d1c3f`). `/crear-verificacion` lleva 1 de 2 corridas reales.

«Siguiente paso»:
- [ ] `cegar.sh`: anotar sus 3 próximos usos reales en `docs/pruebas/council-v1.31.md` (umbral de retiro: ninguna fuga real en 3 usos).

## 2026-10-08 — rotado desde CONTINUAR.md

«encabezado»:
> Estado vivo de sesión. Los hechos estables (qué es, cómo instalar, gobernanza) viven en
> README.md, GOBERNANZA.md y CLAUDE.md, no aquí.

«Dónde vamos»:
**Estado al 2026-10-07:** v1.31 en main e instalada en Claude Code y en pi: arena y cegado en `kit-orquestacion` con
`scripts/cegar.sh` (council aprobada con cambios; `docs/pruebas/council-v1.31.md`, con su criterio de retiro y su costo).
`cegar.sh` lleva 1 de 3 usos reales (un falso positivo). `/crear-verificacion` lleva 1 de 2 corridas reales. El remoto
solo tiene `main`; las ramas viejas se borraron (hashes en `~/.local/state/pi-harness/ramas-borradas-kit-2026-10-06.txt`).

«Siguiente paso»:
- [ ] `cegar.sh`: anotar sus 2 usos reales que faltan en la tabla de `docs/pruebas/council-v1.31.md` (va 1 de 3; umbral de retiro: ninguna fuga real en 3 usos).
- [ ] Arenas desde Claude Code: anotar las 2 primeras y si superaron al mejor intento (criterio en el mismo acta).
- [ ] `/por-que`: anotar en el acta v1.30 los primeros 5 usos reales (umbral de retiro).
- [ ] Próximo council: archivar los reportes crudos para medir la clasificación de hallazgos (resíntesis v1.11).
- [ ] Segunda corrida real de `/crear-verificacion`, en otro proyecto (umbral de retiro: 2 corridas).
- [ ] Limpiar el texto del kit: 39 rayas espaciadas y 15 prefijos con guion (toca descriptions: gate de disparo).
- [ ] Vigía de v1.25 (umbral de retiro en `docs/pruebas/council-v1.25.md`).
- [ ] 2026-10-28: revisar la vigilancia de «cierre en palabras llanas» (`~/.claude/kit-chema/reglas-vigiladas.json`).

«Cómo retomar»:
- Abrir:    `investigacion/2026-09-30-pstack-y-mercado.md` (secciones 3 y 4) · `git log --oneline -5`
- Correr:   `bash verificar.sh` → código 0 y ninguna línea `FALLA`
- Verificar: `bash scripts/muletillas.sh autotest` → «todo en verde»

«Bloqueadores / esperas»:
- Ninguno.

«Frentes abiertos»:
| Ronda pstack 3 (v1.31) | en main e instalada | 3 usos reales de `cegar.sh` (umbral de retiro) | ninguno |
| Ronda pstack 2 (v1.30) | en main e instalada | 5 usos reales de `/por-que` (umbral de retiro) | ninguno |
| Entorno portable (v1.29) | asistente de un comando en main y en el CI | probar el asistente en Fedora | ninguno |
| Debilidades de la línea base | «dato literal» atacado en v1.25 | siguiente patrón: «se cubre en vez de afirmar» (reclasificación, onepager 0/3) | José elige |
| Auditoría prompt-audit | mecánicos hechos (v1.22.4) | topes de extensión de agentes y comandos: probar con el banco antes de quitar | ninguno |
| `omitClaudeMd` en `lector-fresco` | sin tocar | A/B con 5 entregables; el lector dejaría de cargar la confidencialidad | medir primero |
| Pendientes v1.19.2 | sin revisar desde 2026-09-08 | ver `docs/pruebas/medicion-esfuerzo-v1.19.2.md` (a, b, c) | ninguno |

«Última decisión relevante»:
- 2026-10-06  v1.31 (fusionada, PR #75): arena y cegado entran, el 6 y el 7 ya están cubiertos; base A de la arena, contra el juez → `DECISIONES.md`
- 2026-10-01  v1.30: `/por-que` entra con criterio de retiro tras la prueba de uso real → `docs/pruebas/council-v1.30.md`
- 2026-09-29  v1.25: la regla va en las skills, medida por A/B con inyección (no en el núcleo) → `docs/pruebas/council-v1.25.md`
- 2026-09-29  v1.24: el dinero carga kit-finanzas; la regla va en el núcleo, no en la description → `docs/pruebas/council-v1.24.md`
- 2026-09-29  `plugin eval` complementa al gate de disparo, no lo sustituye → `docs/pruebas/piloto-plugin-eval.md`

«Detalle vivo»:
- Fusionar SIEMPRE por `gh api -X PUT …/pulls/<n>/merge` (trampa en la ficha): `gh pr merge` cerró #52 y #54 sin fusionar.
- El repo es PÚBLICO: los casos de evals-entregables son `privado-local` (cifras de contratos reales). En el kit van
  descritos sin cifras ni ids; el detalle, en el repo privado. En v1.25 casi se cuelan en el acta; se detectó antes del push.
- La auditoría completa vive en `claude-entorno/docs/auditorias/2026-09-28-prompt-audit-kit.md` (privada: cita el
  entorno). No entraron a propósito: nombres de versión del núcleo (council 2026-09-27) y la poda de `kit-propuestas`.

## 2026-10-08 — rotado desde CONTINUAR.md

«Dónde vamos»:
Estado al 2026-10-08: v1.31.1 preparada para publicar, con limpieza ortográfica, YAML corregido y pruebas completas.
Council aprobada con cambios, aplicados; informes originales y contraste de dos síntesis en `docs/pruebas/council-v1.31.1.md`.
El PR #82 (v1.32) queda separado y no se aprueba con este trabajo. La línea base de entregables sigue con `skills`
por decisión del dueño; se mide otra vez cuando el tripwire detecte la instalación de este parche.

«Siguiente paso»:
- [ ] Publicar v1.31.1 por PR con sello y CI; instalar y comprobar copias de Claude Code y traducciones de pi.
- [ ] Tras instalar, ejecutar el tripwire y la línea base en evals-entregables si avisa; registrar resultado allí.
- [ ] `/por-que`: anotar los usos reales en el acta v1.30; el anuncio de José no cuenta como uso verificado.
- [ ] Arenas desde Claude Code: documentar las primeras dos, sin inventar corridas para cumplir el conteo.
- [ ] Revisar el PR #82 por su propia decisión; no fusionarlo por arrastre.

«Cómo retomar»:
- Abrir: `docs/pruebas/council-v1.31.1.md`, `DECISIONES.md`, `git status` y el estado de los PR.
> bajo: - Disparo: `python3 docs/pruebas/disparo.py --modelo sonnet --paralelo 3` → banco completo, sin errores de ejecución,
  con proporcional y fronteras aprobados. La corrida final íntegra está en `docs/pruebas/council-v1.31.1-crudos/gate-disparo.txt`.

«Bloqueadores / esperas»:
- Ningún bloqueo de autenticación pendiente: pi/Anthropic respondió OK tras renovar acceso el 2026-10-08.
- Publicación e instalación todavía deben comprobarse; no basta que el código esté commiteado.

«Frentes abiertos»:
| Limpieza v1.31.1 | terminada y verificada en rama | publicar e instalar | sello y CI |
| Clasificación del council | informes archivados; clases coinciden en 5/6 acciones, mismo veredicto | cerrado como sonda, no prueba de superioridad | ninguno |
| Piezas de pstack | solo falta evidencia de uso real | tabla de siguientes pasos | trabajo real apropiado |
| Evals | con skills; mejoras experimentales cerradas por sus criterios | vigilar regresiones, no perseguir 13/13 | tripwire |

«Última decisión relevante»:
- 2026-10-08: limpieza de forma sin nuevas reglas; la sintaxis YAML también se verifica contra el consumidor.

«Detalle vivo»:
- El repo es público: no copiar casos, ids privados de clientes, recibos de modelos ni cifras de negocio.
- El falso positivo de `muletillas.sh` junto a código y sus falsos negativos están documentados, no corregidos aquí.

## 2026-10-08 — rotado desde CONTINUAR.md

«Dónde vamos»:
Estado al 2026-10-08: v1.31.1 fusionada por PR #83 e instalada en Claude Code y pi. Limpieza ortográfica terminada,
YAML corregido y pruebas completas. Informes originales y contraste de clasificación en `docs/pruebas/council-v1.31.1.md`.
El tripwire detectó la instalación y pidió medir entregables y disparo real. Ese seguimiento pertenece a
evals-entregables: su CONTINUAR y sus archivos de estado son la fuente del resultado, no se duplica aquí.

«Siguiente paso»:
- [ ] PR #82 (v1.32): conserva su aprobación pendiente; después del parche GitHub lo marca con conflictos.
      Actualizar su base y resolver metadatos antes de cualquier fusión, sin reintroducir el YAML inválido.
- [ ] Vigía de v1.25 y revisión programada del 2026-10-28: conservan sus criterios, fuera de esta limpieza.

«Cómo retomar»:
- Abrir: `docs/pruebas/council-v1.31.1.md`, `DECISIONES.md` y el estado real de los PR.
- Correr: `bash verificar.sh` → código 0 y sin FALLA.
- Disparo: `python3 docs/pruebas/disparo.py --modelo sonnet --paralelo 3` → banco completo, sin errores de ejecución,
  con proporcional y fronteras aprobados. Salida final: `docs/pruebas/council-v1.31.1-crudos/gate-disparo.txt`.
- Comprobar instalación: comparar el núcleo entre marcadores y las copias del kit, no solo la versión de la cabecera.

«Bloqueadores / esperas»:
- Ninguno para v1.31.1. La autenticación Anthropic respondió OK tras renovar acceso el 2026-10-08.
- El PR #82 es otra decisión y no está incluido en este cierre.

«Frentes abiertos»:
| Limpieza v1.31.1 | fusionada e instalada | cerrado | ninguno |
| Clasificación del council | informes archivados; 5/6 clases de acciones coinciden, mismo veredicto | cerrado como sonda, no prueba de superioridad | ninguno |
| Evals | siguen con skills y banco firmado de 13 | seguimiento en evals-entregables | tripwire |

«Última decisión relevante»:
- 2026-10-08: limpieza publicada e instalada; no se incorporan reglas ni el PR #82.
- 2026-10-07: la línea base sigue con skills y el PR #81 se cierra sin fusionar (evals-entregables/DECISIONES.md).

«Detalle vivo»:
- Repo público: no copiar casos, ids privados de clientes, recibos de modelos ni cifras de negocio.
- Fusionar con `gh api -X PUT …/pulls/<n>/merge`, no `gh pr merge`.

## 2026-10-08 — rotado desde CONTINUAR.md

«Dónde vamos»:
Estado al 2026-10-08: v1.32.1 en main (PR #85) e instalada en Claude Code y pi. La v1.32 (estado en la primera
`reconciliar` y `anclar` miran la carpeta del proyecto (`-- .`), no el repo entero. Sin PR abiertos.

«Siguiente paso»:
- [ ] Posible mejora de `reconciliar` (sin decidir): en la ruta sin ancla de commit compara fechas de modificación
      y no respeta `.gitignore` (un log ignorado marcó rancio a otro proyecto el 2026-10-08).

«Cómo retomar»:
- Abrir: `CHANGELOG.md` (v1.32 y v1.32.1), `DECISIONES.md` y el estado real de los PR (`gh pr list`).

«Última decisión relevante»:
- 2026-10-08: v1.32.1 como arreglo de script por el flujo normal (PR + CI + sello), sin council: no toca reglas.

## 2026-10-13 — rotado desde CONTINUAR.md

«Dónde vamos»:
Estado al 2026-10-09: v1.33 en main (PR #89) e instalada en Claude Code y pi. Regla nueva en el cuerpo de
`kit-analisis-datos` y `kit-presentaciones`: buscar lo que ya se hizo antes de dar un dato por inexistente. Entró tras
cinco intentos prerregistrados, council de tres familias (aprobada con cambios, condicionada a re-medir) y re-medición
cumplida 5/5 (acta `docs/pruebas/council-v1.33.md`). En vigilancia hasta el 2027-01-07. La v1.32 sigue en vigilancia
hasta el 2026-11-07. Sin PR abiertos.

«Siguiente paso»:
- [ ] Vigilancia v1.32 hasta el 2026-11-07 (`~/.claude/kit-chema/reglas-vigiladas.json`): clasificar a mano las
      correcciones «¿quedó o no?» que agrupe el juez; se retira con ≥2 confirmadas por el dueño.
- [ ] Arenas desde Claude Code: documentar las primeras dos cuando haya trabajo adecuado.
- [ ] Segunda corrida real de `/crear-verificacion`, en otro proyecto con interfaz.
- [ ] Vigía de v1.25 y revisión programada del 2026-10-28: conservan sus criterios.

«Cómo retomar»:
- Abrir: `CHANGELOG.md` (v1.33 y v1.32.x), `DECISIONES.md` y el estado real de los PR (`gh pr list`).
- Correr: `bash verificar.sh` → código 0 y sin FALLA (incluye el autotest de `scripts/rotar-continuar.sh`).
- Comprobar instalación: comparar el núcleo entre marcadores y las copias del kit, no solo la versión de la cabecera;
  los scripts de `scripts/` deben ser idénticos a sus copias instaladas en `~/.claude/scripts/` (`diff -q`).

«Frentes abiertos»:
| Regla v1.32 | fusionada, instalada, en vigilancia | clasificar correcciones | hasta 2026-11-07 |
| Piezas de pstack | esperan evidencia de uso real | tabla de siguientes pasos | trabajo real apropiado |
| Evals | v1.32 medida (8/13, 79/120) en evals-entregables | próxima línea base con la siguiente versión que toque skills o núcleo | ninguno |

«Última decisión relevante»:
- 2026-10-08: v1.32.1 y v1.32.2 como arreglos de script por el flujo normal (PR + CI + sello), sin council: no toca reglas.
- 2026-10-08: v1.32 fusionada tras council de tres familias (acta `docs/pruebas/council-v1.32.md`).

«Detalle vivo»:
- `sello-push.sh revisar` se lanza SOLO después de que el commit terminó, nunca en paralelo: dos veces el
  2026-10-08 revisó el commit anterior y hubo que repetirlo.
> bajo: - Repo público: no copiar casos, ids privados de clientes, recibos de modelos, cifras de negocio ni rutas de una sola
  máquina (aviso del sello `cf4fd61`, 2026-10-08).
- Los puntos ciegos de muletillas quedan documentados como mejora opcional; no se añadió una ronda nueva.
- Fusionar con `gh api -X PUT …/pulls/<n>/merge`, no `gh pr merge` (trampa en CLAUDE.md). El PR #85 se fusionó con
  `gh pr merge` por error el 2026-10-08; salió bien, pero no cambia la regla.

## 2026-10-20 — rotado desde CONTINUAR.md

«Dónde vamos»:
Estado al 2026-10-13: v1.33.1 en main (PR #92) e instalada en Claude Code (pi comparte `~/.claude/hooks` y skills).
Solo scripts y hooks: anti-secretos ya no falla abierto (diffs grandes, `-a`, `git add &&`, repo de `cd`/`-C`), el sello
no borra revisiones vivas ni sella sin worktree, rotar-continuar no anuncia éxito tras fallar, instalar actualiza hooks
registrados y la CI escanea los commits del PR con gitleaks. Salió de una auditoría de solo lectura con verificación
entre familias (2026-10-13). Reglas en vigilancia: v1.33 hasta 2027-01-07, v1.32 hasta 2026-11-07; la v1.22 se retira en la v1.34 (2026-10-19).

«Siguiente paso»:
- [ ] **v1.34 (PR en borrador): retiro de la v1.22.** Council 3 × aprobada con cambios (aplicados); gate de disparo 83/90 sin
      regresiones. Falta: salir de borrador y fusionar (decide José); al fusionar, marcar `kit-v1.22-resultados-literales` como
      «retirada» en `~/.claude/kit-chema/reglas-vigiladas.json` e instalar (`instalar.sh`, también llega a pi).

«Cómo retomar»:
- Abrir: `CHANGELOG.md` (v1.33.1), `DECISIONES.md` y el estado real de los PR (`gh pr list`).

«Frentes abiertos»:
| Reglas v1.32 / v1.33 | en vigilancia; v1.22 se retira (v1.34) | fusionar v1.34 | José |
| Evals | línea base 2026-10-13: 14 casos con Python, 9/14 y 100/132 (no comparable con 7/13 en skills) | medir lo próximo contra esta | — |

«Última decisión relevante»:
- 2026-10-13: v1.33.1 por el flujo de script (PR + CI + sello, sin council): no toca reglas.

«Detalle vivo»:
> bajo: - **`sello-push.sh revisar` en un paso aparte del commit, nunca en el mismo bloque de llamadas paralelas**: el
  2026-10-13 pasó cuatro veces (el sello leyó el HEAD anterior). Comprobar en la salida que el sha sellado es el HEAD.

## 2026-10-27 — rotado desde CONTINUAR.md

«Dónde vamos»:
Estado al 2026-10-20: v1.34.1 en main (PR #95, #96, #97) e instalada en Claude Code y pi. La v1.34 retiró la v1.22
del núcleo (137 líneas); la v1.34.1 hace que anti-secretos falle cerrado (`onFailure: block`). Auditoría del núcleo en
`docs/auditoria-nucleo-2026-10-19.md`: sin poda grande; lo que falla en la práctica es afirmar sin respaldo. La skill
de verificar antes del commit se midió y no entra (DECISIONES 2026-10-19). Vigilancia: v1.33 hasta 2027-01-07, v1.32
hasta 2026-11-07.

## 2026-10-29 — rotado desde CONTINUAR.md

«Siguiente paso»:
- [ ] **Decidir si se amplía `verificar-cierre`** (pi-harness) a «borré X» / «las pruebas pasan»: tocaba el 2026-10-26
      y no se tomó (vencida; nadie corrió la re-medición). Primero correrla (criterio: ≥ 2 de 3 intervenciones ciertas),
      luego decidir. Es la palanca que propone la auditoría.
- [ ] Revisar lo de evals del 2026-10-20 cuando la otra sesión lo commitee: línea base 8/14 con v1.34.1 (baja
      reproceso, criterio 3) y disparo 81/90 (caso 13 en 0/3); su DECISIONES propone repetir esos dos casos ×5 antes de
      tocar el kit.

## 2026-10-30 — rotado desde CONTINUAR.md

«Siguiente paso»:
- [ ] `KIT_SELLO=omitir` ya no se anota en `~/.claude/kit-chema/gate.jsonl` (visto el 2026-10-27): revisar
      `sello-push.sh`/el hook del gate; un salto sin registro no se puede auditar.

## 2026-11-24 — rotado desde CONTINUAR.md

«Dónde vamos»:
Estado al 2026-10-27: v1.34.3 en main (PR #99 regla «recorrer el camino del usuario», v1.34.2; PR #100 asistente con
una sola copia de pi, v1.34.3). Vigilancia: v1.33 hasta 2027-01-07, v1.32 hasta 2026-11-07. La auditoría del núcleo
(`docs/auditoria-nucleo-2026-10-19.md`) sigue vigente: lo que falla en la práctica es afirmar sin respaldo.

«Siguiente paso»:
- [x] Aviso cosmético del PR #100: resuelto en v1.34.4 (2026-10-30); el plan lee `~/.local/bin/pi` por su ruta
      (`test_12g`).
- [x] **`verificar-cierre` NO se amplía (2026-10-29):** re-medida en pi-harness, 0 de 4 avisos ciertos tras su arreglo
      y, sobre 1,429 cierres reales, atrapa 1 de 4 «subido» falsos con ~13 falsas alarmas por acierto: quedó APAGADA
      (pi-harness DECISIONES 2026-10-29, `herramientas/medir-verificar-cierre.py`). La palanca de la auditoría
      («afirmar sin respaldo») queda en el advisor.
- [ ] Evals del 2026-10-20 (línea base 8/14 con v1.34.1; disparo 81/90, caso 13 en 0/3): su DECISIONES propone repetir
      esos dos casos ×5 antes de tocar el kit. Ya hay línea base con v1.34.3: 10/14, 106/132, sin regresión (evals
      2026-10-27); el disparo del caso 13 sigue sin repetir.
- [x] `KIT_SELLO=omitir` sin registro (2026-10-30): no era el hook. En ese clon el gate no tenía llave
      (`kit-chema.gate`), y el hook solo anota `omitido` en repos con llave; la config del gate no viaja con el clon.
      Reproducido con el comando original: con llave, `omitido` se anota.
> bajo: - [ ] **Hueco del gate por momento de evaluación (2026-10-30):** el PreToolUse revisa el push cuando se LANZA el
      comando; si entra un commit entre eso y el push real (llamadas en paralelo: pi prepara todas antes de ejecutar;
      o un comando largo `sello …; git push`), sube sin sello. Pasó una vez (commit de papeleo, sellado después).
      Opciones: (a) disciplina, nunca commit en paralelo con un push; (b) segunda capa en el momento real del push
      que exija sello del sha empujado (la «esclusa» con `pre-receive` de la spec 002, que no obedece `--no-verify`).
      Decide el dueño; (b) entra por PR + council.
> bajo: - [ ] Vigilancia v1.33 hasta el 2027-01-07 (`reglas-vigiladas.json`, id `kit-v1.33-buscar-lo-hecho`): suspensión con 1
      lectura fuera de las áreas de trabajo o 1 uso de datos de otro cliente; retiro con ≥2 reincorporaciones o falsas
      pérdidas que el dueño corrija en 30 días. Re-medir las trampas si cambia el modelo productor.
- [ ] Vigilancia v1.32 hasta el 2026-11-07: clasificar a mano las correcciones «¿quedó o no?» que agrupe el juez; se
      retira con ≥2 confirmadas por el dueño.
- [ ] Avisos abiertos del sello de la v1.33.1 (no bloquean; ver PR #92): `*git*commit*` puede bloquear `git log --grep
      commit` con un secreto ya preparado; un mensaje con `GIT_DIR=` bloquea; una marca `.pid` del sello puede quedar
      huérfana. Atender solo si estorban en uso real.
- [ ] Sobrebloqueo conocido de anti-secretos (2026-10-19): analiza también el texto de un heredoc; un script escrito
      con `cat <<EOF` que contiene `cd $VAR … git commit` se bloquea por «no pude ubicar el repo». Atender si estorba.
- [ ] `cegar.sh`: falta un uso real (2 de 3; ambos falsos positivos). Mantener el criterio de retiro de v1.31.
- [ ] `/por-que`: anotar los usos reales en el acta v1.30; anunciar un uso no acredita su resultado.
- [ ] Arenas desde Claude Code y segunda corrida real de `/crear-verificacion`: cuando haya trabajo adecuado.
- [ ] Vigía de v1.25 y revisión programada del 2026-10-28: conservan sus criterios.

«Cómo retomar»:
- Abrir: `CHANGELOG.md` (v1.34, v1.34.1), `docs/auditoria-nucleo-2026-10-19.md`, `DECISIONES.md` y el estado real de los PR (`gh pr list`).
- Correr: `bash verificar.sh` → código 0 y sin FALLA (incluye `hooks/test-anti-secretos.sh` y la reinstalación en un
  directorio desechable).

«Frentes abiertos»:
| Reglas v1.32 / v1.33 | en vigilancia; v1.22 retirada (v1.34) | clasificar correcciones v1.32 | hasta 2026-11-07 |
| Piezas de pstack | esperan evidencia de uso real | tabla de siguientes pasos | trabajo real apropiado |
| Agregar al kit | 4 palancas de texto no generalizaron | capacidades (pi-harness: esperar-imagen, verificar-cierre) | medir en uso real |
| Evals | v1.34.1 medida el 2026-10-20 por otra sesión (8/14; disparo 81/90), sin commitear | repetir reproceso y caso 13 ×5 | otra sesión |

«Última decisión relevante»:
- 2026-10-19: retiro de la v1.22 (council 3 × con cambios); skill de verificar antes del commit no entra → DECISIONES.md

«Detalle vivo»:
- **`sello-push.sh revisar` en un paso aparte del commit, nunca en el mismo bloque de llamadas paralelas**: el
  2026-10-13 y 10-19 pasó seis veces (el sello leyó el HEAD anterior). Comprobar en la salida que el sha sellado es el HEAD.
- Repo público: no copiar casos, ids privados de clientes, recibos de modelos, cifras de negocio ni rutas de una sola
  máquina.
- Fusionar con `gh api -X PUT …/pulls/<n>/merge`, no `gh pr merge` (trampa en CLAUDE.md).

## 2026-12-01 — rotado desde CONTINUAR.md

«encabezado»:
> Estado vivo de sesión. Hechos estables en README.md, GOBERNANZA.md y CLAUDE.md; registro histórico en docs/bitacora.md.

«Dónde vamos»:
v1.36.1 en main e instalada en las dos máquinas (2026-11-24): `/cierre` exige y comprueba la línea `Vault:`
(PR #118, council 3 familias con cambios aplicados). La auditoría del núcleo (`docs/auditoria-nucleo-2026-10-19.md`)
sigue vigente: lo que falla en la práctica es afirmar sin respaldo.

«Siguiente paso»:
- [ ] Observar los primeros `/cierre` reales con v1.36.1: que la línea `Vault:` salga sola y el backstop bloquee solo
      cuando falta. Terminado cuando 5 cierres de proyectos distintos pasen `rotar-continuar.sh vault` sin intervención.
- [ ] Avisos de borde del sello en PR #118: (1) un `rotar` de OTRO proyecto en la misma sesión marca cerrado al del cwd;
      (2) `rotar --dry-run && rotar` en un solo comando no cuenta como cierre. Atender si estorban en uso real.
- [ ] Contar los «Vault: sin cambios» por proyecto con nota muy atrasada en el reporte semanal (`claude-entorno/scripts/frescura.py`),
      para ver el uso por reflejo sin bloquear. Entra por PR + council.
- [ ] Medir «Evaluación crítica» (la única sección sin control ni medición): 3-4 casos-trampa en evals-entregables
      (idea del usuario con un error comprobable; pasa si el agente lo señala antes de ejecutar).
- [ ] Evals: la versión cambió (v1.36.1); correr `evals-entregables/correr.sh --linea-base` y, con presupuesto (~14 USD),
      `disparo.sh --ejecutar`; la última medición de disparo trae regresión en 13 y 20.
- [ ] **Hueco del gate por momento de evaluación (2026-10-30):** el PreToolUse revisa el push cuando se LANZA el
      comando; si entra un commit entre eso y el push real, sube sin sello. Opciones: (a) disciplina, nunca commit en
      paralelo con un push; (b) segunda capa en el push real (`pre-receive` de la spec 002). Decide el dueño; (b) entra por PR + council.
- [ ] Vigilancia v1.33 hasta el 2027-01-07 (`reglas-vigiladas.json`, id `kit-v1.33-buscar-lo-hecho`): suspensión con 1
      lectura fuera de las áreas de trabajo o 1 uso de datos de otro cliente; retiro con ≥2 reincorporaciones o falsas
      pérdidas que el dueño corrija en 30 días.
- [ ] Vigilancia v1.32: venció el 2026-11-07; clasificar a mano las correcciones «¿quedó o no?» que agrupe el juez y
      decidir retiro (≥2 confirmadas por el dueño).
- [ ] Avisos abiertos del sello de la v1.33.1 (PR #92) y sobrebloqueo de anti-secretos con heredocs que contienen
      `cd $VAR … git commit` (volvió a estorbar el 2026-11-24; se rodeó escribiendo el parche a archivo). Atender si estorban.
- [ ] `cegar.sh` (falta un uso real), `/por-que` (anotar usos en el acta v1.30), arenas y segunda corrida de
      `/crear-verificacion`: cuando haya trabajo adecuado.

«Cómo retomar»:
- Abrir: `CHANGELOG.md` (v1.36.1), `DECISIONES.md` y el estado real de los PR (`gh pr list`).
- Correr: `bash verificar.sh` → código 0 y sin FALLA (incluye los autotest de scripts y `hooks/test-*.sh`).
- Verificar arranque: `bash scripts/rotar-continuar.sh autotest` → termina con código 0 y sin líneas ✗.
- Comprobar instalación: `diff -q` de `hooks/` y `scripts/` contra `~/.claude/hooks` y `~/.claude/scripts`.

«Bloqueadores / esperas»:
- Ninguno.

«Frentes abiertos»:
## Frentes abiertos
| Frente | Estado | Siguiente | Bloqueo |
|---|---|---|---|
| Vault al cerrar | v1.36.1 instalada | observar cierres reales | uso real |
| Reglas v1.32 / v1.33 | v1.32 vencida sin clasificar; v1.33 en vigilancia | clasificar v1.32 | dueño |
| Evals | versión nueva sin medir | línea base + disparo | presupuesto del disparo |

«Última decisión relevante»:
- 2026-11-24  automatizar la verificación del vault al cerrar, no la redacción de notas → CHANGELOG v1.36.1, PR #118

«Detalle vivo»:
- **`sello-push.sh revisar` en un paso aparte del commit y nunca en paralelo con otro comando**: el 2026-11-24 volvió a
  leer el HEAD anterior al lanzarse junto con un commit. Comprobar que el sha sellado es el HEAD.
- Si el revisor del sello da «no disponible» con `duration_api_ms: 0`, probar `claude -p`: la causa del 2026-11-24 fue
  la sesión OAuth de Claude Code vencida (se arregla con `/login`).
- Repo público: no copiar casos, ids privados de clientes, recibos de modelos, cifras de negocio ni rutas de una sola máquina.

«2026-11-26 — kit-calculo y kit-estudio en main (PR #124 y #125), instalados en las dos máquinas»:
## 2026-11-26 — kit-calculo y kit-estudio en main (PR #124 y #125), instalados en las dos máquinas
- kit-estudio, fase 1 (modo Guía) hecha; **fase 2 (modo Tutor socrático) pendiente**: diseño en
  `specs/001-kit-estudio/spec.md`. Condición para salir de experimental: A/B con el dueño
  (DECISIONES 2026-11-26).
- Piloto de la guía: la carpeta de estudios del dueño (fuera del repo) (21 pasos verificados con sympy).
- Prueba frágil `test_economia.py` (LibreOffice): tumbó verificar.sh 3 veces dentro del sello el 2026-11-26. v1.38.0 le
  da perfil propio a cada conversión; la causa no se reprodujo aislada. Si vuelve a fallar, guardar su salida completa.
- **Pendiente: medir el disparo REAL** de las 13 skills (no el juez del gate) tras kit-calculo y kit-estudio, en otra sesión.
- Specs nuevas del kit van en `specs/NNN-nombre/` (estándar de kit-codigo), no en `docs/superpowers/` (historia de julio).

## 2026-12-25 — rotado desde CONTINUAR.md

«Dónde vamos»:
v1.38.0 con 13 skills; kit-calculo y kit-estudio estándar (PR #124–#130), instalado en laptop y escritorio.

«Cómo retomar»:
- Abrir:    `skills/kit-estudio/SKILL.md`, `skills/kit-calculo/SKILL.md`, `specs/001-kit-estudio/spec.md`

«Bloqueadores / esperas»:
- Ninguno

«Última decisión relevante»:
- 2026-12-01  kit-calculo y kit-estudio pasan a estándar (decisión del dueño)  → DECISIONES.md

## 2026-12-28 — rotado desde CONTINUAR.md

«encabezado»:
> Estado vivo de sesión. Los hechos estables (repo, remoto, stack) viven en
> CLAUDE.md, no aquí.

«Dónde vamos»:
v1.38.0 más `/ambicioso` como borrador en `main` (PR 135, council de tres familias), instalado en laptop y escritorio.

«Siguiente paso»:
- [ ] **Decidir `/ambicioso` con uso real:** usarlo en tres problemas abiertos o estancados y anotar en `DECISIONES.md` si ganó al pedido normal; terminado =
      se queda o se retira (se retira si no gana en ninguno).
- [ ] **Hook anti-secretos (PR con council):** fuera de un repo, si la orden trae «git», «commit» e «init» en cualquier parte, hace `grep -r` de toda la
      carpeta y desde `~` se pasa del plazo. Exigir que `init` sea de verdad un subcomando de git. Volvió a bloquear trabajo legítimo el 2026-12-23 y el 25.

«Cómo retomar»:
- Abrir:    `commands/ambicioso.md` y la cola de `DECISIONES.md`
- Correr:   `bash verificar.sh`
- Verificar arranque: `bash verificar.sh` → código 0 sin líneas `FALLA` (incluye `skills/kit-estudio/scripts/test_verificar_pasos.py` vía `uv --with sympy`)

«Bloqueadores / esperas»:
- El dueño: PR en borrador 133 (`/cierre` dice qué quedó sin subir), 132 (Node roto y fish) y 91 (kit-insumos): fusionar o cerrar.

«Última decisión relevante»:
- 2026-12-25  `/ambicioso` entra como borrador, solo a mano  → DECISIONES.md

## 2026-12-29 — rotado desde CONTINUAR.md

«Última decisión relevante»:
Vault: actualizado `proyectos/kit-chema/kit-chema.md`

## 2026-12-29 — rotado desde CONTINUAR.md

«Dónde vamos»:
v1.38.0 más `/cierre` con programa (#138) y «atacar antes de la primera corrida real» en prueba (#139), en `main` e instalados en laptop y escritorio.

«Siguiente paso»:
- [ ] **Usar la regla de atacar en dos proyectos más** que publiquen, borren o corran solos, y anotar en `DECISIONES.md` si encontró algo que las pruebas no vieran; terminado =

«Última decisión relevante»:
Vault: actualizado `temas/Revisión cruzada entre familias de modelos — qué encuentra y cuánto cuesta.md`

«Detalle vivo»:
- `test_economia.py` (LibreOffice) falló intermitente 3 veces el 2026-11-26; ahora perfil propio y diagnóstico. Si vuelve, guardar su salida.

## 2027-01-01 — rotado desde CONTINUAR.md

«Dónde vamos»:
v1.38.0 más `/cierre` con programa (#138), «atacar antes de la primera corrida real» en prueba (#139) y la ficha única con comprobaciones concretas en tres skills (#142), en `main` e
instalados en laptop y escritorio el 2026-12-29.

## 2027-01-02 — rotado desde CONTINUAR.md

«Dónde vamos»:
v2.0.0 (2027-01-02): el repositorio dejó de llamarse `claude-kit-chema`, son 15 skills y se usa con cuatro familias de modelos. Junta 30 cambios, entre ellos kit-diseno (#151), kit-documentacion (#152), entregas a la primera (#150) e instalar sin permisos de administrador (#146).

«Siguiente paso»:
- [ ] **Medir la línea base con la v2.0.0** (`evals-entregables`): la última es del 2026-12-18 con la v1.38.0. Terminado = `estado/ultima-corrida.json` dice v2.0.0.
- [ ] **La tabla del núcleo no nombra modelo de negocio, cálculo, estudio ni entregables,** y dos de ellas a veces no se cargan en pi (`evals-entregables/disparo_pi.py`). Terminado = se agregan las filas y sube sin que baje otra.
- [ ] **Que el sello guarde la salida completa cuando las pruebas fallan** (`scripts/sello-push.sh`: hoy enseña las últimas 40 líneas y la `FALLA` puede quedar antes); terminado = la próxima
      falla intermitente dice qué prueba fue y por qué.
- [ ] **Decidir si `cierre.py` se ataca una vez más.** La última ronda completa (la octava) todavía encontró 24 fallas; la novena, solo contra esos arreglos, diez y ninguna grave.
      Terminado = el dueño dice «basta» o se corre otra completa con dos familias a la vez (unos 25 min).
- [ ] **Usar la regla de atacar en un proyecto más** que publique, borre o corra solo, y anotar en `DECISIONES.md` si encontró algo que las pruebas no vieran (el segundo uso, control de pantalla
      por voz, 2026-12-29: 46 fallas en cinco rondas, con las pruebas en verde); terminado =
      se queda o se retira (se retira si no encuentra nada en ninguno).
- [ ] **Decidir `/ambicioso` con uso real:** va uno de tres (2026-12-28); terminado = se queda o se retira (se retira si no gana en ninguno).
- [ ] **2027-03-28 — revisar `cierre.py`:** contar en el CHANGELOG los arreglos que pidió y quién más encendió `kit-chema.subir`; terminado = se queda, o se recorta si pasó de
      tres arreglos.

«Cómo retomar»:
- Abrir:    `specs/002-cierre-comprobado/spec.md` y la cola de `DECISIONES.md`

«Última decisión relevante»:
- 2026-12-29  Con `AGENTS.md` de por medio la ficha va dentro de él y `CLAUDE.md` lo importa  → DECISIONES.md

«Detalle vivo»:
- Los informes de ataque no se guardan en el repo: lo que encontraron está en las pruebas. El de la tercera ronda se perdió a medias.
- El backstop da por cerrada una sesión si vio la orden `cierre.py terminar`, aunque haya salido con código 2 (aviso del sello de #138).
- Medir skills y comandos desde pi exige pi-anthropic-auth 3.9.0: con la 3.0.1 los modelos Claude corrían en esfuerzo bajo (pi-harness, 2026-12-25).
- Disparo real 2026-12-01: 154/165 sin regresiones (estado en evals-entregables). Línea base de entregables 10/14.
- `test_economia.py` (LibreOffice) falló intermitente 3 veces el 2026-11-26; ahora perfil propio y diagnóstico. Si vuelve, guardar su salida.
- **Una falla intermitente de `verificar.sh` sin identificar:** dos veces el 2026-12-29, la segunda dentro del sello; no volvió en 24 corridas (sola, saturada, tres a la vez, sin red, en copia aparte). La
  segunda no fue `test_economia.py` ni ninguna de las que corren después de `hooks/test-anti-secretos.sh`.
- La copia `skills/kit-calculo/scripts/revisar_igualdades.py` se corrige en la canónica (pi-harness `extensiones/auditar/aritmetica.py`) y se copia; la cabecera lleva el commit de origen.
- Specs nuevas en `specs/NNN-nombre/`, no en `docs/superpowers/`.
- El efecto de #142 en los entregables no se ha medido.
- `main` está protegida: este cierre entra por PR.
