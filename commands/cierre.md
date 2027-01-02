---
description: 'Cierra la sesión de trabajo: deja CONTINUAR.md con el estado mínimo para reanudar en frío, anota decisiones caras y lo aprendido en el vault, y dice qué quedó en GitHub y qué no; si lo autorizaste, además sube el proyecto y respalda lo demás. Úsalo al terminar o pausar el trabajo en un proyecto.'
---

Cierras el trabajo dejándolo listo para reanudar en frío: dentro de tres semanas, en
otra máquina, o después de que la sesión se muera sin avisar. Dos trabajos distintos: que
nada se pierda, que lo hace un programa, y que quede contado lo que git no sabe, que es
tuyo.

## 1. Mira qué tocó la sesión

```bash
# todos los repos de la sesión: en GitHub, respaldados, solo aquí, sin commit
python3 "${CLAUDE_PLUGIN_ROOT:-$HOME/.claude}/scripts/cierre.py" estado
bash "${CLAUDE_PLUGIN_ROOT:-$HOME/.claude}/scripts/rotar-continuar.sh" reconciliar <proyecto>
```

Parte de esto, no de tu memoria: si la sesión fue larga, tu contexto pudo compactarse. El
programa halla solo el registro de la sesión; si avisa que no lo encontró, agrega un
`--repo <ruta>` por cada repositorio que tocaste.

`reconciliar` casi siempre dirá "hubo trabajo después del cierre": es el de esta sesión.
Solo es alarma si el encabezado dice `cierre limpio: no` (una sesión murió sin cerrar) o
si lista cambios que nadie de esta sesión hizo: ahí reconstruye del `git diff` antes de
creerle al estado viejo. "El cierre se ancló en la rama X" y `cierre limpio:
no-se-pudo-saber` no son veredictos: míralo tú.

## 2. Haz commit del trabajo

En cada repo con archivos sin commit, una unidad de trabajo por commit y un mensaje que
diga qué y por qué. Lo temporal que creaste se borra; lo que no es tuyo se deja y se dice.
El programa solo guarda papeleo: lo que no tenga commit aquí no se sube ni se respalda.

## 3. Escribe lo que git no sabe

Solo donde haya algo. No preguntes por lo que no cambió.

| Si en la sesión… | Entonces |
|---|---|
| cambió el stack, un comando o apareció una trampa | actualiza la ficha: `AGENTS.md` si existe, si no `CLAUDE.md` |
| cambió qué es, qué archivo se abre o cómo se corre, o no hay `README.md` | `README.md`, para quien llega sin contexto y en una pantalla: qué es y para quién, qué abrir, cómo se corre y se comprueba, con qué tener cuidado |
| hubo una decisión cara o difícil de revertir | entrada en `DECISIONES.md`: fecha, razones y alternativas descartadas |
| se aprendió algo que sirve **fuera** de este proyecto | nota en el vault (abajo) |

**La nota del vault** (si no hay vault en la máquina, sáltala). Anota una corrección del usuario, una decisión con su razón, un
camino descartado con el error que dio, o una lección con la prueba que la sostiene. No
anotes arquitectura, rutas, arreglos ya hechos ni el relato de la sesión: envejecen y
estorban al buscar. Busca antes si el tema ya tiene nota. Agrega al final, con fecha
absoluta y pocas líneas; enlázala con `[[otra nota]]`. La primera línea (`Estado al
AAAA-MM-DD: …`) dice solo el estado de hoy: lo anterior ya está en git.

**El estado.** Redáctalo con esta forma para pasárselo al programa en el paso 4; no edites
`CONTINUAR.md` a mano, que él lo escribe y archiva el anterior. También pone el encabezado
y la línea `Vault: actualizado`; si no hubo nota, escribe tú `Vault: sin cambios — <razón>`.

```markdown
## Dónde vamos
<una frase: en qué punto está el trabajo>

## Siguiente paso
- [ ] <verbo + objeto + criterio de terminado>

## Cómo retomar
- Abrir:    <archivo / carpeta>
- Correr:   <comando>
- Verificar arranque: <comando> → <condición de éxito verificable, no conteo de pruebas>

## Bloqueadores / esperas
- <qué + de quién o de qué depende + desde qué fecha>      (o "Ninguno")

## Frentes abiertos          ← solo si hay más de uno
| Frente | Estado | Siguiente | Bloqueo |
|---|---|---|---|

## Última decisión relevante
- <YYYY-MM-DD>  <qué>  → DECISIONES.md

---
## Detalle vivo
<lo que hace falta para el siguiente paso, y nada más: lo intentado que falló y su error, y las dudas sin comprobar>
```

