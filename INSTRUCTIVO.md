# Instructivo del Kit Chema

Esta guía explica qué es cada pieza del kit, dónde queda instalada y cómo darte
cuenta de que está funcionando. No es la guía de cómo escribir peticiones —eso
está en `COMO-PEDIR.md`—; aquí el objetivo es otro: reconocer las piezas y
tener señales claras para saber si el kit está activo o si algo no cargó.

El kit tiene tres tipos de pieza. El **núcleo** son las reglas universales que
Claude aplica en toda conversación. Las **skills** son playbooks de dominio que
se activan solos cuando la tarea los necesita. El **hook** es una regla que se
cumple siempre porque la ejecuta la máquina, no depende de que Claude la
recuerde. A eso se suman el **contexto** (empresa y personal, tus datos) y `COMO-PEDIR.md`
(para ti, no para Claude).

## 1. Mapa del kit

Todo se instala bajo `~/.claude/` cuando corres `./instalar.sh`. Esta es cada
pieza, dónde queda y cómo notas que actúa.

| Pieza | Dónde queda instalada | Cuándo actúa | Cómo saber que funciona |
|---|---|---|---|
| **Núcleo** (`nucleo/CLAUDE.md`) | `~/.claude/CLAUDE.md`, dentro de una sección marcada | Siempre, en toda conversación | Pides un deck y Claude pregunta audiencia y objetivo antes de empezar; propones una idea y te dice qué le preocupa antes de ejecutarla |
| **kit-presentaciones** | `~/.claude/skills/kit-presentaciones/` | Deck, láminas, pptx o informe con audiencia | Claude define audiencia, objetivo y narrativa antes de tocar el diseño |
| **kit-diseno** | `~/.claude/skills/kit-diseno/` | Página, tablero, cartel, logotipo o escena 3D que deba verse bien, o un estilo con nombre (Bauhaus, suizo, mexicano…) | Claude te enseña tres ideas en imagen y espera a que escojas; termina esa, con logotipos reales y fotos, y recuerda tu gusto para la siguiente. |
| **kit-analisis-datos** | `~/.claude/skills/kit-analisis-datos/` | Analizar o explorar datos: CSV, Excel, ventas, métricas, dashboards | Claude comenta la calidad del dato (huecos, periodo) antes de sacar conclusiones y separa el hecho de la interpretación |
| **kit-research** | `~/.claude/skills/kit-research/` | Investigar con fuentes: comparativas, mercado, normativa | Cita con URL y fecha, cruza dos fuentes independientes y marca lo que viene de una sola |
| **kit-codigo** | `~/.claude/skills/kit-codigo/` | Escribir, modificar o revisar código y scripts | Lee el código existente antes de escribir, corre lo que hizo con datos reales y no deja archivos de prueba sueltos |
| **kit-propuestas** | `~/.claude/skills/kit-propuestas/` | Redactar o evaluar una propuesta o decisión; palabra `council` | Estructura problema / opciones / costos / recomendación / reversión; con `council` corre un panel con veredicto |
| **kit-finanzas** | `~/.claude/skills/kit-finanzas/` | Cotización, presupuesto, proyección, margen, costos | Lista los supuestos aparte, recalcula cada cifra y entrega las proyecciones con escenarios, no con un número único |
| **kit-automatizacion** | `~/.claude/skills/kit-automatizacion/` | Automatizar un proceso: cron, integración, bot, flujo que corre solo | Define disparador, entradas y salidas antes de construir y deja escrito cómo apagarlo |
| **kit-redaccion** | `~/.claude/skills/kit-redaccion/` | Correo, minuta/acta, memo, comunicado, documentación, estatus informativo | Claude estructura el correo con un pedido claro, o la minuta con acuerdos/responsables/fechas, en vez de prosa suelta |
| **kit-documentacion** | `~/.claude/skills/kit-documentacion/` | «¿La documentación está al día?», «revisa el README» | Un programa dice qué enlaces y archivos ya no existen y qué decisiones son posteriores al README; con eso Claude lo corrige y te dice qué no probó. Para escribir uno, pídelo sin más. |
| **kit-orquestacion** | `~/.claude/skills/kit-orquestacion/` | Repartir trabajo entre varios agentes: barridos, auditorías, "ultracode", varios ángulos | Antes de lanzar agentes, Claude declara quién lee y quién escribe, cuántos agentes y cómo se verifica — o explica por qué no conviene repartir |
| **kit-modelo-negocio** | `~/.claude/skills/kit-modelo-negocio/` | Diseñar, evaluar o actualizar un modelo de negocio: canvas, segmentos, mapa de empatía, P&L del modelo | Propone varias hipótesis y las revisa con `coherencia.py`; antes de entregar corre `economia_unitaria.py`, `revisar_promesas.py` y, si hay Excel, `revisar_pl.py` (en pi, la compuerta de verificadores lo exige) |
| **kit-entregables** | `~/.claude/skills/kit-entregables/` | Estructura de un entregable según su objetivo (one-pager, brief, estatus, informe de decisión, discurso, exposición, postmortem, PR/FAQ, académico) y sin relleno de IA | Antes de entregar corre `firma.py --estructura <e> -` con el texto (y el encargo tras `=== INSUMO ===`): revisa secciones, cifra en el arranque, huecos, fechas inventadas y, con `muletillas.sh`, el relleno |
| **Subagentes** (`agents/`) | `~/.claude/agents/` | Cuando Claude delega: verificar cifras, evaluar en council, leer un entregable como su destinatario, o integrar varios veredictos | Pides verificar un análisis y corre `verificador` (Sonnet) en vez del modelo principal; antes de mandar un deck, `lector-fresco` reporta qué no se entiende; tras un council, `sintetizador` integra los veredictos |
| **Contexto** (`contexto/*.md`: empresa y personal) | `~/.claude/contexto/` (cada plantilla solo se instala si no existe) | Antes de cualquier trabajo sustantivo | Claude usa tu tono, glosario y marca sin que se lo repitas cada vez |
| **Hook de contexto** (`hooks/kit-chema-contexto.sh`) | `~/.claude/hooks/` más una entrada `SessionStart` en `settings.json` (se instala por defecto) | Al abrir o reanudar cada sesión, antes del primer turno | Al iniciar una conversación nueva Claude ya conoce tu empresa, tono y proyectos sin que pegues nada; si te pregunta datos que están en `~/.claude/contexto/`, el hook no cargó (revisa la entrada `SessionStart` en `settings.json` y que exista `python3`). Si defines `CLAUDE_CONFIG_DIR`, el hook lee `$CLAUDE_CONFIG_DIR/contexto/` y nunca `~/.claude/contexto/`: en cada perfil inyecta solo la carpeta de ese perfil |
| **Hook anti-secretos** (`hooks/anti-secretos.sh`) | `~/.claude/hooks/` más una entrada `PreToolUse` en `settings.json` (opt-in) | Justo antes de un `git commit` que Claude ejecuta (solo dentro de Claude Code) | Intenta commitear un archivo con una clave y el commit se bloquea con un aviso del kit |
| **Hook rutas-fantasma** (`hooks/rutas-fantasma.sh`) | `~/.claude/hooks/` más una entrada `PreToolUse` (`Read\|Write\|Edit`), por defecto | Antes de leer o escribir una ruta | Una ruta de otro entorno que aquí no existe (`/home/user`, `/mnt/user-data`) se bloquea en vez de fallar a medias |
| **Hook backstop-cierre** (`hooks/backstop-cierre.sh`) | `~/.claude/hooks/` más una entrada `Stop` (opt-in, `KIT_BACKSTOP=s`) | Al terminar un turno con trabajo real sin cerrar | Claude no termina la sesión con `CONTINUAR.md` rancio: el hook le pide cerrar antes |
| **Hook sello-push** (`hooks/sello-push.sh`) | `~/.claude/hooks/` más una entrada `PreToolUse` (opt-in, `KIT_GATE=s`; se activa por repo con `sello-push.sh activar`) | Antes de un `git push` en un repo con el gate activo | El push sin sello de revisión se bloquea; `/revisar-antes-de-subir` produce el sello |
| **COMO-PEDIR.md** | Se queda en el repo; no se instala en `~/.claude/` | Cuando tú redactas una petición | No cambia el comportamiento de Claude: te ayuda a ti a pedir mejor (anatomía de la petición, plantillas, palabras clave) |

