---
description: 'Crea la ficha de este proyecto: un CLAUDE.md corto y estable (qué es, stack, cómo correr, trampas, confidencialidad) más los permisos que apruebes en .claude/settings.json, y deja CONTINUAR.md en formato de reanudación. Con un encargo al lado, además lo hace en ese mismo turno. Úsalo una vez por proyecto, al empezar uno o al entrar a uno que todavía no tiene ficha.'
---

Le das a este proyecto su ficha: lo que Claude necesita saber siempre, para no
volver a deducirlo cada sesión. Se corre **una vez por proyecto**; después lo
mantiene `/cierre`.

El helper `rotar-continuar.sh` está en
`${CLAUDE_PLUGIN_ROOT}/scripts/rotar-continuar.sh` o, sin plugin, en
`~/.claude/scripts/rotar-continuar.sh`. Llámalo `ROTAR`.

Antes de arrancar sin encargo, dimensiona: si el proyecto es muy chico (un script de un
uso, una exploración puntual), **pregunta al usuario** si quiere la estructura
completa o la mínima (ficha + CONTINUAR); nunca lo decidas en silencio. La
estructura completa y la capa `specs/NNN-nombre/` por feature están en
`estandar-proyectos.md` de la skill kit-codigo, con sus plantillas al lado.

**Dónde va la ficha.** Si hay `AGENTS.md` y `CLAUDE.md`, Claude Code lee solo
`CLAUDE.md`; pi y Codex leen solo `AGENTS.md`. Para que la lean todos:

- Sin `AGENTS.md`: la ficha es `CLAUDE.md`.
- Con `AGENTS.md`: la ficha va dentro de él, debajo de lo que ya traía y sin borrar
  nada (lo que Next.js o Expo ponen entre marcas se regenera: escribe fuera de las
  marcas). `CLAUDE.md` queda con una sola línea, `@AGENTS.md`.

Si ya hay ficha, no la pises: ofrece revisarla. Si está en `CLAUDE.md` y también hay
`AGENTS.md`, propón moverla y enseña el cambio de los dos archivos antes de hacerlo.

## 0. Si trae un encargo, el encargo es lo principal

Casi siempre llega con el trabajo escrito al lado («una página para una cafetería, con su menú»).
Entonces la ficha es el primer paso y no la entrega: haz las dos cosas en este turno.

- **Si la carpeta es nueva, no pidas permiso para la ficha ni la estructura**: no hay nada que pisar.
  Sáltate los pasos 4 y 5, y en el 6 no escribas `settings.json`: se crea cuando haya algo que proteger.
- **Si ya había trabajo**, haz el encargo como cualquier otro pedido y enseña la ficha al final, sin
  escribirla, para que la apruebe (pasos 4 y 5). Con una señal del paso 2, primero el paso 2.
- **Dónde:** si te abrieron en la carpeta personal, crea una de nombre corto y sin acentos junto a
  los demás proyectos de la persona, y dila. Estructura mínima, salvo que el trabajo vaya a durar semanas.
- **Lo que falte decidir:** toma la opción más simple que se pueda cambiar después, dila en un
  renglón y sigue. Pregunta antes de empezar solo si equivocarse costaría dinero, publicaría algo
  o tocaría datos de alguien.
- **Los datos que no te dieron** (nombre, productos, precios): invéntalos y márcalos como ejemplo.
- **Haz el encargo completo**, pruébalo como lo usaría una persona y guárdalo en git.

El reporte empieza por lo que ya puede abrir y cómo. Luego, qué decidiste por ella y qué falta; de
la ficha, un renglón. Al final, si no tiene remoto y `gh auth status` responde bien: «¿Lo subo a
GitHub en privado? Contesta sí».

Sin encargo, sigue los pasos de abajo tal cual.

## 1. Lee lo que ya existe

`README.md`, `CONTINUAR.md`, `DECISIONES.md`, `docs/`, los manifiestos de
dependencias (`package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`…),
`scripts/`, y el estado de git (`git remote -v`, `git log --oneline -5`,
`git status --short --ignored`).

Revisa también si hay una nota de memoria o del vault sobre este proyecto: suele
tener destiladas las trampas y lo confidencial, que es lo más caro de rededucir.

## 2. Evalúa si el proyecto es sensible, antes de ejecutar nada

Un proyecto es sensible si aparece cualquiera de estas señales:

- `.claude/settings.json` con reglas `deny`, o material declarado NDA;
- credenciales en `.env*`, o cadenas de conexión en la configuración;
- conexión a una base de datos de **producción**, o a infraestructura de un cliente;
- el trabajo es de seguridad ofensiva, auditoría o cumplimiento (pentest, PCI).

**En un proyecto sensible no ejecutes nada a ciegas.** Lista los comandos que
correrías y pide confirmación explícita antes de cada uno. Correr un script de
migración, un seed o una conexión "solo para verificar" puede tocar producción o
mover datos reales.

