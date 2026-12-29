# Spec 002: el cierre se comprueba contra el servidor

## Contexto
`/cierre` es un texto que el modelo sigue paso a paso. Medido en una instalación (34 cierres, del 2026-11-28 al 2026-12-28):
30 dejaron commits sin subir diez minutos después y 15 de esos no lo dijeron; 68 de 173 sesiones con trabajo terminaron
sin cierre. La revisión previa al push, además de cuidar la rama, impide respaldar: lo que no pasa o tarda se queda en un disco.

## Usuarios
Quien trabaja solo con un agente en una o dos máquinas y espera que, al cerrar, lo hecho esté a salvo sin pedirlo.

## Idea
Tres trabajos que hoy van juntos se separan: **a salvo** (un programa, en segundos), **revisado** (la compuerta de siempre, sin
esperar a la persona) y **contado** (el modelo escribe solo lo que git no sabe). El programa es `scripts/cierre.py`, sin dependencias.

## Interfaz
```
cierre.py estado    [--sesion F] [--repo R]... [--json]
cierre.py respaldar [--sesion F] [--repo R]... [--json]
cierre.py terminar PROYECTO --borrador F [--nota N]... [--sesion F] [--repo R]... [--esperar] [--json]
```
- `--sesion F`: registro `.jsonl` de pi o de Claude Code. Repos de la sesión = los que contienen las rutas que aparecen en sus
  llamadas a herramientas. Sin `--sesion` se usa `$PI_SESSION_FILE` o, en Claude Code, el registro de `$CLAUDE_CODE_SESSION_ID`; nunca se adivina, y si no hay lo avisa.
  `--repo` nombra repos. En `estado` y `respaldar`, con `--repo` y sin `--sesion`, solo esos; sin nada, el directorio actual.
- Las copias de trabajo (worktrees) se informan por separado; comparten respaldo.
- Máquina: `$KIT_MAQUINA`, o la primera línea de `~/.claude/kit-chema/maquina`, o el nombre corto del equipo.
- Los datos del repositorio remoto se preguntan con `gh api repos/<dueño>/<repo>` (usa `private`, `permissions.push`),
  `gh api repos/<dueño>/<repo>/collaborators` (lista con `login`) y `gh api user` (`login`).
- `--json` imprime una lista de objetos: `repo` (ruta), `rama`, `estado`, `razon`, `sha`, `sucios` (cuántos archivos sin commit),
  `otras` (otras ramas locales con commits que no están ni en una rama del servidor ni respaldados), `stash` (cambios guardados ahí), `ignorados` (papeleo que git no guarda: vive solo en este disco), `duda` (se iba a respaldar y no se supo si se podía) y `atender` (algo
  que se podía poner a salvo no lo está, o un respaldo quedó a la vista).
- `estado` vale: `github` (el commit está en una rama del servidor) · `respaldo` (solo en el espacio de respaldo) ·
  `revision` (respaldado y con la revisión corriendo) · `solo-aqui` (en ninguno; `razon` dice por qué) · `sin-comprobar`.
- Salida: 0 = todo está en `github`, `respaldo` o `revision` y `otras` es 0 · 1 = algo está `solo-aqui`, `otras` > 0 o `atender` · 2 = uso o
  condición previa (nada se escribió, salvo que se diga) · 3 = no se pudo comprobar con el servidor. Los archivos sin commit, el stash y el papeleo
  que git ignora se dicen y no cambian el código, pero entonces el resumen ya no es «Todo a salvo».

## Requisitos funcionales
- **RF-1** `estado` no escribe nada: ni en el repo, ni en el servidor.
- **RF-2** `respaldar` sube cada rama local con commits que no están en ninguna rama del servidor a
  `refs/respaldo/<máquina>/<rama>` (cada `/` de la rama se escribe `--`). También un HEAD suelto con commits propios, como `suelto-<sha7>`.
  No cambia ramas, índice ni archivos locales, ni ninguna rama del servidor.