Las once skills viven en `~/.claude/skills/` y Claude elige cuál usar por su
`description`: no tienes que nombrarlas, basta con describir la tarea.

Una nota sobre ese mecanismo: el listado de skills que Claude ve tiene un
presupuesto global (~16,000 caracteres sumando todas las skills instaladas, del
kit y ajenas); al rebasarlo, algunas skills se vuelven invisibles sin aviso. Las
del kit suman ~7,000 (2026-11-24; ya pasan el aviso de 6,000) y `verificar.sh` vigila que esa suma no
engorde, pero si un día una skill deja de dispararse, sospecha primero de
cuántas skills tienes instaladas en total, no solo de las del kit.

**Ojo con el nombre de los subagentes según la vía de instalación:** por
`instalar.sh` se invocan por su nombre pelón (`verificador`); instalados como
plugin quedan con prefijo (`kit-chema:verificador`). El núcleo usa el nombre
pelón porque `instalar.sh` es la vía por defecto.

## 2. Señales de que está funcionando

La prueba más rápida es pedir un trabajo normal y ver si Claude cambia su forma
de trabajar. Cada fila es una señal de que sí, y su señal de alarma cuando no.

- **Deck.** Pides una presentación y Claude pregunta para quién es y qué debe
  lograr antes de escribir la primera lámina. Si arranca a diseñar sin preguntar
  la audiencia, el núcleo no está cargado en este `~/.claude/`.
