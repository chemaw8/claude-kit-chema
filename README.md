# Kit Chema

Kit Chema es un paquete distribuible de instrucciones para agentes de IA que
produce respuestas consistentes, específicas y verificables para cualquier
persona de Innovattia, sin depender de la configuración personal de nadie.

Nació para Claude Code y hoy trabaja con cuatro familias. En pi, con 64
peticiones de prueba, cargaron la skill que tocaba Kimi en 63, GPT en 62, Gemini
en 61 y Claude en 59 (2027-01-01; una corrida por familia, y las diez que
fallaron, repetidas tras corregir la prueba). Hasta ese día el repositorio se
llamó `claude-kit-chema`; las direcciones viejas siguen funcionando.

## Qué es

El kit ataca cinco dolores concretos al trabajar con un agente: respuestas
genéricas que ignoran el contexto de la empresa, supuestos que asume en vez de
consultar, inconsistencia entre sesiones (cada conversación repite
errores ya corregidos), complacencia ("yes sir" ante propuestas débiles) y
contaminación del código generado por IA (duplicados, residuos, estilos
mezclados). Además de las instrucciones para el agente, incluye una guía para que
la persona que pide aprenda a pedir mejor (`COMO-PEDIR.md`).

La arquitectura tiene tres piezas: un núcleo corto que carga siempre con lo
universal, skills de dominio que cargan solo cuando la tarea las necesita, y
hooks que convierten en mecanismo determinista las reglas que no admiten
excepción.

## Qué hace bien — con la medición, no con la promesa

Lo que distingue a este kit de una colección de instrucciones bien redactadas es
que **cada afirmación de abajo está medida**, y las mediciones se vuelven a correr
cuando algo cambia.

**1. Las skills se disparan cuando deben, y bajo competencia real.**
El banco de disparo son 27 peticiones escritas como las diría un colega no
técnico, sin nombrar la skill. Juzgadas por un agente de contexto fresco que solo
ve los pares nombre+descripción: **27/27, incluidas las 7 fronteras** entre
dominios vecinos (correo↔propuesta, informe↔deck, código↔automatización). Y no en
laboratorio: con las **70 skills** que compiten de verdad en la máquina, no solo
las del kit. En uso real, las skills del kit son el **51% de todas las
invocaciones** (119 en 60 días).

**2. El que verifica el trabajo está verificado.**
Un juez que nadie midió produce un "listo" falso con sello de calidad. El de este
kit se mide contra entregables cuyo veredicto ya se conoce: **28/28, cero falsos
positivos** — incluidas 12 trampas escritas por agentes adversarios con el encargo
explícito de colar trabajo malo (memorias de cálculo fiscal inventadas,
"recomendaciones condicionadas" con condiciones huecas, bandas estadísticas que
cumplen la letra del criterio y fallan el fondo).

**3. El council no es teatro.**
Un panel que siempre encuentra algo no es riguroso, es decorativo. Éste corre con
evaluadores independientes y ciegos entre sí, con un mandato que declara "sin
hallazgos relevantes" como respuesta válida. Evidencia de que muerde: **rechazó
por unanimidad una skill que el propio autor propuso** (v1.12) y reubicó su valor
en el núcleo; y en v1.14 obligó a corregir una cifra que sesgaba una decisión.

**4. El estado del trabajo no se pierde entre sesiones.**
`CONTINUAR.md` cumple un contrato mínimo (dónde vamos, siguiente paso ejecutable,
cómo retomar, bloqueadores) con una **ancla de git** —`commit <hash> (rama <rama>)`—
que delata cuando el estado escrito ya no describe la realidad. Desde v1.19.4 el ancla
lleva la rama, porque un hash solo es comparable dentro de la suya: si el `CONTINUAR`
viaja a otra rama (un rebase que trae el de `main`), el helper **se abstiene y lo dice**
en vez de inventar un "rancio" que sería falso para siempre. Un veredicto falso enseña a
no creerle al aviso, que es lo único que el aviso tiene. La rotación del detalle viejo a
la bitácora **verifica línea por línea que nada se pierde** y aborta sin tocar nada si
algo se perdería.

**5. Sabe cuándo NO hacer algo.**
`DECISIONES.md` registra lo descartado y por qué. Cinco propuestas razonables de
mejora se midieron y se descartaron con datos, en vez de acumularse: el kit crece
solo cuando la evidencia lo pide.