- **RF-3** Nada sale de la máquina sin `git config kit-chema.subir true` (global o del repo): sin él, `razon` dice cómo autorizarlo y el cierre guarda igual. Con él, solo
  respalda en un repositorio privado, con permiso de escritura y sin más colaboradores que el usuario. Si no lo cumple o
  no se pudo comprobar, no sube nada y `razon` lo dice. `git config kit-chema.respaldo true` acepta uno compartido o fuera de GitHub,
  **nunca uno público**. `kit-chema.respaldo false` o `kit-chema.solo-local true` lo impiden siempre; valen como los lee git (`yes`, `on`, `1`). Todas las
  direcciones a las que git empujaría de verdad (varios `pushurl`, `insteadOf`, alias de ssh) tienen que ser el mismo repositorio que se consulta.
- **RF-4** Antes de subir busca claves con `hooks/anti-secretos.sh` en cada objeto que viajaría, completo y tal como viaja (contenido, también binario; nombres
  de archivo y de rama; mensajes), menos los renglones que el servidor ya tiene en ese mismo archivo. Una rama con coincidencias no se sube y se dice
  sin mostrar el valor; las demás sí. En cada corrida dos llaves de mentira tienen que saltar, una pegada a un byte que no es UTF-8: si no saltan, no sube nada.
- **RF-5** Nunca sobrescribe un respaldo: si la rama se reescribió (amend, rebase, reset), el anterior se queda y el nuevo va a `<rama>.<sha7>`.
- **RF-6** Retira del servidor los respaldos de esta máquina cuyo commit ya está en una rama del servidor, y solo si siguen como los vio. No toca los de otras máquinas.
- **RF-7** Todo `estado` sale de preguntarle al servidor en esa corrida (`git ls-remote`), nunca de la copia local. Sin respuesta: `sin-comprobar`.
- **RF-8** `terminar` pone el encabezado real al borrador, rota sin pérdida, comprueba el contrato (con `rotar-continuar.sh`) y hace un commit que
  solo contiene papeleo del proyecto (`CONTINUAR.md`, `CLAUDE.md`, `DECISIONES.md`, `docs/bitacora.md`). Otro archivo pendiente, aunque esté
  preparado en el índice, no entra al commit y sigue como estaba. Si el contrato no se cumple: código 2, sin commit ni push. Lo mismo fuera de una rama (HEAD suelto) o si un
  papeleo que está en el último commit falta en el disco: puede ser un accidente, y guardarlo lo volvería definitivo. Papeleo que git no guarda se dice (`ignorados`).
- **RF-9** `terminar` sube a su rama solo lo que se nombra: el proyecto, el vault si hubo nota y cada `--repo`, si son privados. Lo demás que tocó la sesión se respalda
  (RF-2) y se dice. Va a la rama del **mismo nombre** que ya exista en el servidor. Nunca fuerza, **nunca integra**: si el servidor avanzó, lo dice. No devuelve
  commits que el servidor tuvo en esa rama y ya no tiene, ni en la principal (una purga). Un repo público nunca se sube solo.
- **RF-10** En un repo con `kit-chema.gate true`, sube a la rama solo con un sello vigente, y quien decide es `hooks/sello-push.sh`. Sin sello, corre
  `sello-push.sh revisar` en segundo plano y contesta `revision` sin esperar; con `--esperar`, espera y da el resultado final. Si la
  revisión bloquea, la rama no se sube, queda el respaldo y `razon` lo dice. Sin respaldo posible, «en revisión» no cuenta como a salvo.
  La revisión en segundo plano trata del commit que se cerró: si después hubo otro commit o un cambio de rama, no sube nada, respalda y avisa.
- **RF-11** Notas (`--nota`, relativas a `$KIT_VAULT` o `~/vault`): cada una debe existir y tener cambios de hoy; si su línea `Estado al …` encadena estados
  anteriores («Antes…»), código 2 y explica cómo arreglarla. Hace commit solo de esas notas, corre `git config kit-chema.tras-notas`
  del vault si existe, y sube el vault. La salida para personas muestra las líneas que se agregaron a cada nota. La línea «Vault: actualizado …» del
  borrador la pone el programa si falta; sin `--nota` y con vault en la máquina, el borrador debe decir «Vault: sin cambios — <razón>» (código 2 si no).
- **RF-12** Repetir un comando sin trabajo nuevo no crea commits ni sube nada, y da el mismo resultado.
- **RF-13** Un repo que falla no impide atender a los demás.

