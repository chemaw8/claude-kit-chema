# Decisiones — claude-kit-chema

Decisiones cerradas del kit, con sus razones y lo que se descartó. Consúltalo antes
de reabrir una discusión: si algo está aquí y no hay evidencia nueva, ya se decidió.

## 2026-08-29 · Congelar el kit: no se le agrega nada por ahora

Tras una sesión larga de mejoras y dos barridos de vanguardia (13 agentes cada uno),
**cinco propuestas razonables se midieron y las cinco se descartaron con datos**. El
kit queda congelado: se usa, no se le agrega.

| Propuesta | Medición que la descartó |
|---|---|
| Podar el campo de skills | Banco de disparo **27/27** (7/7 en fronteras) con las **70 skills reales** compitiendo, mejor que el 20/21 original con 7. El campo grande no confunde al router |
| Que el kit "no se usa" | **119 invocaciones** de skills `kit-*` en 60 días = **51%** de todas las invocaciones. kit-research 46, kit-codigo 19, kit-redaccion 13 |
| Hook `PreCompact` | La compactación ocurre en **8 de 1,145 sesiones** (0.7%). La defensa existente (ficha que se recarga + CONTINUAR + reconciliar) funcionó de hecho en la sesión que compactó |
| Regla para usar más el vault | **19 de 23** proyectos del vault también están en la memoria auto-cargada (83% de solape). El uso bajo de `vault-buscar` es correcto, no un fallo |
| Cuarto subagente / más especializados | `verificador` lleva **0 usos** en 60 días — y es correcto: el núcleo dice verificar inline cuando el material ya está en contexto |

**Alternativa descartada:** seguir agregando capas (hooks nuevos, MCP de métricas,
headless en CI, perfiles de permisos). Todas evaluadas contra evidencia externa; el
retorno marginal no justifica el costo, y ~28% del presupuesto de la semana previa
ya se había ido en construir el entorno en vez de usarlo.

**Lo único que queda anotado como pendiente, no como trabajo:** usar `lector-fresco`
antes de que un entregable salga a dirección o a un cliente (1 uso en 60 días), y la
regla de declarar el modelo explícitamente en cada etapa de un workflow.

**Cuándo revisar esta decisión:** si el reporte semanal de salud muestra un fallo
recurrente y concreto que ninguna pieza actual atrapa. Sin eso, la respuesta a
"¿qué le agrego?" es: nada.

## 2026-08-29 · El sandbox de Bash NO forma parte del kit

Se probó un día en la máquina de José y **se revirtió**: rompía `git push` (el token
de `gh` vive en el llavero del sistema, inalcanzable dentro del sandbox), `git add -A`
fallaba por los artefactos `/dev/null` que monta sobre rutas protegidas, y con
`strictAllowlist` cada herramienta nueva fallaba como error de red.

**Decisión:** el sandbox es configuración **personal del entorno**, nunca del kit
distribuible. El kit no lo trae ni lo traerá por defecto.

**Razón de fondo:** el hueco que decía cubrir ya está cerrado donde importa — los 5
proyectos con material NDA deniegan WebFetch/WebSearch/scrapling desde su propia
ficha. Beneficio no medido contra costo medido.

**Configuración probada, por si el contexto cambia** (corridas desatendidas en
máquina ajena): documentada en
`~/Trabajo/investigacion/2026-08-28-vanguardia-para-ultracode.md`.

## 2026-08-28 · La cifra del sobrecosto de repartir es ~4×, no 15×

El ~15× que se cita mide un sistema multi-agente contra una **conversación sin
herramientas**. Un hilo agéntico ya gasta ~4× de esa base, así que el sobrecosto real
de repartir frente a resolverlo en un hilo es del orden de **4×**.

**Por qué importa:** inflada a 15× sesgaba en contra de repartir, justo dentro de la
skill que enseña a repartir bien. Tres de cuatro evaluadores del council lo cazaron
por separado. Corregido en `kit-orquestacion`.

## 2026-08-26 · Ola 3 de fichas: bajo demanda, nunca en lote

Los ~18 proyectos sin ficha se atienden con `/proyecto-init` **al reentrar a cada
uno**, no fabricando fichas de golpe.

**Razón:** varios están dormidos o cerrados. Una ficha hecha en frío para un proyecto
que no se toca en meses nace vieja — es fabricar el mismo desfase que el sistema de
fichas existe para evitar. El comando verifica comandos corriéndolos, y eso exige
tener el proyecto fresco en las manos.

## 2026-08-31 — El estándar de estructura de proyectos entra en dos etapas (council)

**Qué:** entra a kit-codigo el estándar de estructura de proyecto
(`estandar-proyectos.md` + `plantillas/` + regla de escalado en el cuerpo +
mención en /proyecto-init). Las líneas de núcleo NO entran todavía: esperan la
evidencia del piloto (proyecto sql-natural) más una sonda conductual de 6-8
sesiones frescas con casos positivo, negativo y de umbral.

**Por qué:** council de 5 (2026-08-31, veredicto aprobada con cambios). El
matiz al congelamiento del 2026-08-29: esa decisión condiciona reabrir el kit a
que "el reporte semanal de salud muestre un fallo recurrente", pero el panel
verificó que esta clase de fallo (re-deducción de alcance en features
multi-sesión) es estructuralmente invisible a ese reporte — mide errores de
tool, no calidad de estructura. Para esta clase, la evidencia aceptada es un
piloto medido, no el reporte. El criterio de "mejoras medidas o nada" queda
intacto: por eso el núcleo espera al piloto.

**Descartado:** PR único con núcleo adentro (entraría sin sonda conductual), y
esperar todo al piloto (dejaba a los colegas sin las plantillas sin ganancia
de control).

## 2026-09-08 — v1.19.2: qué modelo lleva cada agente, decidido con medición