- **Cotización o números.** Pides una cotización y Claude lista los supuestos
  aparte y recalcula las cifras. Si te devuelve un número solo, sin supuestos ni
  escenarios, `kit-finanzas` no disparó.
- **Tu propia idea.** Propones una decisión y Claude te responde qué está bien,
  qué le preocupa y qué haría él, antes de ejecutar. Si dice "perfecto" y la hace
  tal cual —sin que tú dijeras `hazlo directo`—, la evaluación crítica del núcleo
  no está activa.
- **Council.** Escribes `council` y Claude corre un panel de evaluadores con un
  veredicto (aprobada / con cambios / rechazada). Si ignora la palabra y entrega
  sin panel, `kit-propuestas` o el núcleo no cargaron.
- **Datos.** Pides analizar un Excel y Claude comenta primero la calidad del dato
  (filas vacías, rango de fechas, unidades) y luego concluye. Si salta directo a
  conclusiones bonitas, `kit-analisis-datos` no disparó.
- **Research.** Pides investigar y las afirmaciones que importan traen URL y
  fecha, con lo dudoso marcado como de una sola fuente. Si te da afirmaciones
  sueltas sin de dónde salieron, `kit-research` no disparó.
- **Código.** Pides un script y Claude lo corre con datos reales y limpia lo
  temporal antes de decir que quedó. Si dice "listo" sin haberlo ejecutado o deja
  archivos de prueba tirados, revisa `kit-codigo`.
- **Contexto.** Mencionas un trabajo para la empresa y Claude usa tu tono y tu
  glosario sin que se lo repitas. Si pregunta cosas que ya están en
  `CONTEXTO-EMPRESA.md`, ese archivo está vacío o no lo está leyendo.
- **Terminado significa verificado.** Al cerrar, Claude te reporta lo que quedó
  fuera o lo que no pudo comprobar, no solo un "listo" a secas.
- **Contexto al arrancar.** Abres una conversación nueva y Claude ya trae cargado
  tu contexto de empresa, personal y base de conocimiento sin que lo pegues, porque
  el hook `SessionStart` lo inyecta al iniciar la sesión. Si arranca sin saber quién
  eres ni tu empresa —o pide datos que ya están en `~/.claude/contexto/`—, el hook
  no cargó: revisa que `settings.json` tenga la entrada `SessionStart` y que exista
  `python3` (sin él el hook sale sin romper la sesión, pero no autocarga nada).
- **Hook anti-secretos.** Intentas commitear un archivo con una clave o token cuando Claude ejecuta el commit por ti y el commit se detiene con un mensaje del kit (no protege commits hechos a mano fuera de Claude Code). Si el commit pasa sin avisar, el hook no está instalado; actívalo con `KIT_HOOKS=s ./instalar.sh`.

Si no ves ninguna de estas señales en una conversación nueva, lo más probable es
que el kit no esté instalado en este `~/.claude/`, o que estés en claude.ai web
(ver la sección siguiente).

## 3. Uso en claude.ai web

claude.ai en el navegador no lee tu carpeta `~/.claude/`, así que el kit no se
instala solo. Pero las skills sí tienen vía real en la web —con disparo
automático por description, como en Claude Code—; lo que no viaja es el núcleo
y los hooks.

- **Skills (vía real, con disparo automático):** en claude.ai ve a Settings →
  Capabilities y activa "Code execution" y "File creation"; luego, en Skills,
  sube un `.zip` de la carpeta de la skill (por ejemplo, comprime
  `skills/kit-codigo/` con su `SKILL.md` dentro: `zip -r kit-codigo.zip
  skills/kit-codigo/`). La skill se activa sola por su description, igual que
  en Claude Code. En planes Team/Enterprise, el dueño de la organización puede
  aprovisionarlas a toda la empresa de una vez (Organization settings →
  Skills). El paso a paso vigente manda en la doc oficial —el flujo es de
  Anthropic y puede cambiar—:
  https://support.claude.com/en/articles/12512198-creating-custom-skills