En un proyecto normal, **sí ejecuta** los comandos de instalar, probar y correr:
la ficha solo debe contener comandos verificados. Si uno falla, repórtalo en vez de
escribirlo: un comando inventado en la ficha es peor que ninguno.

## 3. Redacta la ficha propuesta

**Tope 40 líneas** (sin contar lo que `AGENTS.md` ya traía), con esta estructura:

```markdown
# <proyecto>
<una o dos frases: qué es y para quién>

## Estado
Estado actual en CONTINUAR.md · decisiones cerradas en DECISIONES.md ·
historia larga en docs/bitacora.md. **Al retomar, corre primero
`bash ~/.claude/scripts/rotar-continuar.sh reconciliar .`**: si sale rancio,
reconstruye del git diff antes de creerle. Luego léelos antes de proponer cambios.

## Stack y cómo correr
<solo comandos verificados en el paso 2; cada gate con su condición de éxito, no un conteo.
En una app con interfaz o servicio, la línea «Probar de verdad» (la genera /crear-verificacion)>

## Datos
<de dónde salen, dónde viven, qué NO se versiona>

## Trampas conocidas
<lo que rompe si no se sabe; cada una costó una sesión aprenderla>

## Confidencialidad
<qué no sale de aquí; verificado contra git, no contra lo que se recuerde>

## Convenciones
<lo propio de este proyecto que no se deduce del código; si tendrá features
multisesión, recuerda aquí la capa specs/NNN del estándar de kit-codigo>
```

Cinco reglas de contenido:

- **Solo lo que no se deduce del código.** Ni resumen del repo ni lista de carpetas:
  cuestan en cada sesión y, medidos, no mejoraron el resultado.
- **Órdenes directas, no condicionales.** «Corre `npm test` antes de subir», no «si
  modificas algo, considera correr las pruebas»: la condicional se cumple menos.
- **Cero estado.** "Vamos en la fase 2" va en `CONTINUAR.md` y la historia en
  `docs/bitacora.md`. La ficha es lo que sigue siendo cierto dentro de seis meses.
- **Gates por condición.** Junto al comando, qué decide el éxito (suite completa,
  código de salida 0, sin fallos), nunca un total de pruebas: los conteos son
  evidencia fechada y van en `CONTINUAR.md`.
- **La confidencialidad se verifica contra git**, nunca contra la memoria. Corre
  `git remote -v` y `git status --ignored`: una ficha que hereda un "sin remoto"
  viejo es justo el error que este diseño existe para evitar.

## 4. Propón los permisos, no los apliques

Deriva `.claude/settings.json` de los comandos que verificaste y del uso real del
proyecto. En proyectos con material que no puede salir, incluye `deny` para las
herramientas que mandan contenido afuera (`WebFetch`, `WebSearch`, MCP de scraping
o navegador) y para los archivos con secretos.

**Nunca escribas `settings.json` sin aprobación.** Los permisos son sensibles:
muéstralos y espera el visto bueno.

## 5. Muestra todo junto antes de escribir

Presenta en un solo bloque: la ficha propuesta, los permisos propuestos, y —si
`CONTINUAR.md` pasa de 60 líneas— la rotación propuesta a `docs/bitacora.md`. Nada
se escribe sin aprobación.

## 6. Escribe, deja el estado en contrato y commitea

Tras la aprobación (o de una vez, si aplica el paso 0):

1. Escribe la ficha donde toca y los permisos que te hayan aprobado en `.claude/settings.json`.
2. Deja `CONTINUAR.md` en formato de reanudación. Genera el encabezado del
   borrador con `bash "$ROTAR" anclar <proyecto>`. Si **ya existía** un
   `CONTINUAR.md`, **siempre** aplícalo con `bash "$ROTAR" rotar <proyecto>
   <borrador>`; nunca lo reescribas directo, sin importar su tamaño: el helper
   archiva lo desplazado y verifica cero pérdida.
3. Comprueba con `bash "$ROTAR" contrato <proyecto>` y `bash "$ROTAR" reconciliar
   <proyecto>`. De los avisos «ficha:» del segundo, corrige los ciertos y di cuáles no lo son.
4. Revisa que `.gitignore` no excluya `CLAUDE.md` ni `AGENTS.md`: algunos frameworks
   los generan y los ignoran, y entonces la ficha no se versiona ni viaja.
5. Si no hay `README.md`, escríbelo para quien llega sin contexto, en una pantalla: qué es y para
   quién, qué archivo abrir, cómo se corre y cómo se sabe que quedó bien, y con qué tener cuidado.
6. Commitea. Si el proyecto no tiene remoto y debería tenerlo, dilo.

## 7. Reporta

Qué quedó en la ficha, qué comandos verificaste (y cuáles fallaron), qué permisos
propusiste, y qué se rotó. Si el proyecto era sensible y hubo comandos que no
corriste, dilo explícitamente. Si es una app con interfaz o servicio y la ficha no
tiene cómo probarla de verdad, ofrece `/crear-verificacion` una vez, sin insistir.