**6. Los proyectos tienen estructura, no la improvisación de cada sesión.**
Desde v1.16, `kit-codigo` trae el **estándar de estructura de proyectos**
(`estandar-proyectos.md` + 3 plantillas): una feature que va a cruzar sesiones y
toca lógica de negocio abre `specs/NNN-nombre/` — requisitos numerados y
verificables, plan con la alternativa descartada, tareas con "Hecho cuando:" —
**antes** del código. Un fix de una línea sigue con plan corto, y en un proyecto
muy chico se pregunta, no se impone. Entró como manda el punto 5: council de
cinco evaluadores (aprobada con cambios, hallazgos verificados contra disco), y
su parte de núcleo sigue **fuera** hasta que el piloto la gane con datos.

## Instalar todo con un comando

En Linux con pacman, apt o dnf, abre una terminal como tu usuario normal (no con
sudo). Necesitas conexión a internet y `curl` para descargar el asistente:

```bash
curl -fsSL https://raw.githubusercontent.com/chemaw8/kit-chema/main/entorno/instalar.sh | bash
```

El perfil `colega` prepara paquetes base, uv, Claude Code y el kit en
`~/Trabajo/proyectos/kit-chema`; ofrece pi 1.11.0 como opción (solo en el perfil colega; pide Node ≥ 22.19.0, igual que el perfil completo, cuyo entorno instala pi). El perfil
`completo` además pide tu repositorio `dueño/repo`, guía el login de GitHub y
entrega el control a su `asistente.sh` en `~/Trabajo/proyectos/claude-entorno`.
No incluye una lista pública de repos privados.

Para revisar el plan sin cambiar nada, sustituye el final `| bash` por
`| bash -s -- --perfil colega --dry-run`. Con `--si` no pregunta: usa `colega`
si no indicas perfil, omite pi y deja pendientes los logins que falten. Para
`--perfil completo --si` es obligatorio `--entorno dueño/repo`;
`--con-proyectos` se transmite a ese asistente. Sin `--si`, las respuestas se
leen de la terminal, no de la tubería.

El plan anuncia sudo antes de instalar paquetes; npm y uv se instalan sin sudo
en tu usuario. En pacman también actualiza el sistema. Repetirlo conserva tus
repos existentes (no hace pull) y tu contexto. Termina con un semáforo y el
comando de arreglo de cada pendiente; no declares éxito si aparece un ✗.
Prueba aislada, sin red ni sudo real: `bash entorno/test-instalar.sh`.

## Dos formas de instalar

Hay dos vías y ambas funcionan; elige una:

- **(A) Como plugin de Claude Code** — la más cómoda si usas Claude Code. Trae
  las skills, los subagentes, los comandos y los hooks; el núcleo se añade en un paso corto aparte.
- **(B) Con `git clone` + `./instalar.sh`** — instala todo el kit de una vez
  (núcleo, skills, plantillas de contexto y el hook de contexto por defecto; el
  hook anti-secretos es opcional). Es la vía de siempre y sigue viva.

## (A) Instalación como plugin de Claude Code

Desde v1.2 el kit se distribuye también como plugin. El plugin empaqueta las
15 skills de dominio, los 4 subagentes, los 8 comandos y los 5 hooks (contexto,
anti-secretos, rutas-fantasma, backstop-cierre y sello-push, que solo actúa en repos
con el gate activo). Dentro de Claude Code:

```
/plugin marketplace add chemaw8/kit-chema
/plugin install kit-chema@kit-chema
```

Con el plugin instalado, las skills se invocan con namespace —por ejemplo
`/kit-chema:kit-codigo` en vez de `kit-codigo`— pero el auto-disparo por
descripción sigue igual: describes la tarea y Claude elige la skill sola.