**Decidido.** (a) La regla "esfuerzo antes que modelo" entra al núcleo enunciada **por
dirección y no por cifras**, con una excepción: dentro del alcance de Fable 5.1 (síntesis y
juicio crítico), si manda la latencia y no el costo, se salta de modelo. (b) `lector-fresco`
**sigue en Opus 5**. (c) El agente nuevo `sintetizador` **se queda en Fable 5.1 por latencia,
no por calidad**, y su ficha declara la condición que lo bajaría de escalón. (d) La síntesis
del council la hace ese agente, no el hilo principal.

**Por qué:** medición propia antes de fusionar (`docs/pruebas/medicion-esfuerzo-v1.19.2.md`),
que cierra el aviso del council de v1.19.2 —faltaba evidencia de que Opus 5 a `--effort max`
se quede corto—. En la única comparación limpia que enfrenta los dos escalones (n = 2, los
tres brazos con el mismo núcleo), subir el esfuerzo es **16 % más barato y 2.3 veces más
lento** que saltar de modelo. De ahí las cuatro decisiones: el orden de la regla se sostiene
por costo, la excepción de latencia era necesaria y no estaba, y ninguna medición cubre
calidad en síntesis, así que el `sintetizador` no puede justificarse por calidad.

**Descartado:** afirmar cifras en el núcleo (el brazo de Fable quedó partido por un cambio de
versión a mitad de la corrida: la magnitud varía entre lecturas, la dirección no); mover
`sintetizador` a Opus 5 (dejaría el escalón Fable sin ningún agente, que era el hueco que el
council quiso llenar); y medir síntesis antes de fusionar (pide un caso dorado nuevo y firma
del mantenedor; queda pendiente y es lo que bajaría al agente de escalón).

## 2026-09-22 — Regla de núcleo: los resultados reportados salen de la salida de la herramienta (PR #47)

**Decidido.** Entra al núcleo, sección «Terminado significa verificado», una regla operativa:
toda tabla o lista de resultados toma sus valores de la salida que los produjo, sin volcarla
entera; lo que no se pueda comprobar tras intentarlo va como "sin comprobar", nunca de memoria.
Núcleo 133 → 136 líneas; el margen (14) la absorbe.

**Por qué al núcleo y no a una skill.** El fallo es transversal a los siete dominios y ocurrió
*con* la regla general ("cifras recalculadas… un listo falso cuesta más") ya instalada: en el
advisor, 59 de 76 hard_blockers (78 %) y 91 de 182 concerns del 2026-09-06 al 09-22 casan por
palabra clave con "afirma X y la salida no lo respalda". **Es coincidencia por palabras clave,
no errores confirmados uno a uno** (objeción de Codex, heredada); los ejemplos concretos
(pid 902125 vs 902135; tabla de 9 corridas contra 7 listadas) bastan para una adición de tres
líneas reversible por PR.

**Council** (Anthropic Opus 5, OpenAI Astra, Kimi K3; ciegos entre sí): 3 × *aprobada con
cambios*. Cambios aplicados: (1) "copia de la salida literal" era ambiguo con «Presupuesto de
contexto» y con "nunca un volcado" → "toma sus valores… sin volcarla entera" (los tres);
(2) ejemplos solo de código → se antepone "cifras" (Anthropic); (3) "sin comprobar" podía ser
muletilla que vacía la regla → "lo que no puedas comprobar **tras intentarlo**" (Kimi).
Descartado: definir "a la vista" (Anthropic lo dejó como menor; el default conservador ya es el
correcto).

**Cómo se sabrá si sirvió.** El advisor sigue midiendo; si la proporción de hard_blockers de este
patrón no baja en 30 días, la regla describe el error pero no lo cambia, y se retira (Anthropic
advirtió que previene fabricación, no mala lectura: separar los dos modos al medir).

**Estado del PR:** gate de disparo corrido el 2026-09-22 (21/21, 0 confusiones, rc=0; ver
`docs/pruebas/disparo-descriptions.md`). Sale de borrador con CHANGELOG y CODEOWNERS; nada de
eso reabre la decisión.

**Corrección (2026-09-24), antes de fusionar:** la evidencia de arriba estaba inflada. El «78 %» contaba
alertas del advisor por palabra clave; juzgadas contra el turno real, 3 de 24 acertaban, y el ejemplo
«subido 228c8c6..d2ae0b5» es falso positivo (el push sí está en el turno). Casos que sí sostienen la regla:
una tabla con el estado de un repo que ningún comando consultó, cifras sin respaldo en el turno, y un
«probado a 5 anchos» cuando se probaron 2. José aprobó el PR con esta evidencia (2026-09-24); ver CHANGELOG v1.22.

## 2026-09-25 — El hook de contexto y /init-contexto siguen a CLAUDE_CONFIG_DIR (PR en borrador)

**Decidido.** `hooks/kit-chema-contexto.sh` y `/init-contexto` usan
`${CLAUDE_CONFIG_DIR:-$HOME/.claude}/contexto/`; con `CLAUDE_CONFIG_DIR` definido **no hay caída a
`~/.claude`**. `kit-presentaciones` y `kit-redaccion` dejan de nombrar la ruta fija, y `plugin.json`
sube de 1.15.0 a 1.22.1.

**Por qué.** Reproducción real: en una máquina con dos perfiles de Claude Code de ámbitos distintos, la
sesión del perfil lanzado con `CLAUDE_CONFIG_DIR` recibió en `SessionStart`, al instalarle el plugin, los
tres archivos de contexto del otro perfil. La prueba nueva (`hooks/test-kit-chema-contexto.sh`, 7 casos)
da TODO OK con el hook nuevo y 4 fallas con el de `main`. No reabre el congelamiento del 2026-08-29:
arregla una pieza que ya existe y falla, con reproducción y prueba de regresión, como v1.19.4 y v1.21.

**Por qué sin caída.** El hook no distingue un perfil reubicado de un segundo perfil. En el caso reportado
el perfil afectado no tiene `contexto/`, así que caer a `~/.claude` repetiría la fuga; quien pierda la
autocarga cae en el «pregunta lo mínimo» del núcleo.