- **Núcleo y contexto:** eso no viaja (en la web no hay `CLAUDE.md` ni hooks).
  Copia el contenido de `nucleo/CLAUDE.md` como instrucciones del proyecto y
  pega al final tus archivos de `contexto/` (ya rellenados).
- **Council:** corre en secuencial, no en paralelo (en la web no hay
  subagentes). El panel funciona igual, un evaluador después de otro; espera
  que tarde un poco más.
- **Hook:** no aplica en la web (no hay `git` local que interceptar). La regla
  de no filtrar credenciales sigue como consejo en el núcleo, pero sin el
  bloqueo automático que da el hook en tu equipo.

## 4. Actualizar el kit

Para traer la última versión, dentro de la carpeta del repo:

```bash
git pull && ./instalar.sh
```

El instalador es no destructivo. Solo reemplaza dos cosas: la sección del núcleo
marcada entre `<!-- kit-chema:inicio -->` y `<!-- kit-chema:fin -->` dentro de tu
`~/.claude/CLAUDE.md`, y las carpetas `skills/kit-*`. Lo que tú hayas escrito en
tu `CLAUDE.md` fuera de esos marcadores no se toca, y tu
las plantillas de `contexto/` se respetan si ya existen. Antes de reescribir la sección del
núcleo, guarda un respaldo de tu archivo anterior en `~/.claude/CLAUDE.md.pre-kit-chema.bak`,
por si necesitas volver atrás.

Después de actualizar puedes comprobar que el kit cumple sus límites con
`bash verificar.sh`: imprime una línea `OK` o `FALLA` por chequeo y sale con
código 0 si todo pasó.

## 5. Instalación como plugin de Claude Code

Desde v1.2 el kit se puede instalar de dos formas, y ambas funcionan:

- **(A) Como plugin de Claude Code.** Dentro de Claude Code:
  `/plugin marketplace add chemaw8/claude-kit-chema` y luego
  `/plugin install kit-chema@kit-chema`. El plugin empaqueta las **11 skills**, los
  subagentes, los comandos y los **cinco hooks** (contexto, anti-secretos, rutas-fantasma,
  backstop-cierre y sello-push; el último solo actúa en repos con el gate activo).
  Con el plugin, las skills se invocan con namespace
  (`/kit-chema:kit-codigo`, `/kit-chema:kit-presentaciones`, etc.), pero el
  auto-disparo por descripción no cambia: describes la tarea y Claude elige la
  skill sola, igual que en la vía B.
- **(B) Con `git clone` + `./instalar.sh`.** La vía de siempre; instala el kit
  completo de una vez y sigue soportada para todo.

El plugin **no** incluye el núcleo. Un `CLAUDE.md` en la raíz de un plugin no se
carga como contexto de proyecto —es un hecho de la doc oficial de Claude Code:
*"A CLAUDE.md file at the plugin root is not loaded as project context"*—, así
que las reglas universales tienen que vivir en `~/.claude/CLAUDE.md`. Por eso el
diseño es híbrido: el plugin aporta lo que sí puede empaquetar (skills, subagentes, comandos y hooks) y
el núcleo se instala aparte. Tras instalar el plugin, añade el núcleo con
`./instalar.sh` (o pegando `nucleo/CLAUDE.md` al final de tu `~/.claude/CLAUDE.md`)
y deja las plantillas de contexto con el slash command `/kit-chema:init-contexto`,
que copia `contexto/*.md` a `~/.claude/contexto/` solo si no existen.

Señal de que el plugin cargó: `/plugin` lo lista como `kit-chema` habilitado, y
al escribir `/kit-chema:` aparecen las skills en el autocompletado.

## 6. Para IT (a futuro)

Cuando el kit se despliegue a toda la empresa, Claude Code trae una vía oficial
que no depende de que cada persona corra el instalador: un `CLAUDE.md` de
política gestionada —la clave `claudeMd` en `managed-settings.json`, o
`/etc/claude-code/CLAUDE.md` en Linux— se carga antes que los archivos de usuario
y de proyecto y no puede desactivarse por configuración individual. Es el camino
para imponer un estándar de uso de IA a toda la organización, complementado con
las skills (que se distribuyen igual) y los hooks para lo no negociable. El
detalle técnico, con fuentes oficiales, está en
`investigacion/reporte-mejores-practicas.md`.