El plugin **no** trae el núcleo. Un `CLAUDE.md` en la raíz de un plugin no se
carga como contexto (doc oficial de Claude Code: *"A CLAUDE.md file at the
plugin root is not loaded as project context"*). Por eso el núcleo se instala
aparte, en `~/.claude/CLAUDE.md`, con cualquiera de estas dos opciones:

- Corre `./instalar.sh` desde un clon del repo: instala el núcleo entre
  marcadores sin pisar tu `CLAUDE.md`. Puedes responder "no" al hook, porque el
  plugin ya lo trae.
- O pega a mano el contenido de `nucleo/CLAUDE.md` al final de tu
  `~/.claude/CLAUDE.md`.

Las plantillas de contexto las deja el slash command del plugin:
`/kit-chema:init-contexto` copia `contexto/*.md` a `~/.claude/contexto/` (o a
`$CLAUDE_CONFIG_DIR/contexto/` si usas otro perfil) solo si no existen y te
recuerda rellenarlas.

## (B) Instalación con git clone

```bash
git clone https://github.com/chemaw8/kit-chema.git kit-chema
cd kit-chema
./instalar.sh
```

El instalador copia el núcleo, las skills, los subagentes, los comandos con sus
scripts y la plantilla de contexto a `~/.claude/`. Nunca sobrescribe un
`~/.claude/CLAUDE.md` existente: si ya hay uno, añade una sección marcada al final
en vez de reemplazarlo. Esta vía instala el kit completo, con o sin plugin.

## Comandos

| Comando | Cuándo |
|---|---|
| `/proyecto-init` | Una vez por proyecto: le crea su ficha `CLAUDE.md` (qué es, stack, cómo correr, trampas, confidencialidad) y propone permisos. Verifica los comandos corriéndolos; en repos sensibles pide confirmación antes de ejecutar. |
| `/cierre` | Al terminar o pausar el trabajo: deja `CONTINUAR.md` con el estado mínimo para reanudar en frío y archiva el detalle viejo en `docs/bitacora.md` sin perder nada. Dice qué quedó en GitHub y qué no; si lo autorizas una vez, además sube el proyecto y respalda lo demás. |
| `/revisar-salud` | Revisa el reporte de observabilidad y propone arreglos a los errores recurrentes. |
| `/init-contexto` | Copia las plantillas de contexto a `~/.claude/contexto/` (o a `$CLAUDE_CONFIG_DIR/contexto/`) sin pisar las tuyas. |
| `/revisar-antes-de-subir` | Antes de un `git push` en un repo con el gate activo: corre las pruebas en copia limpia, manda el diff a un revisor adversario y produce el sello que el hook `sello-push` exige. |
| `/crear-verificacion` | En apps con interfaz o servicio: le deja al proyecto un mapa y un script que recorren la app como usuario, guardan evidencia y limpian, probados una vez con un defecto sembrado. Las pruebas en verde no bastan para decir que la app sirve. |
| `/por-que <algo>` | Para entender por qué un archivo, una función o una decisión está como está: junta la evidencia de git (log, blame), `DECISIONES.md`, `CONTINUAR.md`, `docs/bitacora.md` y el vault, y responde con el estado de hoy y la cadena de decisiones, citando cada fuente. Nunca lee transcripciones de sesiones. Rinde más donde la razón solo vive en git; entró con criterio de retiro (acta v1.30). |
| `/ambicioso <encargo>` | Cuando un resultado normal no basta: fija una meta 10 veces mejor, lo que no se puede romper y la prueba que lo demuestra, y ejecuta. No es para ajustes de rutina. Entró como borrador, con criterio de retiro. |

`/proyecto-init` y `/cierre` son un par: el primero crea la ficha, el segundo la
mantiene viva. `/cierre` dice qué de la sesión no está en GitHub, comprobado contra el
servidor (`scripts/cierre.py`). Con `git config --global kit-chema.subir true` además sube
a su rama el proyecto, el vault y los repositorios que le nombres; lo demás queda
respaldado aparte, en el mismo repositorio privado. Nunca sube solo a uno público. Los dos
se apoyan en `scripts/rotar-continuar.sh`, que garantiza —y verifica— que al archivar el detalle viejo no se pierda ninguna línea, y que además
responde solo: `reconciliar <proyecto>` contesta **fresco** (0), **rancio** (1), **sin
CONTINUAR** (2) o **no se puede reconciliar** (3, p. ej. el cierre se ancló en otra rama).
También avisa si la ficha cita rutas u órdenes que ya no existen.
Con eso un panel o un hook puede preguntar por el estado de un proyecto sin leerlo.

¿No usas terminal? Ve directo a la sección de claude.ai web más abajo.

Herramienta sin comando: `scripts/muletillas.sh` marca señales de texto de IA en español
(raya con espacio a ambos lados, viñetas «**Tema:** texto», frases de chatbot) con umbrales calibrados contra texto
humano. `bash "${CLAUDE_PLUGIN_ROOT:-$HOME/.claude}/scripts/muletillas.sh" revisar <archivo>`. Marca candidatos;
quien escribe decide. El checklist de `kit-redaccion` lo pide antes de entregar a dirección o a un cliente.

Herramienta sin comando: `scripts/cegar.sh`, para comparar varios intentos con un juez (arena o A/B).
`revisar <encargo> <carpeta>` marca lo que delata la medición al candidato (de la carpeta, solo rutas) («habrá pruebas ocultas», «se calificará»,
juez, rúbrica, una carpeta llamada `arena-2`); `etiquetar <destino> <cand>…` copia cada intento a una letra al azar,
deja el mapa fuera de lo que ve el juez y falla si una copia nombra a su autor. De pstack (`eval`, `arena`), acta en
`docs/pruebas/pstack-ronda-3.md`.

## El ciclo completo

El kit no es una colección de archivos sueltos: es un ciclo, y cada pieza existe para
que la siguiente pueda confiar en la anterior.

1. **Pedido** → el núcleo (`CLAUDE.md`) fija el estándar y dispara la skill del dominio.
2. **Trabajo verificado** → nada se declara listo sin comprobarlo: código ejecutado,
   cifras recalculadas, fuentes abiertas y citadas.
3. **Decisión cara o material que sale de la empresa** → council de evaluadores
   independientes, con veredicto y objeciones respaldadas.
4. **`/cierre`** → `CONTINUAR.md` anclado, lo descartado a `DECISIONES.md`, el detalle
   viejo a la bitácora sin perder una línea.
5. **Reanudar** → `reconciliar` dice si al estado escrito se le puede creer, antes de
   creerle.
6. **Lo que se repite se vuelve regla** → una corrección que aparece dos veces entra al
   kit por PR con council (ver `GOBERNANZA.md`), nunca como commit directo.

### Cuándo entran solos `/crear-verificacion` y el revisor de señales de IA

El agente los usa en estos momentos. `/crear-verificacion` mismo solo corre si lo pides; lo que hace solo es
proponerlo.

| Momento | Qué hace el agente | Estado |
|---|---|---|
| Termina un cambio en una app con interfaz o servicio y la ficha trae «Probar de verdad» | Corre ese recorrido antes de decir que quedó (regla de `kit-codigo`). Pide permiso si toca tu entorno o gasta en una API de pago. | activo |
| Arreglo de un bug con recorrido disponible | Deja la prueba de regresión **y** corre el recorrido: el recorrido no sustituye a la prueba. | activo |
| Un texto va a dirección o a un cliente | Pasa el revisor de señales de IA (checklist de `kit-redaccion`) y corrige las señales F antes de entregar. | activo |
| Termina un cambio en una app con interfaz o servicio sin «Probar de verdad» en la ficha | Te propone `/crear-verificacion`. | activo |
| `/proyecto-init` en una app con interfaz o servicio cuya ficha no trae cómo probarla | Al final te ofrece `/crear-verificacion` una vez, sin insistir. | activo |


## Instalación manual

Si prefieres no correr el instalador, copia cada pieza a mano.

Si ya tienes un `~/.claude/CLAUDE.md`, no uses `cp` (lo pisaría) — usa
`./instalar.sh` o pega el contenido de `nucleo/CLAUDE.md` al final a mano.

```bash
mkdir -p ~/.claude/skills ~/.claude/contexto ~/.claude/scripts
cp nucleo/CLAUDE.md ~/.claude/CLAUDE.md
cp -r skills/kit-* ~/.claude/skills/
cp contexto/* ~/.claude/contexto/
cp scripts/*.sh ~/.claude/scripts/ && chmod +x ~/.claude/scripts/*.sh
```

## Uso en claude.ai web

claude.ai web no lee `~/.claude/`, así que ahí el kit se instala a mano, por
proyecto: pega el contenido de `nucleo/CLAUDE.md` como instrucciones del
proyecto y sube como archivos del proyecto los `SKILL.md` de las skills que
vayas a usar. Como en la web no existe `~/.claude/contexto/`, pega también el
contenido de tus archivos de `contexto/` (empresa y, si lo usas, personal) al
final de esas instrucciones del proyecto. Es una versión degradada (sin hooks
ni carga automática de skills por descripción), pero conserva el criterio y el
vocabulario del kit.

## Más documentación

- `INSTRUCTIVO.md` — qué es cada pieza del kit, dónde se instala y cómo saber
  que está funcionando.
- `COMO-PEDIR.md` — guía humana para pedir bien: anatomía de una petición,
  plantillas por dominio y palabras clave.
- `docs/superpowers/specs/2026-07-08-kit-chema-design.md` — spec de diseño
  completo, con los principios y el respaldo empírico detrás de cada decisión.

## Cómo verificar

El repo incluye su propio verificador de límites cuantitativos (núcleo por
debajo de 150 líneas, descriptions dentro de rango, sin mayúsculas de énfasis,
etc.):

```bash
bash verificar.sh
```

Sale con código 0 si todos los chequeos pasan y con 1 si alguno falla,
imprimiendo una línea `OK` o `FALLA` por cada chequeo.