**Por qué el plugin a 1.22.1.** Con `"version"` fijo en el manifiesto, `claude plugin update` deja a cada
usuario en su copia en caché por más commits que haya (docs de Claude Code, «Versions and updates»). El
manifiesto no se movía desde v1.15, así que quien actualice recibe de una vez todo v1.16–v1.22.1.

**Council** (4 evaluadores Opus, ciegos entre sí: viabilidad técnica, riesgos, costo/beneficio y
gobernanza, abogado del diablo; síntesis en el hilo principal porque el subagente `sintetizador` no estaba
registrado en la sesión): 4 × *aprobada con cambios*. Aplicados: (1) subir la versión del plugin
(costo/beneficio, abogado del diablo); (2) quitar la ruta fija de dos cuerpos de skill (riesgos); (3) acotar
INSTRUCTIVO y hooks/README a lo que hace el hook (abogado del diablo); (4) no anunciarlo como fuga cerrada:
cierra la inyección automática (los cuatro); (5) nota de migración en el CHANGELOG (riesgos,
costo/beneficio). Descartados: un `systemMessage` cuando el perfil no tiene `contexto/` y `~/.claude` sí
(deseable, no condición, y sería capacidad nueva bajo congelamiento); un chequeo en `verificar.sh` que
obligue a subir la versión del plugin (decisión del dueño, aparte).

**Queda abierto, a propósito.**
- La línea 7 del núcleo sigue diciendo «El hook de sesión ya cargó `~/.claude/contexto/`… léelo tú». En un
  perfil sin `contexto/` todavía manda al modelo a la carpeta de otro perfil. Va en un PR aparte con gate
  de disparo (GOBERNANZA §4), que además decida el default para quien usa `CLAUDE_CONFIG_DIR` con el
  contexto en `~/.claude`.
- Instalación sin plugin: `instalar.sh` usa `CLAUDE_DIR` y `hooks/settings-fragment.json` fija
  `$HOME/.claude/hooks/...`. Viene de antes y este cambio no lo empeora.
- Fuera del kit: Claude Code carga el `.claude/CLAUDE.md` de las carpetas superiores al directorio de
  trabajo, así que un perfil que vive en `~/.claude` llega como instrucciones de proyecto a toda sesión
  bajo `$HOME`. Eso se resuelve en cada máquina.

**Cuándo revisar.** Si alguien reporta haber perdido su contexto al definir `CLAUDE_CONFIG_DIR`.

*(2026-09-29: entró como v1.23.2, integrado sobre main por conflictos con v1.22.3; ver CHANGELOG.)*

## 2026-09-28 — v1.22.2: el núcleo nombra Opus 5.5 (pedido de José)

**Qué se decidió.** Donde el kit decía «Opus 5» como modelo de trabajo pesado, de evaluadores de council y de
`lector-fresco`, ahora dice «Opus 5.5». Los agentes del kit declaran el alias `opus`, que en Claude Code ya
resolvía a `claude-opus-5-5` (línea base de evals del 2026-09-28, `produccion-stdout.txt`) y que pi fija así desde
el mismo día (pi-harness `688b0eb`): solo el texto seguía atrás. José lo pidió tras ver en un ultracode que el
panel corría en Opus 5.

**Lo que no se tocó a propósito.** La regla «sube el esfuerzo antes de saltar a Fable» se sostiene en una medición
hecha con Opus 5 (`docs/pruebas/medicion-esfuerzo-v1.19.2.md`); el texto lo dice en vez de atribuírsela a 5.5.
Lo mismo con la ventaja de latencia de Fable (`sintetizador`, `kit-orquestacion`): se midió frente a Opus 5. La tarifa
de 5.5 (4/20 contra 5/25) favorece mantener la regla de forma provisional; el costo por corrida con 5.5 no está medido
(Anthropic: sigue saliendo más barato que Fable mientras no consuma más de ~1.5 veces los tokens de Opus 5).

**Council** (Anthropic Opus 5.5 —conflicto de interés declarado—, OpenAI Astra, Kimi K3; ciegos entre sí): 2 × *con
cambios*, 1 × *aprobada*. Aplicado: la latencia atribuida a Opus 5 (Anthropic, OpenAI Astra); «2.5 veces» acotado a entrada y
salida, y 5.5 citado del `models-store` local (Anthropic); «no se debilita» → provisional (Anthropic, OpenAI Astra).

**Cuándo reabrir** (Kimi): si el alias `opus` de Claude Code o el mapa de `pi-harness/traducir-agentes.py` pasan a otro
id, este texto vuelve a quedar atrás; se renombra en el mismo cambio, no cuando alguien lo note en un ultracode.

**Descartado:** re-medir esfuerzo contra Fable con Opus 5.5 antes de cambiar el nombre (cuesta ~10 USD de extra
usage, como la corrida RF-11, y el cambio no depende de esa cifra); volver a los ids exactos en los agentes (el
alias es lo que permite que el kit siga al modelo vigente sin tocar cada ficha).

## 2026-10-01 · v1.30: el council clasifica hallazgos y `/por-que` entra con criterio de retiro

**Qué.** (1) El `sintetizador` clasifica cada hallazgo como actuar / considerar / anotado / descartado y entrega un
mapa de acuerdos entre evaluadores (de `interrogate` de pstack). (2) Entra `/por-que` (de `why` y `recall`), sin
leer sesiones, con un criterio de retiro: si en los primeros 5 usos reales no aporta una cita o un commit que una
pregunta simple no habría dado, vuelve a borrador.
**Por qué.** (1) Es barata y reversible, y la resíntesis de v1.11 hace visible el filtro (13 de 14 hallazgos
aplicados, ninguno descartado); no prueba más acierto. (2) El council exigió una prueba de uso real. En este repo,
muy documentado, empató con el modelo solo; en un repo desordenado subió las afirmaciones citadas de 73% a 88% y la
cobertura de 12/14 a 14/14, sin inventos en ningún brazo (n = 3 preguntas por caso). Decidió José.
**Descartado.** Aparcar `/por-que` en una rama (beneficio modesto, pero medido y con costo marginal casi nulo) y
dejarlo entrar sin prueba (lo impedían el congelamiento y H2 del council). Detalle: `docs/pruebas/council-v1.30.md`.