- **RF-14** `cierre.py salir --sesion F` es para el arnés, al terminar una sesión: hace lo de `respaldar`, nunca sube a una rama, y avisa en el escritorio si algo que
  se podía respaldar no se respaldó. Si no pudo comprobar (sin red, sesión de GitHub vencida), avisa una vez al día por repositorio. Cerrar la terminal no lo detiene.

## Casos límite
Rutas con espacios y acentos · repo sin commits, sin remoto o con remoto que no es GitHub · rama borrada en el servidor · dos cierres a la vez ·
`gh` ausente o sin sesión · nombre de rama con `/` · 150 ramas en un repo · sin red · registro de sesión con líneas rotas · proyecto que es subcarpeta de un repo.

## Lo que nunca debe pasar (en este orden; es la lista de quien ataque la entrega)
1. Que salga algo que no debía: una clave, algo de un repositorio público, compartido o marcado como solo local.
2. Que se pierda trabajo: un respaldo, una rama, un archivo sin commit, CONTINUAR.md o la bitácora.
3. Que diga «a salvo» sin estarlo.
4. Que un repositorio raro o un servidor caído detenga a los demás.

## Historia
La primera versión pasaba 83 pruebas y un ataque encontró diez fallas; la segunda pasaba 99 y otro encontró 26; la tercera, 124 y siete; la
cuarta, 129 y ocho; la quinta, 139 y seis: una decía «a salvo» con la bitácora ignorada por git y otra publicaba, con un alias de ssh poco común y un permiso ya dado.
Están corregidas y son pruebas (`Ataques` y de `SegundaRonda` a `OctavaRonda`), salvo lo que está en «Límites conocidos». La tercera se leyó antes de que terminara de
escribirse, así que sus siete son las que se alcanzaron a ver; para reponerla, dos familias de modelo atacaron a la vez la versión ya instalada, con 150 pruebas en verde, y
encontraron 24 distintas. La novena, contra esos arreglos, halló diez y ninguna publicaba ni perdía trabajo. Entre la quinta y la sexta se quiso
adivinar en qué repositorios había trabajado la sesión, para subirlos también: 144 pruebas en verde, y un `git pull` normal bastaba para publicar a un colaborador lo que otra
sesión había dejado a medias. Se quitó: a su rama va lo que se nombra. La integración automática con rebase existió un día: cuatro ataques prosperaron por ahí y se quitó, porque al cerrar hay un agente
que puede hacerlo con cuidado.

## Límites conocidos
Con LFS aceptado (`kit-chema.respaldo true`), no busca claves dentro de los archivos que van a LFS.
Si el repositorio se abre o se comparte mientras se sube un respaldo, lo dice la corrida siguiente, no esa. Si el proyecto que se cierra no cumple una condición (código 2),
los demás repositorios de la sesión se respaldan al repetir o al salir. Sabe que alguien retiró commits del servidor por el registro local de git, que caduca (30 o 90 días): una copia vieja que no se cerró en ese tiempo puede volver a subirlos.
No ve claves dentro de lo comprimido o cifrado, ni las que `anti-secretos` no reconoce (una dirección con usuario:clave@, un JWT, una contraseña corta). No respalda lo que solo vive en un stash o en una etiqueta: el stash lo cuenta, la etiqueta no. De un
submódulo dice si apunta a un commit que no está en su servidor, según lo último que se supo de él. Una copia de trabajo que se borró durante la sesión no aparece: su rama se respalda la próxima vez
que ese repositorio salga en una sesión. Una carpeta con «:» en el nombre sale siempre «sin comprobar».

## Fuera de alcance
Integrar lo que otro subió · subir archivos sin commit · crear repositorios · crear ramas nuevas en el servidor · escribir la nota o el estado por el modelo · borrar ramas o copias de trabajo.

## Criterios de finalización
- `python3 scripts/test_cierre.py` y `python3 scripts/test_cierre_aceptacion.py` → código 0, sin fallos ni omitidas.
- `bash verificar.sh` → código 0 y sin líneas `FALLA`.
- En una instalación real: `cierre.py respaldar` deja `otras` en 0 para los repos privados, comprobado con `git ls-remote`.