**Cómo salió lo que entregaste.** Si en la sesión la persona recibió algo terminado (un informe, un correo, una función), agrega
al borrador la sección `## Entregas`, un renglón por cosa: `- informe de junio · datos · con ajustes · faltaba separar el IVA`; si no
hubo, no la pongas. Tipo: `datos`, `código`, `documento`, `presentación`, `correo`, `investigación` u `otro`. Júzgalo por lo que ella
hizo, no por cómo te quedó: `a la primera` solo si lo aprobó o lo usó sin pedir cambios; si pidió uno, aunque fuera chico, `con
ajustes` o `se rehízo`, con la causa; el silencio o pedir `/cierre` son `sin respuesta`. El programa la saca del estado, la guarda
aparte y la cuenta (`cierre.py entregas`). No se lo preguntes: lo verá en el reporte y te corrige si no fue así.

- **El siguiente paso se puede ejecutar.** "Continuar el análisis" no pasa; "correr
  `scripts/03-modelo.py` y comparar el R² contra el corte de junio" sí.
- **No repitas hechos estables** (repo, stack, qué es el proyecto): van en la ficha.
- **Condición, no conteo.** "Termina con código 0 y sin fallos", no "18/18": agregar una
  prueba no cambia la condición. Si hay un fallo real, repórtalo.
- **Es una foto de hoy**, no un sedimento. Lo que ya no hace falta para el siguiente paso
  se archiva solo en `docs/bitacora.md`; un bloqueador vivo o una pregunta abierta, nunca.
  Cerca de 40 líneas es lo normal; si el contrato solo ya no cabe, son demasiados frentes.

## 4. Termina

```bash
python3 "${CLAUDE_PLUGIN_ROOT:-$HOME/.claude}/scripts/cierre.py" terminar <proyecto> --borrador - --nota <ruta/en/el/vault.md> --repo <otro> <<'FIN'
<el estado>
FIN
```

Un `--nota` por nota, con su ruta dentro del vault, y un `--repo` por cada otro repositorio
donde **esta sesión** hizo commits: a su rama van solo el proyecto, el vault y los que
nombres. Lo que la sesión nada más consultó se respalda; no lo nombres, puede traer trabajo
de otra a medias. Si algo no cumple, sale con código 2, dice qué falta y `CONTINUAR.md`
queda como estaba: corrige y repite, repetir no duplica.

Sube solo si la persona lo autorizó (`git config --global kit-chema.subir true`); si no,
dice qué falta y no insistas. Un repo con compuerta de push se revisa en segundo plano y
sube al aprobar: no lo esperes. Lo que aún no puede entrar a su rama queda en
`refs/respaldo/<máquina>/` del mismo repositorio privado, fuera de las ramas. Si el
servidor tiene commits que aquí no están, intégralos tú y repite. Un repo público nunca se
sube solo: eso va por PR.

## 5. Reporta

La persona lee solo este mensaje, y estas son las cosas que siempre pregunta después. El programa
ya contestó casi todas en «Para el reporte»: usa sus datos, no tu memoria. En este orden, y las tres
partes aunque la respuesta sea «no»:

1. **En una línea, si todo quedó a salvo o qué no.** Un `SOLO AQUÍ` o `SIN COMPROBAR` se dice siempre, con su razón.
2. **Qué quedó hecho**: dos o tres renglones si ya lo contaste; si nadie se lo ha dicho, por partes, qué pasaba y qué cambió. **Y qué
   sigue**, en una frase que se te pueda contestar con «sí».
3. Un renglón por cada una:
   - **GitHub:** lo que dijo el programa, en llano. Si ofreció crearlo, la pregunta tal cual. Con el «sí»: `git init` y un primer commit si la carpeta aún no usa git, y `gh repo create <nombre> --private --source <ruta> --push`.
   - **Notas:** cuál y, en una frase, qué se anotó. Si no hubo, «ninguna» y por qué.
   - **Archivos:** la ruta completa de lo que la persona abriría o mandaría, hasta cinco. El código no; la carpeta sí.
   - **Entregas**, solo si hubo: lo que anotaste, para que lo corrija: «anoté el informe con ajustes, por el IVA». Si lo corrige, repite `terminar` con ese renglón cambiado y el mismo nombre.
   - **Costo**, **Para volver** y **la otra computadora**: tal cual y solo si el programa los dio. Lo que no imprimió no se sabe: no lo estimes.

La tabla de repositorios se copia solo si algo no quedó a salvo. Lo que borraste se dice si alguien podría extrañarlo. Nada de
cómo funciona el cierre por dentro (ramas de respaldo, encabezados, compuertas). Si la revisión bloqueó algo, di qué encontró; no
la repitas hasta que apruebe. Si nada cambió desde el cierre anterior, dilo en un renglón y da los del punto 3.