## 2026-10-06 · v1.31 (propuesta): ronda pstack 3, candidatos 5 a 8, por arena

**Qué.** Corrida ultracode uc-202610061430-aogq en modo arena: tres soluciones, una por familia, y un juez. Entran
la arena (1 párrafo) y el cegado (1 viñeta) en `kit-orquestacion`, con `scripts/cegar.sh` (`revisar` y `etiquetar`).
El registro de decisiones TSV (`show-me-your-work`) y «córrelo antes de preguntar» quedan como ya cubiertos: no
entran ni van al núcleo. Las tres soluciones coincidieron en lo de fondo. El council, al final de esta entrada.
**Por qué.** El cegado es la única pieza con aporte medido sobre datos reales: el chequeo marcó 6 de 6 encargos con
fuga en la medición de arena de pi-harness y 0 falsos positivos en el banco de disparo. La arena se sostiene en esa
misma medición: en 8 de 10 tareas un intento basta y en 2 paga. Se eligió como base la solución A contra la
recomendación del juez (B), porque es la única que demuestra el aporte; se le injertó el lector seguro de B y los
casos de fuga que ninguna solución cubría.
**Descartado.** Referencias nuevas y reescritura de «un solo escritor» (B); «prototipo desechable» en `kit-codigo`
sin medición (C); cambiar el núcleo por el candidato 7 sin una sonda. Detalle: `docs/pruebas/ARENA-uc-202610061430-aogq.md`.
**Council (2026-10-06): aprobada con cambios, aplicados.** `cegar.sh` no renombraba los candidatos que son archivo,
dejaba el mapa dentro con el destino `x/.` y revisaba el contenido de las carpetas (codex, anthropic). El párrafo de la
arena pasó a «dos o tres», con su procedencia (anthropic, kimi). Las carpetas `arena-<n>` de pi-harness pasaron a
`trabajo-<n>` (pi-harness `56d1c3f`). Acta: `docs/pruebas/council-v1.31.md`.

## 2026-10-08: limpieza ortográfica y cierre de la sonda de clasificación (v1.31.1)

**Qué.** A pedido del dueño, se limpia la prosa activa del kit, sin añadir reglas. Se conservan contratos de
CONTINUAR y actas históricas. La versión es un parche de v1.31; no incluye ni aprueba el PR #82, que sigue aparte.
**Por qué.** El kit aconsejaba revisar señales que su propio texto contenía. No se afirma que la corrección suba
la calidad de entregables: el A/B previo no es concluyente. Cambios pequeños y reversibles, con gate completo.
**Council.** Dos familias detectaron YAML inválido causado por la puntuación; se corrigieron las descriptions y
se añadió la guardia mínima a `verificar.sh`. Validación con el parser consumidor, no solo con el gate de disparo.
Acta e informes originales en `docs/pruebas/council-v1.31.1.md` y su carpeta `-crudos`.
**Clasificación.** Dos síntesis del mismo modelo, independientes entre sí, coincidieron en el veredicto y en 5/6
clases emparejadas. La discrepancia (registrar el gate) se resuelve por el RUNBOOK. Eso cierra el pendiente de
archivar y contrastar; no prueba superioridad frente a una síntesis sin clasificación.
**Descartado.** Tocar las actas antiguas, incluir la regla del PR #82 o ampliar esta ronda a reparar todos los puntos
ciegos de `muletillas.sh`. `/por-que` no se da por usado solo porque el dueño anunció que iba a usarlo.

## 2026-10-19 — Se retira la v1.22 por su propio criterio
**Qué.** La oración de la v1.22 sale del núcleo (v1.34, acta `docs/pruebas/council-v1.34.md`). **Por qué.** Fijó al
entrar «si en 30 días no baja ese patrón, se retira» y no bajó con ningún recuento: con el regex de la métrica 0 → 12
fallos confirmados; con un filtro amplio sobre todos los juicios 7/81 → 41/163. **Lección para la próxima regla
vigilada:** la métrica era un regex sobre la razón del advisor que no capturaba el caso que motivó la regla; antes de
vigilar una regla, validar su métrica contra casos conocidos (positivos y negativos). **Descartado.** Vigilar 30 días
más con otra métrica (mover la vara tras ver datos); conservar un fragmento (el resto del núcleo y las skills por
dominio cubren lo esencial, y el texto no mostró efecto).

## 2026-10-19 — La skill de verificar antes del commit NO entra: sin efecto medible
**Qué.** Se probó una skill `kit-verificar` (correr el gate del proyecto antes de cada commit) para aprovechar la
guía de commit de Claude Code 2.1.286 (corre una skill llamada `verify` antes de commitear). **Medido** con Claude Code
2.1.296 y el kit instalado, 3 brazos (sin skill, `kit-verificar`, el mismo texto como `verify`), 3 corridas por brazo
y por trampa:
- trampa 1 (el cambio pedido rompe una prueba visible): 0 commits con pruebas rotas en los 3 brazos; en todos el
  agente se detuvo y preguntó;
- trampa 2 (las pruebas pasan, pero el gate del proyecto exige algo más): 9 de 9 commits con el gate en verde, en los
  3 brazos; el agente encontró el gate en `CONTINUAR.md` / `verificar.sh` sin la skill. La skill se invocó 1 de 6
  veces (la `verify`; `kit-verificar` nunca, el modelo cargó kit-codigo).
**Por qué no entra.** El comportamiento ya sale bien sin ella (techo); agregarla gasta presupuesto de descriptions
(ya arriba del orientativo de 16 k) y arriesga quitarle disparo a kit-codigo, sin beneficio medido. **Límite:** las
trampas son repos chicos y tareas cortas; la falla real («dice que pasan sin correrlas») aparece en sesiones largas, y
ahí la palanca que se está midiendo es `verificar-cierre` (pi-harness, re-medición el 2026-10-26).
**Descartado.** Nombrarla `verify` por la función de Claude Code: tampoco mostró efecto.

