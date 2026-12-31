# claude-kit-chema
Kit Chema: paquete distribuible de instrucciones para Claude (núcleo + skills por
dominio + subagentes + hooks + comandos) que produce respuestas consistentes y
verificables para cualquier persona del grupo. Repo PÚBLICO.

## Estado
Estado actual en CONTINUAR.md · decisiones cerradas en DECISIONES.md ·
historia larga en docs/bitacora.md. **Al retomar, corre primero
`bash ~/.claude/scripts/rotar-continuar.sh reconciliar .`**: si sale rancio,
reconstruye del git diff antes de creerle. Luego léelos antes de proponer cambios.

## Stack y cómo correr
Solo bash + python3, sin dependencias. Excepción: el verificador simbólico de `kit-estudio` usa sympy vía `uv run --with sympy` (si no hay uv o red, `verificar.sh` lo informa y no lo cuenta como pasado), y `ojo.py` de `kit-ux` abre un navegador de la familia Chromium (sin él, sus pruebas se saltan aquí y fallan en el CI).
- `bash instalar.sh` — instala o actualiza en `~/.claude` (núcleo, skills, agents, hooks, commands, scripts) y fusiona `hooks/settings-fragment.json` en settings.json.
- `bash verificar.sh` — límites cuantitativos: núcleo < 150 líneas, descriptions en rango, sin énfasis gritado, agentes/comandos/manifiesto coherentes, autotests de scripts y hooks → pasa si termina con código 0 y sin líneas `FALLA`.
- Gate de disparo (`docs/pruebas/RUNBOOK.md`): obligatorio si el PR toca el núcleo, una description o agrega una skill.

## Datos
No hay datos. `contexto/` son PLANTILLAS vacías (las reales viven en
`~/.claude/contexto`, fuera del repo). `investigacion/` y `presentacion/` son
material de apoyo y no se instalan.

## Trampas conocidas
- Todo cambio entra por PR contra rama + CI en verde + CODEOWNERS; nunca push a main, ni el dueño (GOBERNANZA.md). Los cambios de fondo se revisan por council y se anotan en CHANGELOG.md.
- Lo instalado en `~/.claude` es una COPIA: editar ahí no cambia el kit y se pierde con `instalar.sh`. Se edita aquí y se reinstala.
- El núcleo tiene tope de 150 líneas: cada regla nueva desplaza otra o se va a una skill.
- Un hook nuevo va en `hooks/` + `hooks/settings-fragment.json` (instalador) + `hooks/hooks.json` (plugin; `verificar.sh` exige que ambos declaren lo mismo) + `instalar.sh`; si solo se copia a `~/.claude/hooks`, `bootstrap.sh` (claude-entorno) no lo reinstala.
- **No fusionar con `gh pr merge`** (gh 2.100): si falla con «Head branch is out of date», borra la rama remota y eso CIERRA el PR sin fusionar (pasó con #52 y #54, 2026-09-28). Fusionar con `gh api -X PUT repos/chemaw8/claude-kit-chema/pulls/<n>/merge -f merge_method=merge`, en un comando aparte y con el CI en verde; después `git fetch` (el `pull` inmediato puede no ver el merge).
- Al retomar, `rotar-continuar.sh reconciliar` dice «el cierre se ancló en la rama X y estás en main»: aquí es lo esperado, no un estado rancio. Con `main` protegido el cierre siempre se commitea en la rama de un PR, así que el ancla queda en esa rama. Basta con comprobar que desde el ancla solo entró el merge de ese PR.
- Un agente o comando nuevo se nombra también en las descripciones de `.claude-plugin/plugin.json` y `marketplace.json`, y la versión del manifiesto sigue al CHANGELOG: `verificar.sh` lo comprueba y el CI sale en rojo si falta.

## Confidencialidad
Repo PÚBLICO (github.com/chemaw8/claude-kit-chema): cero nombres de clientes,
cifras, credenciales ni rutas con material de la empresa — ni en ejemplos, ni en
docs, ni en commits. Lo privado del entorno va en claude-entorno.

## Convenciones
Versionado semántico en CHANGELOG.md; una skill = `skills/<kit-dominio>/SKILL.md`
con description en el rango que mide `verificar.sh`; español de México en todo el
texto; nada entra sin evidencia (piloto, sonda o gate) mientras dure el
congelamiento decidido el 2026-08-29 (DECISIONES.md, con su matiz del 2026-08-31).