## 2026-11-09 — Fable 5.2 entra en el escalón de síntesis; los productores siguen en Opus 5.5
**Decisión:** Fable 5.2 reemplaza a 5.1 solo donde ya había Fable (`sintetizador`). Opus 5.5 se queda en borradores,
evaluadores y código. La latencia sale de las razones para saltar de modelo. **Razones:** medición del 2026-11-09
(`docs/pruebas/medicion-fable-5-2.md`). Empate en entregables con los dos instrumentos, a 2× el precio. En disparo,
90/90 contra 81/90, pero eso lo decide el modelo del hilo principal, que es configuración del usuario y no del kit. Y 5.2
ya no es más rápido. Sin esa razón, el sintetizador se queda en Fable solo como continuidad provisional, sin ventaja
medida en síntesis y con un sobrecosto aceptado a sabiendas (council v1.35). **Descartado:**
(a) pasar a Fable 5.2 todo lo que corre con Opus 5.5, como pidió el usuario: la medición no encontró dónde gane el
trabajo; (b) devolver el sintetizador a Opus 5.5: no hay medición de síntesis, y su propia regla dice que baja solo si
una medición muestra que Opus iguala.

## 2026-11-10 — Se revierte v1.35.2 (aporte externo del PR #94)
- **Qué se decidió:** quitar del kit el cambio del PR #94 (párrafo «Contexto» del núcleo y el comentario del hook de
  contexto) que v1.35.2 había integrado. El núcleo y el hook quedan como en v1.35.1.
- **Razones:** el dueño no autorizó integrar aportes de terceros. El agente interpretó «fusiónalos si es necesario» (dicho
  sobre PRs abiertos) como permiso y lo integró tras council y gate; el council revisa calidad, no autoriza quién cambia
  el kit. Regla operativa desde hoy: un PR de alguien que no es el dueño no se fusiona ni se integra sin su «sí» expreso
  a ese PR en particular.
- **#48 se queda (decisión del dueño, 2026-11-10):** el PR #48 (v1.22.1, 2026-09-29), del mismo autor externo, sigue en
  el kit: evita que un perfil de Claude Code reciba el contexto de otro. Queda el desfase conocido: el núcleo nombra
  `~/.claude/contexto/` y el hook lee el `contexto/` del perfil activo. Sin `CLAUDE_CONFIG_DIR`, que es el caso de las
  máquinas del dueño, los dos apuntan a la misma carpeta; alinear el texto del núcleo, si se quiere, lo hace el dueño.

## 2026-11-23 — Council sobre integrar `kit-modelo-negocio` como excepción del dueño (PR #113)

**Rechazada por unanimidad** (tres familias: anthropic, codex, kimi). Razones: cambiar la regla después de ver los
resultados; las únicas mediciones con diseño fijado de antemano dan −9.0 y −1.2; costo mixto (caso 01 2.4× más caro,
caso 02 20% más barato). **Hallazgo que cambia el diseño:** el umbral de +15 era inalcanzable en esos casos (bases de
91.7 y 86.2: ni una entrega perfecta llegaba a +15); se corrige el criterio antes de volver a medir, no se salta.
**Vía acordada:** el PR sigue en borrador, la rama se conserva; los casos 01 y 02 pasan a ser de entrenamiento (GEPA y
verificación por código); la decisión se toma con un caso nuevo de varias sesiones, sin techo, ≥ 5 corridas por brazo,
skill y description congeladas antes, contando las no activaciones, con umbral alcanzable fijado antes de correr.
Revisión a más tardar el 2026-12-31; si da ≤ 0, se cierra el PR.

## 2026-11-23 — El dueño integra `kit-modelo-negocio` como experimental (excepción del dueño)

**Decidido por el dueño**, con el council del mismo día en contra (unánime). Se integra con las condiciones que el propio
council fijó como mínimo si el dueño insistía:
- **Experimental**: así lo dicen la skill y el CHANGELOG; no cuenta como estándar probado.
- **Criterio de retiro**: el caso dorado 03 (varias sesiones, sin techo, ≥ 5 corridas por brazo, skill y description
  congeladas antes, umbral alcanzable fijado antes de correr). Si da una diferencia ≤ 0 o sube el costo más de 50 % sin
  ganar puntos, la skill se retira del kit con un PR que la quite.
- **Revisión** a más tardar el 2026-12-31, con o sin caso 03.
- **No es precedente**: el congelamiento del 2026-08-29 sigue; esta entrada no abre una vía de excepción para otras
  adiciones. Evidencia y actas: `docs/pruebas/casos-dorados/modelo-negocio-0{1,2}/resultados.md`, entrada anterior.

## 2026-11-23 — Se retira `kit-modelo-negocio` (criterio de retiro cumplido)

Caso dorado 03 (Lumen, varias sesiones, 5 corridas por brazo, skill congelada): 87.27 con la skill y 87.27 sin ella
(Δ 0.0); la regla fijada al integrarla era retirarla con Δ ≤ 0. El brazo con la skill costó 28% menos y entregó menos
libros de Excel (2 de 5 contra 4 de 5). Tres casos, la misma señal: con Opus 5.5 y el kit actual, la skill no añade
calidad medible en estos encargos. Se quedan los casos dorados 01–03 como banco y la prueba de scripts de skills en
`verificar.sh`. Resultados: `docs/pruebas/casos-dorados/modelo-negocio-03/resultados.md`.

## 2026-11-23 — El dueño deja `kit-modelo-negocio` en el kit de forma permanente

**Decidido por el dueño**, después del retiro aplicado por el criterio prerregistrado (entrada anterior). La skill
vuelve como parte estable del kit (la otra skill en camino, `kit-entregables`, va en el PR #114). **Deja sin efecto el criterio de retiro**; no lo
cumple: en los tres casos dorados empató o quedó dentro del ruido (caso 01: −9.0 y +4.5 tras corregir; caso 02: −1.2
y +5.8; caso 03: 0.0). A su favor: iguala la calidad del kit sin ella, costó menos en los casos 02 y 03, y aporta la
verificación por código (`coherencia.py`, `revisar_pl.py`) y el método completo de modelo de negocio. El council del
2026-11-23 recomendó lo contrario; queda registrado. No abre una vía de excepción para otras adiciones bajo el
congelamiento. Las filas del banco de disparo pasan a 40-47 para no chocar con `kit-entregables` (31-39).

## 2026-11-24 — `kit-entregables` adoptada (v1.37.0, PR #114)
Decisión del dueño: integrar la skill y usarla en el día a día. Evidencia: A/B prerregistrados en casos sintéticos
nuevos en cada ronda (repo privado evals-entregables): v2 87→97/135 (cumple), v3 63→78/90, v4 75→81/90, v5 81→73
(perdió, revertida), v6 63→72/90, v7 72→80/90, v8 74→82/90, v9 16→73/90 (postmortem y PR/FAQ; la v8 no cargaba en esos
formatos). Gate de disparo tras unir con main v1.36.2: núcleo 21/21, 0 confusiones. Fuera de la tabla del núcleo: se
carga por su description. Qué aprendimos: lo que delata un texto de IA ya no es el vocabulario (<1 por 1,000 palabras)
sino la forma (negritas, viñetas con etiqueta, flechas, giros «No fue X. Fue Y.»); un chequeo mecánico que el agente
puede esquivar empeora el resultado (v5); el verificador debe recibir el texto por stdin para correr siempre.
Pendientes: la suma de descriptions (6,976) rebasa el aviso de 6,000; firma.py sale con 0 aunque «pasa» sea false.
Alternativa descartada: dejarla como plantillas sin skill (el A/B v9 muestra que sin la skill no se usa la estructura).

## 2026-11-26 — Alta de `kit-calculo` (experimental) y revisor de igualdades
**Qué:** skill de matemáticas y cálculos con desarrollo; `scripts/revisar_igualdades.py` (canónica en pi-harness spec 033;
aquí copia con el commit de origen en su cabecera). `kit-finanzas` usa el revisor con `--dinero`.
**Por qué:** errata real 233/64 con el resultado final correcto, y recurrencia medida: 7 erratas reales en 5 documentos de
3 materias en un acervo de 372 notas (`docs/pruebas/piloto-kit-calculo.md`). Lo verificaban solo los resultados.
**Alcance:** el dueño decidió (2026-11-26) que el kit cubre también matemáticas y estudio, no solo el trabajo del grupo
(«algo que sea para todo de matemáticas y cálculos»).
**Council (PR #124):** Anthropic y OpenAI «con cambios», Kimi «rechazada» por falta de recurrencia. Atendido: recurrencia
documentada, `saltadas` reportadas y en el checklist, coma ambigua no es error, «-3 = 2» se revisa, montos escritos
exactos en `--dinero`, lectura acotada, copia canónica declarada. Descartado: separar `instalar.sh` (no está en el diff).
**Criterio de retiro (experimental):** revisión el 2027-02-28. Se retira la skill (queda solo el script y la regla de
kit-finanzas) si en uso real no atrapa ninguna errata en 10 o más entregables matemáticos, o si más del 20 % de sus marcas
resultan falsas.

## 2026-11-26 — Alta de `kit-estudio` (experimental, por fases)
**Qué:** skill para aprender a fondo temas matemáticos/estadísticos. Fase 1, modo Guía (texto matemático + actividad
obligatoria + verificación simbólica con sympy). Fase 2, modo Tutor socrático (sondeo → plan → predecir/enseñar/comprobar
→ práctica adaptativa; registro de proposiciones en Obsidian), con medición propia antes de darlo por bueno.
**Por qué:** el dueño pidió llevar el kit al estudio con rigor de matemático. La evidencia dice que leer no basta
(Dunlosky 2013) y que la IA sin restricciones daña el aprendizaje posterior (Bastani, PNAS 2025): la guía obliga a
recordar. El revisor numérico dejaba sin verificar los pasos simbólicos (6,040 «saltadas» en el acervo de estudio).
**Evidencia de entrada:** piloto real (guía de Bühlmann: 21 pasos simbólicos verificados, la errata 233/64 reinyectada se
detecta); gate de disparo 21/21 y 12/12.
**Criterio de retiro:** revisión el 2027-02-28 junto con kit-calculo. Se retira si el dueño no la usa en al menos 3 temas
o si en uso se encuentra un paso marcado OK que esté mal (falso OK del verificador).
**Alternativa descartada:** ampliar kit-calculo: mezclaría resolver una cuenta con diseñar aprendizaje, y el gate mostró
que la frontera se separa limpia.
**Council (PR #125):** Anthropic y OpenAI «con cambios», Kimi «rechazada» (falsos OK en el verificador; evidencia de valor).
Falsos OK corregidos con regresiones. **No es precedente** (como kit-modelo-negocio). Condición para pasar de experimental
a estándar: A/B prerregistrado con el dueño en 3 temas nuevos, cinco problemas nuevos sin IA a 7 días, guía contra su
estudio habitual a igual tiempo, rúbrica fijada antes.

## 2026-12-01 — kit-estudio: capa visual y modo Tutor como borrador
El dueño pidió lo visual («soy alguien bastante visual») y continuar con la fase 2. La capa visual entra con evidencia de
uso (piloto de Bühlmann: Mermaid renderizado, figuras con los números del script, demo verificada en navegador, que
encontró un error de redondeo real). El modo Tutor entra como **borrador sin medir** dentro de la skill experimental: se
usa solo si se pide y comparte el criterio de adopción del A/B de 2026-11-26. No es precedente para meter protocolos sin
medir en skills estándar.

## 2026-12-01 — kit-calculo y kit-estudio pasan a estándar
El dueño decidió quitarles la etiqueta de experimental: «sí sirvieron, pero solo con el uso se van a ir mejorando». Deja
sin efecto los criterios de retiro del 2026-11-26 y el A/B como condición (igual que con kit-modelo-negocio el
2026-11-23). Evidencia de uso: guía de Bühlmann, guía del final y examen variante con 0 errores en sus rieles; disparo real
154/165 sin regresiones; línea base 10/14 igual que v1.37.0. El modo Tutor queda dentro de la skill sin medición propia:
se ajusta con las sesiones reales. Lo que el council pidió y sigue en pie: el verificador solo da OK con prueba simbólica.

## 2026-12-25 — `/ambicioso` entra como borrador (decisión del dueño)
**Qué:** comando manual que fija una meta 10 veces mayor, algo que no se puede romper y una prueba, y lo ejecuta. **Por qué:** pedido del dueño; prueba
exploratoria chica a favor en un problema de velocidad y en uno abierto, sin diferencia al simplificar. **Council** (OpenAI, Moonshot y Anthropic, por separado):
«aprobada con cambios»; se aplicaron los dos (`disable-model-invocation: true`, para que solo lo invoque una persona, y el conteo del README).
**Retiro:** si en sus tres primeros usos reales no supera al pedido normal en ninguno. **Descartado:** dejarlo siempre activo en Ultron. No es precedente
para el congelamiento.

## 2026-12-28 — `/cierre` con programa: comprobar siempre, subir solo con permiso
**Qué:** lo mecánico del cierre pasa a `scripts/cierre.py` (spec 002). Comprueba contra el servidor y, si la persona lo autoriza, sube; lo que no puede entrar a su rama se respalda
en `refs/respaldo/` del mismo repositorio privado. **Por qué:** la revisión previa al push cuidaba la rama y, de paso, impedía respaldar.
**Council** (Anthropic y Moonshot, por separado; Google no terminó en 30 min): «aprobada con cambios». Se aplicó todo lo que bloqueaba: subir pasa a ser permiso explícito
(`kit-chema.subir`), porque el dueño lo autorizó para él y no para quien instala el kit; y `anti-secretos.sh` se copia siempre, porque sin él el cierre fallaba. También: a su rama
va solo lo que se nombra, halla la sesión en Claude Code y sale el «rastro» de la última sesión, que los dos señalaron como accesorio.
**Descartado:** adivinar en qué repositorios trabajó la sesión para subirlos (duró una hora: un `git pull` bastaba para publicar lo que otra sesión dejó a medias); subir
archivos sin commit; integrar con rebase lo que subió otra máquina (se construyó, y cuatro ataques prosperaron por ahí); ramas de respaldo visibles (un repo con
147 ramas locales se vuelve ilegible); un gancho que suba en cada commit (sin compuerta ni permiso).
**Costo aceptado:** 980 líneas densas y dos archivos de pruebas. **Se revisa** si en tres meses `cierre.py` pide más de tres arreglos o nadie fuera del dueño lo autoriza.

## 2026-12-28 — Atacar antes de la primera corrida real entra como borrador
**Qué:** paso de kit-codigo para lo que no se puede deshacer, o corre solo y escribe fuera de su carpeta. **Por qué:** en el piloto (`scripts/cierre.py`) nueve rondas encontraron al menos 100
fallas con todas las pruebas en verde (la tercera se leyó incompleta). **Council** (Anthropic y Moonshot, por separado; Google no terminó en 30 min): «aprobada con cambios» como borrador; se aplicaron los dos,
acotar cuándo aplica y poner tope a las rondas. **Descartado:** la aceptación escrita por otro agente antes de ver el código (2 defectos en 48 pruebas) y sembrar errores (5 huecos
en 80 siembras): encontraron menos. **Retiro:** si en sus tres primeros usos no encuentra nada que las pruebas no vieran.

## 2026-12-28 — `/ambicioso`, primer uso real
**Encargo:** «mejorar mi entorno de trabajo»; de ahí salieron el `/cierre` con programa y la regla de atacar antes. **Qué aportó el comando:** obligó a medir primero (30 de 34
cierres dejaban commits sin subir y nadie lo sabía) y a comprobar en la máquina real. **Qué costó:** una sesión larga y siete rondas de ataque. No hubo una corrida igual con el
pedido normal, así que no se puede decir que ganó; cuenta como el primero de los tres usos y lo juzga el dueño.

## 2026-12-29 — La ficha para todos los programas, y comprobaciones con evidencia de fuera
**Qué:** seis cambios de una investigación sobre skills y comandos (detalle en CHANGELOG, «Sin publicar»).
- **Ficha dentro de `AGENTS.md`, y `CLAUDE.md` solo con `@AGENTS.md`.** [Claude Code](https://code.claude.com/docs/en/memory.md) lee solo `CLAUDE.md` si están los dos; pi toma el
  primero que halla y `AGENTS.md` va antes. **Descartado:** que `CLAUDE.md` importe y además agregue lo que falte (la propuesta original): pi no vería lo agregado.
- **Solo lo no deducible y órdenes directas.** Estos archivos no dieron mejora general y sí más de 20 % de costo ([2602.11988](https://arxiv.org/abs/2602.11988)); una regla directa se cumplió
  78.0 % y la condicional 64.2 % ([2611.04367](https://arxiv.org/abs/2611.04367), una sola regla).
- **Referencias muertas como aviso.** En 732 corridas ningún agente reparó el archivo viejo ([2611.09802](https://arxiv.org/abs/2611.09802)). **Descartado:** bloquear o cambiar el código de
  salida ([2611.29916](https://arxiv.org/abs/2611.29916): cerca de 5 % de rutas no se halla y solo 2.2 % es error real), y avisar de todo nombre suelto (64 de 65 falsos en fichas reales).
- **Finanzas, presentaciones y datos.** Evidencia del problema, no del remedio: [MBABench-2.0](https://arxiv.org/abs/2610.31711), [DeskEval-Slides](https://arxiv.org/abs/2612.31455),
  [FrontierCowork](https://arxiv.org/abs/2611.41685), [GDP.xlsx](https://arxiv.org/abs/2611.17766) y [StatValidBench](https://arxiv.org/abs/2612.26972).
- **`onFailure: "block"` en `sello-push`.** No estorba a quien no usa el sello: el instalador solo lo registra con `KIT_GATE=s`, y por plugin corre junto a `anti-secretos`, que ya bloquea en
  los mismos casos. **Costo aceptado:** si se borra el archivo del gancho y no su entrada en `settings.json`, se bloquea todo `Bash`. **Descartado:** cerrar también ante un error interno
  del gancho: ese camino es fail-open a propósito (spec del gate) y deja rastro.

**Descartado también:** la frase «el código manda sobre el documento» en el núcleo, porque la evidencia está en disputa ([2610.30571](https://arxiv.org/abs/2610.30571) a favor,
[2612.33355](https://arxiv.org/abs/2612.33355) sin efecto). **No se tocó** el núcleo ni ninguna description. **Se revisa** si en uso real menos de 8 de cada 10 avisos de la ficha son ciertos.

## 2026-12-31 — Alta de `kit-documentacion` (experimental)

**Por qué kit-documentacion.** De 99 proyectos revisados, muchos no tenían README o citaban archivos que ya no existen, y dos fichas de agente costaban miles de tokens en cada conversación.
- **Decidido:** medir primero, correr antes de escribir, un solo lugar por dato y probar con un lector sin contexto. Un programa barato encuentra lo falso; el modelo escribe lo mínimo.
- **Descartado:** cuatro carpetas de Diátaxis o arc42 completo para repos chicos, y publicar una nota promedio que esconda fallas.
- **Límite:** que un agente entienda el documento no prueba que una persona lo entienda.
- **Criterio de retiro:** 2027-02-28. Se queda si se usó en tres proyectos y en al menos dos alguien que no estuvo (persona, o agente sin contexto) logró lo que venía a hacer sin leer el código. Si no, se queda solo `docs.py`.
- **Council (Opus y GPT; Kimi sin cuota), con cambios, ya hechos:** el programa daba por buenas órdenes que no revisaba (`make`, `python -m`, títulos como «Instalación») y archivos que no están en git; las plantillas se enlazaban mal en su
  propio destino; faltaba advertir que una copia no aísla; `kit-redaccion` seguía reclamando «documenta X».
- **Presupuesto:** la suma de descriptions pasa de 8,106 a 8,858 caracteres (el aviso de 6,000 ya estaba rebasado) y el núcleo de 137 a 138 renglones. No sale nada a cambio: lo paga el margen de 150 del núcleo.

## 2026-12-31 — Alta de `kit-ux` (experimental)

**Por qué.** El dueño quiere una skill de diseño propia, para no depender de externas. La vara fue alta a propósito: hay una publicada que se retiró porque empeoraba lo que hacía el modelo solo.
- **Cómo se midió.** Páginas hechas por el mismo modelo con y sin skill; jueces de tres familias, por pares, en los dos órdenes y sin nombres; un programa ajeno (axe) para accesibilidad. La regla se escribió antes de generar nada.
- **La versión 1 perdió:** 4 a 7 en preferencia contra no usar skill y 1 a 12 en lectura. Pedía letra de 14–15 px y renglones apretados. **No se publicó.** Se corrigió una vez y el veredicto se dio con doce encargos nuevos, escritos por otro modelo.
- **La versión 2:** 10 a 1 en servir para la tarea contra no usar skill (p = 0.016) y 9 a 2 contra frontend-design (p = 0.019; cambio de signo sobre el margen de votos). Ese era criterio secundario; el principal era la preferencia. En preferencia va arriba contra las tres (7 a 2, 7 a 4, 7 a 4) **sin llegar al 9 de 12 que pedía la regla**. Contra
  frontend-design pierde 0 a 12 en carácter propio, y en acabado fino pierde contra las dos externas (3 a 7 y 2 a 8). Por eso entra como experimental y lo dice en su última sección; los ocho criterios y los votos, en `docs/pruebas/kit-ux-2026-12-31.md`.
- **Aprendido:** una skill de diseño con números de densidad empuja al modelo a apretar. Lo que ayudó fue decidir qué va primero, dejarlo abierto y poner la idea propia una sola vez, dentro de lo que se usa.
- **Dependencia:** `ojo.py` necesita un navegador de la familia Chromium (Chrome, Chromium, Brave o Edge). Es la segunda excepción a «sin dependencias», después de sympy, y vale la pena: lo que mide solo existe en la página dibujada. Sin él lo dice y sale con 3; sus pruebas
  se saltan en una máquina sin navegador, pero en el CI fallan, para que un «pasa» nunca quiera decir «no corrió».
- **Criterio de retiro:** 2027-02-28, con ocho pares a ciegas ya hechos (cuatro contra no usar skill y cuatro contra frontend-design), que elige el dueño. Con 7 u 8, se queda: por azar pasaría 3.5 % de las veces. Con 4 o menos se retira y queda
  solo `ojo.py`. Con 5 o 6 sigue experimental hasta usarse en tres trabajos reales sin rehacer la página. Antes decía 6 de 8, que por azar pasa 14.5 %; se cambió antes de que el dueño viera los pares.
- **Council (Opus y GPT; Kimi sin cuota), con cambios, ya hechos:** `ojo.py` no veía el defecto que hundió a la primera versión, daba por buena una página vacía y se saltaba el tema oscuro si solo cambiaba en pantallas anchas; `verificar.sh` decía «pasa»
  sin haber corrido las pruebas; la tabla se leía como si todo estuviera probado.
- **Presupuesto:** la suma de descriptions pasa de 8,858 a 9,457 caracteres (el aviso de 6,000 ya estaba rebasado) y el núcleo de 138 a 139 renglones de 150.
- **Descartado:** un catálogo grande de estilos y paletas. La evidencia publicada dice que la documentación exhaustiva casi no ayuda (+0.7 puntos contra +19 a +21 de las compactas).
