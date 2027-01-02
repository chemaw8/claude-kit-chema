# Changelog — Kit Chema

## v2.0.0 — 2027-01-02
**Deja de ser solo de Claude.** Nombre nuevo (`kit-chema`), quince skills y cuatro familias de modelos que cargan la que toca. Es una versión mayor porque cambia la carpeta y la dirección del repositorio: a quien ya lo tenía, el instalador se la mueve. Junta lo hecho desde el 2026-11-26.

- **El repositorio se llama `kit-chema`** (2027-01-01; antes `claude-kit-chema`). El kit ya se usa con cuatro familias de modelos y el nombre decía una. Las direcciones viejas de GitHub siguen funcionando, también la del instalador. A quien ya lo tenía, `entorno/instalar.sh` le mueve la carpeta y le cambia la dirección,
  sin bajar otra copia. Si lo instalaste a mano: `mv claude-kit-chema kit-chema && git -C kit-chema remote set-url origin https://github.com/chemaw8/kit-chema.git`.
- **Skill nueva: `kit-diseno`, dirección visual** (2027-01-01). Propone tres ideas en imagen, la persona escoge y se termina esa. La idea sale del tema, no de un catálogo de estilos. `logo.py` baja el logotipo vigente de una marca y
  enseña lo que bajó; `propuestas.py` arma la página para escoger y guarda en imagen lo que escogió y lo que dejó, para verlo antes de la siguiente; `letra.py` prueba tu título en treinta letras libres; `ojo.py` mide la página. Dice qué no
  puede ser una foto generada y cómo se pide una. Para cuando se nombra un estilo trae 35 fichas con citas, medidas y colores de obras; para 3D, 13 recetas de Blender con guion y muestra. Sustituye a kit-ux (PR 147). Cómo le fue en cada vuelta,
  también donde perdió: `docs/pruebas/kit-diseno-2027-01-01.md`.
- **`/cierre` cuenta cuántas entregas salieron a la primera** (2027-01-01). Los casos de prueba ya no distinguen un modo de otro y nadie contaba lo que de verdad importa: si la persona tuvo que pedir que se
  corrigiera. Quien cierra lo anota en el borrador (`## Entregas`), juzgando por lo que ella pidió después de recibirlo y sin preguntarle; el programa lo saca del estado, lo guarda en
  `~/.local/state/kit-chema/entregas.jsonl` y lo dice en el reporte para que lo corrija. `cierre.py entregas` da la cuenta de 30 días, por tipo, y qué hizo repetir las demás.
- **Instalación sin sudo** (2026-12-31). `entorno/instalar.sh` aprovecha las herramientas disponibles, instala Node 22 en `~/.local` si el del sistema no alcanza y solo pide iniciar sesión en GitHub si falta descargar el entorno privado.
- **Skill nueva: `kit-documentacion`, que solo revisa** (2027-01-01). Su programa dice qué enlaces y archivos del README ya no existen y qué se agregó a decisiones y pendientes después; no usa modelos, no corre nada y no cambia archivos. Con eso, Claude corrige el README y dice qué no probó.
  También escribía, y se le quitó: en 20 proyectos, un lector que solo tiene los documentos acierta 68 de 100 con el README de hoy, con la skill y con «revisa y mejora este README». Sustituye a la propuesta del PR 145:
  `docs/pruebas/kit-documentacion-2027-01-01.md`.
- **`anti-secretos` ya no deja temporales cuando lo mata su plazo** (2026-12-31). Si el hook vencía, el `trap` no corría y su copia de los renglones sospechosos se quedaba en `/tmp`, que en Linux suele ser
  memoria: una revisión en una carpeta con decenas de GB sin seguir dejó 2.7 GB. Ahora todo vive en una carpeta `kit-secretos.*` que la siguiente revisión quita, y los renglones de archivos nuevos tienen
  tope de 50 MB: al pasarlo, bloquea y pide agregar solo lo que va. De paso: en un macOS anterior al 13 los archivos nuevos no se revisaban, porque su `xargs` no conoce `-r` y el error se callaba.
- **`/cierre` contesta lo que la persona siempre pregunta después** (2026-12-31). En 1,918 mensajes de un usuario, 69 eran «¿quedó en GitHub, en el vault?», 64 «¿y ahora qué?» y 32 «¿y la otra
  computadora?»; de seis cierres revisados, ninguno decía cuánto costó, cómo volver ni si la otra máquina lo tenía. Ahora `cierre.py terminar` lo imprime en «Para el reporte» y el comando lo copia: GitHub en
  llano (sin repositorio, ofrece crearlo y basta un «sí»), notas, costo (con subagentes; Claude Code no lo anota y entonces no se dice), la orden que reabre esa conversación y, si pusiste
  `git config --global kit-chema.otra <nombre de ssh>`, cómo está el proyecto en tu otra computadora: se lo pregunta a ella (0.2 s) y ofrece ponerla al día. Con el modelo de verdad: 3 de 3 cierres lo dijeron todo.
- **`/proyecto-init` con un encargo al lado hace el encargo en ese turno.** 26 de 26 usos reales lo traían, y el comando se quedaba en proponer la ficha: la página pedida llegaba al segundo o tercer mensaje. En carpeta nueva
  ya no pide permiso para la ficha; donde había trabajo, todo sigue igual. Probado: un mensaje, 4.5 min, página y cartel probados en el navegador.
- **`/proyecto-init` y `/cierre` dejan un `README.md`** para quien llega sin contexto. De 103 proyectos revisados, 49 no tenían o no decían qué eran.
- `/ambicioso` enseña su meta antes de empezar y la contesta al final. `/por-que` resume su cobertura en un renglón. `/crear-verificacion` abre con lo que gana la persona. `/init-contexto` se ofrece a llenar las plantillas.
  `/revisar-salud` busca el historial donde vive hoy.
- **Los ganchos ya no ejecutan los módulos de Python de la carpeta del proyecto** (2026-12-30). Corren parados en el repo que se abra, y `python3 -c` busca ahí sus módulos: con un `json.py` en la raíz,
  tres ganchos de este kit lo corrían con los permisos del dueño en cada orden, y también el sello al revisar. Bastaba abrir un repo ajeno que lo trajera. Ahora todo Python en línea va con
  `-I`; `scripts/test-aislados.sh` lo comprueba en cada gancho y no deja que vuelva a escribirse sin él. Tampoco corren ya el `core.fsmonitor` que traiga el repo.
  Queda fuera un filtro de git (`filter.*.clean`) puesto en su `.git/config`: esa configuración no viaja en un clon, solo en una carpeta que te pasen completa.
  Council de tres familias: aprobado con cambios, ya hechos (la primera prueba salía verde en macOS sin probar nada). **Actualiza con `./instalar.sh`.**
- **`sello-push.sh revisar` dice cuál prueba falló** y deja la salida completa en `.git/kit-chema/pruebas-rojas-<commit>.txt` (0600; se borra al pasar o a los 7 días). Enseñaba las últimas 40 líneas, que con pruebas en paralelo eran de las que pasaron.
- **`/proyecto-init`: la ficha la leen todos los programas** (2026-12-29). Si hay `AGENTS.md` y `CLAUDE.md`, Claude Code lee solo `CLAUDE.md`; pi y Codex, solo `AGENTS.md`.
  Con un `AGENTS.md` de por medio, la ficha va dentro de él y `CLAUDE.md` queda en `@AGENTS.md`; sin él, todo sigue igual. Comprobado en Claude Code 2.1.332 con una palabra clave
  en `AGENTS.md`: solo, la lee; con un `CLAUDE.md` al lado, no; con el import, sí. Dos reglas más: solo lo que no se deduce del código, y órdenes directas.
- **`/cierre` reconoce la ficha en `AGENTS.md`**: la guarda con el resto del papeleo, `reconciliar` no la
  toma por trabajo sin cerrar, el aviso de cierre tampoco, y el revisor del sello la lee. Antes solo
  conocían `CLAUDE.md`, y con la ficha en `AGENTS.md` cada ajuste contaba como trabajo pendiente. Un `AGENTS.md`
  de subcarpeta sí cuenta: puede ser el producto.
- **Council de tres familias (2026-12-29): aprobado con cambios**, ya hechos. En otro perfil (`CLAUDE_DIR`) los
  hooks se registran con su ruta real, porque una que no existe dejaba sin Bash; los avisos de ficha tienen 4 s y el
  aviso de cierre no los calcula; al revisor del sello le llega la ficha del commit, no la del disco.
- **`rotar-continuar.sh reconciliar` avisa si la ficha cita algo que ya no existe** (rutas, `npm run X`, `make X`) o si hay `AGENTS.md` y `CLAUDE.md` sin importarse. Solo avisa: no
  cambia el veredicto ni el código de salida. Medido en 71 fichas reales: la primera versión daba 65 referencias y 1 era real; la que queda da 3 avisos (1 referencia y 2 de
  fichas sin importar), los 3 reales. Como son pocos, se repitió sobre 623 versiones pasadas: 7 avisos distintos, 5 reales; los 2 falsos son carpetas privadas que solo faltan en un
  clon. A cambio calla a propósito: un nombre suelto o una ruta de una carpeta que aquí no existe solo cuenta si git recuerda haberla borrado.
- **El gancho `sello-push` falla cerrado si no arranca o vence su plazo** (`onFailure: "block"`, como `anti-secretos`). Probado en Claude Code 2.1.332 con un push de juguete: con un
  gancho que sale 1, que no existe o que se cuelga, el push subía; con la opción, no. En un repo sin la llave el push pasa igual que antes. Una instalación previa lo recibe con
  `KIT_GATE=s ./instalar.sh`. Un error interno del gancho sigue dejando pasar y queda anotado (`error-hook`), por diseño.
- **kit-finanzas, kit-presentaciones y kit-analisis-datos: una comprobación concreta cada una, pagada con errores típicos repetidos.** El Excel con fórmulas se recalcula y se fuerza (plazo, supuesto
  extremo, celda rota en una copia); las cifras del deck se listan desde el archivo final y se cotejan entre láminas y con su gráfica; los datos empiezan por un inventario (hojas
  ocultas, imágenes, notas) y cierran comparando cada pregunta con su respuesta. Tokens (aprox., o200k): 1,745 → 1,748, 1,435 → 1,416 y 2,010 → 1,993. El efecto en el kit no se ha medido.
- **`/cierre` comprueba contra el servidor y, si lo autorizas, sube** (`scripts/cierre.py`, `specs/002-cierre-comprobado/`; sustituye al PR 133). Medido en una instalación: de 34
  cierres, 30 dejaron commits sin subir diez minutos después y 15 de esos no lo dijeron. Lo mecánico lo hace el programa y el modelo escribe solo lo que git no sabe.
  - **Sin autorizar nada, de la máquina no sale nada**: el cierre guarda igual y dice qué falta por subir. `git config --global kit-chema.subir true` lo enciende (o en un solo repo).
  - Encendido, sube a su rama solo lo que se nombra: el proyecto, el vault y cada `--repo`. Lo demás que tocó la sesión se respalda y se dice. Con compuerta, la revisión corre en segundo plano y sube al aprobar; **sin compuerta sube sin revisión**, como
    cualquier `git push`. Nunca fuerza, nunca integra lo de otro y nunca sube solo a un repositorio público.
  - Lo que todavía no puede entrar a su rama se **respalda** en `refs/respaldo/<máquina>/` del mismo repositorio: solo si es privado y sin más colaboradores, después de buscar claves en
    cada objeto que viaja. `git config kit-chema.solo-local true` lo impide. Un `git clone` no trae esas refs. **Antes de abrir o compartir un repositorio, bórralas**:
    `git push origin --delete refs/respaldo/…` (`cierre.py estado` avisa si quedaron a la vista).
  - `cierre.py salir --sesion F`, para el arnés que quiera respaldar al terminar una sesión. El kit no lo conecta a nada.
  - Corregido con el primer uso real, el mismo día: el aviso de respaldos a la vista recomendaba borrarlos (el permiso es por máquina, y en la segunda mandaba quitar lo que la
    persona aceptó en la primera), el mensaje del commit perdía los guiones bajos, una nota que ya se había guardado hoy salía con «+0 líneas»
    y, desde una copia de trabajo, el encabezado de CONTINUAR llevaba el nombre de la carpeta y no el del proyecto.
  - **Otra ronda de ataque, a la versión ya instalada y con dos familias a la vez: 24 fallas, 22 corregidas** y dos anotadas como límite. Las que más importan: la revisión en segundo
    plano subía lo que encontrara y no lo que se cerró; una llave pegada a un byte que no es UTF-8 (texto de Windows) pasaba sin verse, también en el gancho `anti-secretos`; la
    rotación de CONTINUAR perdía los comentarios de los bloques de código y afirmaba «cero pérdida»; un papeleo borrado por accidente se guardaba como borrado; y sin red o con
    la sesión de GitHub vencida, `salir` dejaba de respaldar sin decirlo.
  - Las notas del vault se guardan con `--nota`; si la línea `Estado al …` arrastra estados viejos, el cierre lo dice. `kit-chema.tras-notas` corre después (sellar fechas).
- **Sello: comprobación ligera cuando solo cambia papeleo** (`kit-chema.pruebas-papeleo`, opcional). De 2,210 revisiones, 226 solo movían CONTINUAR, DECISIONES, la ficha de la raíz o la
  bitácora y corrían la suite entera. Sin la llave no cambia nada, porque hay suites que sí revisan el papeleo. El ledger anota `pruebas_alcance` y `pruebas_ms`.
- **`anti-secretos` conoce los formatos de llave de hoy.** Solo veía la clásica de GitHub: la de alcance fino, que es la que GitHub ofrece ahora, y otras cuatro suyas pasaban sin
  aviso; también las de GitLab, Slack, npm, Google, Stripe y SendGrid, las temporales de AWS, las PGP y los nombres `SECRET_KEY`, `SECRET_ACCESS_KEY`, `PRIVATE_KEY`, `DB_PASS`, `SMTP_PASS` y `MYSQL_PASS`. Medido en 77
  repositorios: de 97 a 107 renglones marcados, los 10 por los nombres. Las direcciones con `usuario:clave@`, los JWT y «Bearer …»
  se midieron y quedaron fuera por ruidosos.
- **`instalar.sh` también instala los scripts `.py`** (solo copiaba los `.sh`) y copia `anti-secretos.sh` aunque no lo actives, porque `/cierre` le pregunta. `verificar.sh` comprueba
  las dos cosas cerrando un proyecto con la instalación por omisión.
- **kit-codigo: lo que no se puede deshacer, o corre solo y escribe fuera de su carpeta, se ataca antes de su primera corrida real** (borrador). Paso nuevo en el flujo por
  feature y sección «Lo que nunca debe pasar» en la plantilla de spec, que es la lista que recibe quien ataca. Tope de tres rondas; después decide la persona.
  Piloto del 2026-12-28 con `scripts/cierre.py`, que sube código sin nadie mirando. Con sus pruebas siempre en verde:
  | Quién lo revisó | Pruebas en verde | Qué encontró |
  |---|---|---|
  | El autor, con 24 pruebas propias | 24 | nada |
  | Otro modelo, 48 pruebas de aceptación escritas leyendo solo la spec, antes de ver el código | 24 | 2 defectos |
  | 80 errores sembrados | 75 | 29 no los veía ninguna prueba; 5 eran huecos reales |
  | Cinco rondas de ataque, alternando dos familias de modelo | 83, 99, 124, 129 y 139 | 10, 26, 7, 8 y 6 fallas: publicaba trabajo privado, borraba un `.env`, decía «a salvo» sin estarlo |
  | Otra, solo contra lo agregado después de la quinta | 144 | 7 fallas; la peor: un `git pull` normal bastaba para publicar a un colaborador lo que otra sesión dejó a medias |
  | Y otra contra ese arreglo | 147 | 2, ya ninguna que publicara o perdiera trabajo |
  | Otra completa, a la versión instalada, con las dos familias a la vez | 150 | 24 distintas: varias publicaban lo que no debían o perdían papeleo. Solo 2 las vieron las dos familias |
  | Y otra contra esos arreglos, también con dos | 163 | 10, ninguna que publicara o perdiera trabajo: casi todas del aviso nuevo de `salir`, que callaba o alarmaba de más |

  La tercera ronda se contó mal: su informe se leyó ocho minutos antes de que quien atacaba terminara de escribirlo, y el resto se perdió. Por eso se hizo la última. De ahí salen dos
  frases de la regla: el informe se lee cuando terminó, y conviene que ataquen dos familias a la vez.

  La investigación previa ponía primero la aceptación escrita por otro; aquí rindió más el ataque, y es lo único que entra. Es un solo programa: no prueba que rinda
  igual en otro código. Se retira si en sus tres primeros usos no encuentra nada que las pruebas no hubieran visto.
- **`evaluador-council` y `lector-fresco` corren en `effort: medium`** (2026-12-27). Sin ese campo heredaban el nivel de la sesión: trabajando en `max`, todo el council corría en
  `max`. Medido con Opus 5.6 como autor y como revisor, 104 corridas calificadas por un programa: mismos arreglos (5 de 7) y mismos errores hallados (48 de 48) en los dos niveles;
  `max` cuesta 8 veces más y tarda de 8 a 11. Son bancos chicos de código: no se midió evaluar decisiones ni leer entregables. Quien quiera más, lo pide al invocarlos.
- **`anti-secretos` ya no agota su plazo en carpetas enormes** (2026-12-27). Fuera de un repo, si un comando trae «git», «commit» e «init» se revisa la carpeta actual;
  desde `~` eso no acababa y se bloqueaban por tiempo comandos que solo mencionaban las palabras (10 en una semana). Ahora hay tope (3 s y 1 MB de renglones por pasada): en una carpeta que no cabe, la
  orden escrita (`git … init`, o `["git", "init"]`) se bloquea con el motivo, y mencionar las palabras pasa si no hubo nada sospechoso en lo que se alcanzó a revisar.
  `~` y lo que está por encima ya no se recorren, sean del tamaño que sean: con la orden escrita se bloquea siempre. Las que caben se revisan igual que antes.
  Queda un hueco: desde `~` o desde una carpeta que no cabe, un script que arma la orden con una función propia pasa sin revisión completa; antes lo detenía solo el
  plazo agotado (10 s en pi, 30 en Claude Code).
- **`/ambicioso` (borrador):** meta 10 veces mayor + algo intocable + prueba, y lo ejecuta. Adaptado de `be-delusional`, `move-37` y `be-superintelligent`
  (Dan McAteer, MIT) y `delusional` (AmirMasoud, MIT), inspirados en Lauren Tan.
  Prueba exploratoria del 2026-12-23 (Opus 5.6, dos intentos por brazo, sin y con el comando): acelerar un script de 10.2 s, 1.1 y 0.9 s
  contra 0.7 y 0.75 s, misma salida; simplificar un programa, sin diferencia clara; proponer un plan, solo los dos con comando simularon
  y hallaron una debilidad de fondo. Muestra chica: falta uso real.
  Después de esa prueba se agregaron, sin medir: salida temprana si el arreglo normal basta, condición de descarte escrita antes, qué cambió en dos
  años y registro de los límites encontrados. Entra como borrador por
  decisión del dueño; se retira si en sus tres primeros usos reales no supera al pedido normal en ninguno.
- **`entorno/instalar.sh` instala pi 1.11.0** (antes 1.5.0), la misma que fija el entorno privado y exige pi-harness. Mismo
  requisito de Node (≥ 22.19.0).
- **kit-calculo y kit-estudio pasan a estándar** por decisión del dueño (2026-12-01): sirvieron en uso real (guías del
  final, examen variante, disparo 154/165). Se dejan sin etiqueta de experimental y sin criterio de retiro; se mejoran con el uso.
- **kit-calculo dispara también en cuentas cortas** (description): en los mismos tres casos medidos antes (48, 50, 57) pasa de 5/9 a 9/9 (con el 58, 11/12; entre ambas mediciones también se
  aclararon los enunciados de 48 y 50, así que no todo el cambio es de la description); frontera con
  finanzas intacta (3/3). Banco: la fila 31 (one-pager) trae la idea; sin ella el modelo preguntaba primero.
- **kit-estudio, capa visual y modo Tutor:** la Guía incluye mapa y flujo de decisión en Mermaid, gráficas y simulación
  generadas por script y demo interactiva en HTML (`referencias/visual.md`, con sus rieles: mismos números que el script,
  Mermaid renderizado, demo abierta en navegador). Probado en la guía de Bühlmann: la verificación de la demo encontró que
  los controles redondeaban los valores (P = 1.9360 contra 1.9374). Modo Tutor socrático (`referencias/tutor.md`):
  sondeo, plan, predecir → enseñar un paso → comprobar, registro de proposiciones en Obsidian y práctica adaptativa con
  pistas mínimas. El Tutor se usa cuando se pide y se ajusta con las sesiones reales.

## v1.38.0 — 2026-11-26
- **Prueba de kit-modelo-negocio con LibreOffice:** cada conversión usa su propio perfil (`-env:UserInstallation`).
  `test_economia.py` tumbó `verificar.sh` 3 veces el 2026-11-26 dentro del sello; la causa no se reprodujo aislada
  (perfil compartido o carga), así que esto quita una causa posible, no está probado que la resuelva.
- **Spec de kit-estudio** movida a `specs/001-kit-estudio/` (estándar del kit), fuera de `docs/superpowers/`.
- **Skill nueva `kit-estudio` (experimental, fase 1: modo Guía):** guías para aprender a fondo un tema matemático o
  estadístico, estilo texto matemático (mapa de dependencias, definición → teorema → demostración sin saltos con cada
  paso justificado) y con actividad obligatoria (predice antes de leer, ejemplo a medias, práctica intercalada,
  «explícalo tú», tarjetas). Base: Dunlosky et al. 2013, Yeo y Fazio 2019 y Bastani et al. PNAS 2025 (un chatbot sin
  restricciones baja el rendimiento posterior). Trae `scripts/verificar_pasos.py`: verifica cada paso simbólico con
  sympy (igual o proporcional), que el revisor numérico de kit-calculo no cubría. Piloto: guía de credibilidad de
  Bühlmann, 21 pasos verificados. `verificar.sh` corre sus pruebas con `uv --with sympy`. `kit-calculo` acota su
  description a resolver o revisar cuentas; aprender un tema va a kit-estudio. Fase 2 (modo Tutor socrático) pendiente.
- **Skill nueva `kit-calculo` (experimental; matemáticas y cálculos con desarrollo):** ejercicios resueltos, apuntes, exámenes,
  derivaciones. Cada resultado y cada igualdad escrita se comprueba con un programa, no solo el final (errata real
  233/64 con el resultado correcto, 2026-11-26). Trae `scripts/revisar_igualdades.py` (sin dependencias, con pruebas;
  copia de pi-harness spec 033, donde `verificar_cifras` lo hace y el arnés lo corre antes de entregar).
  `kit-finanzas` gana la misma regla y usa el revisor con `--dinero` (precio × cantidad al centavo).
- **Instalador, lista de skills:** `instalar.sh` sube `skillListingBudgetFraction` a 0.02 en `settings.json` (solo si no
  hay valor o es menor; `KIT_LISTA=n` lo omite). Claude Code reserva el 1 % de la ventana para la lista de skills y, si
  no cabe, quita la description a las de menor prioridad: el 2026-11-24 había 26-35 skills sin description y
  kit-entregables cargó 9/15 en el disparo real; con 0.02, ninguna sin description y 13/15 (115/129 en total).

## v1.37.0 — 2026-11-24
Skill `kit-entregables` (estructura del entregable por objetivo y sin relleno de IA) y `muletillas.sh` ampliado. Flujo:
PR #114 + council + gate de disparo (21/21, 0 confusiones) + A/B prerregistrados en casos nuevos (v2→v9).
- **Skill `kit-entregables`** (PR #114, adoptada): estructura del entregable por objetivo (11 estructuras con autor) y quita el
  relleno típico de IA. Fuera de la tabla del núcleo (se carga por su description). A/B prerregistrado v2 (9 casos, 3 fuera de muestra): +10 criterios
  de 135 y +1 caso; cumple la regla. Su verificador `firma.py` revisa secciones, orden, título-conclusión, cifra en las dos
  primeras oraciones, huecos sin llenar, notas de proceso dentro del entregable y fecha del cierre.
- **`muletillas.sh`, relleno de construcción:** F13 negación y corrección («No fue suerte. Fue…»), F14 anáfora de tres,
  D6 eslogan «X, no Y» y D7 fragmentos enfáticos («Dos.»), medidos en los discursos del A/B; sin aciertos en informes,
  briefs ni estatus de las mismas corridas.
  F9 ya no marca la raya de una celda vacía de tabla (19 falsos en las corridas del A/B).
- **`kit-entregables` v6:** `firma.py --estructura <e> -` lee el texto por stdin y corre `muletillas.sh` en la misma
  llamada; en vivo, la petición se anuncia en la segunda oración; negritas y flechas en la tabla de relleno.
  `muletillas.sh` suma D8 (negritas de más, umbral 10 por cada 1,000 palabras) y D9 (flechas «→» en la prosa).
- **`kit-entregables` v7:** one-pager a ≤450 palabras con el dato del insumo en la propuesta; la conclusión del estatus
  en dos oraciones con patrón (riesgo con cifra; qué decidir y antes de cuándo); en un discurso no se inventa una fecha
  para el público y el verificador no la pide.
  La guía de la conclusión del estatus vuelve a la de v6 (el patrón de dos oraciones de v7 empeoró el estatus de 3/3 a
  0/3 en el A/B: la decisión quedaba en la tercera oración).
- **`kit-entregables` v8:** `firma.py` compara con el encargo si se pega tras `=== INSUMO ===`: marca las fechas que el
  encargo no trae (alta en discurso y exposición) y avisa de cifras que no salen tal cual en vivo; el discurso no inventa
  plazos, mecanismos ni anécdotas.
- **`kit-entregables` v9:** estructuras `postmortem` (sin culpables, Google SRE cap. 15 y apéndice D) y `pr-faq`
  (Amazon, *Working Backwards*). `muletillas.sh` suma D10 (calcos y errores de norma: «en base a»,
  «impactar», «es por eso que», dequeísmo, quesuismo), D11 (pasiva con «por») y D12 (gerundio al final), según el
  *Libro de estilo* de la UAM; en los 270 entregables de los A/B no aparecieron: son guardia, no mejora medida.

## v1.36.2 — 2026-11-24
`revisar_promesas.py` en `kit-modelo-negocio` y la skill documentada en el INSTRUCTIVO y en COMO-PEDIR.
- **Documentación:** `kit-modelo-negocio` entra a la tabla de piezas del INSTRUCTIVO y tiene plantilla en COMO-PEDIR.
- **`kit-modelo-negocio`:** `revisar_promesas.py` busca promesas absolutas afirmadas («24/7», «ilimitado», «atención inmediata»…) en el texto del entregable, sin necesidad del JSON de hipótesis; la skill lo declara como verificador (`@entregable`). Calibrado con las cuatro hojas del juez del caso 22: 4/4. En el A/B de la compuerta de pi (2026-11-24) la promesa «24/7» falló en todas las corridas porque C9 solo corría con JSON.

## v1.36.1 — 2026-11-24
`/cierre` comprueba la decisión sobre el vault; reglas por código en `kit-modelo-negocio`.
- **`kit-modelo-negocio`, reglas por código:** `coherencia.py` suma C9 (promesa absoluta sin capacidad declarada); `economia_unitaria.py` revisa la ficha por unidad (IVA declarado, comisiones recurrentes o de alta, fuente de cada costo, merma, viabilidad con contribución negativa) y calcula equilibrio, CLTV y recuperación; `libro_xml.py` es el plan B del libro con fórmulas cuando la terminal no puede escribir. La skill declara sus verificadores con `<!-- pih-verificadores: … -->`, que la compuerta de pi (pi-harness, `extensiones/verificadores`) exige antes de entregar.

- `/cierre` ya no deja el vault a criterio sin rastro: `CONTINUAR.md` lleva siempre la línea `Vault: actualizado` (con la ruta de la nota entre backticks) o `Vault: sin cambios — <razón>`. Subcomando nuevo `rotar-continuar.sh vault` lo comprueba (la nota existe, está commiteada en `~/vault` y es de la fecha del cierre) y `backstop-cierre` bloquea una vez al salir si el cierre no lo resolvió. Solo lo exige un cierre hecho con `rotar` (/cierre), no una edición directa de CONTINUAR. Ojo: el primer /cierre de cada proyecto tras actualizar bloqueará una vez hasta que escriba la línea. No escribe notas. Motivo: medido el 2026-11-24, 11 de 19 proyectos con commits en el mes tenían la nota del vault más vieja que su último commit.

## v1.36.0 — 2026-11-23
Skill nueva `kit-modelo-negocio` (permanente por decisión del dueño) y arreglos de anti-secretos y del instalador del entorno.
- **`kit-modelo-negocio` vuelve al kit de forma permanente** por decisión del dueño (DECISIONES 2026-11-23), que deja sin efecto el criterio de retiro: en el caso dorado 03 empató con el kit sin ella (87.27 contra 87.27) y costó 28% menos. Ya no es experimental. Sus filas del banco de disparo pasan a 40-47.
- **(Revertido por el dueño, ver la entrada de arriba.) Se retiraba `kit-modelo-negocio`** (aplicando el criterio fijado al integrarla): en el caso dorado `modelo-negocio-03` (varias sesiones, 5 corridas por brazo) empató con el kit sin ella, 87.27 contra 87.27, y la regla era retirarla con Δ ≤ 0. Se quedan los tres casos dorados en `docs/pruebas/casos-dorados/` como banco de prueba y la prueba de scripts de skills en `verificar.sh`. La skill sigue en el proyecto que la originó. Sale también del banco de disparo (filas 31-38).
- **Skill nueva `kit-modelo-negocio`** (hoy permanente; ver las dos entradas de arriba) (minor; excepción del dueño con el council en contra, se retira si el caso dorado 03 no muestra mejora; DECISIONES 2026-11-23): diseña y evalúa un modelo de negocio con *Business Model Generation*: hipótesis completas en JSON con chequeo de coherencia (`scripts/coherencia.py`, 8 reglas, solo biblioteca estándar, con ejemplo ficticio y `test_coherencia.py`, que `verificar.sh` ahora corre), mapas de empatía por segmento o por actor en B2B2C y, con el canvas aprobado, la estructura de un P&L por segmento y una presentación generados por script (la skill no trae esos scripts). Sale de un caso real terminado; las referencias están generalizadas. El núcleo no cambia: la skill dispara por su description. Banco de disparo: filas 31-38. Incluye cómo actualizar un modelo existente con información nueva. Caso dorado `docs/pruebas/casos-dorados/modelo-negocio-01` (2026-11-22): primera ronda 82.7 contra 91.7 sin la skill; tras corregirla, 96.8 contra 92.3 (+4.5, menos de los 15 que pide el criterio).  Caso dorado `modelo-negocio-02` (actualizar el modelo y entregar el P&L, 2026-11-23): con la description congelada la skill no se activó (−1.2, por la letra del criterio se cierra); tras ampliarla (fila 38 del banco) y correr un brazo agregado, +5.8 (92.0 contra 86.2). Verificación por código (2026-11-23): `coherencia.py` marca segmentos descartados que algo sigue nombrando y `revisar_pl.py` revisa el libro del P&L (recalcula, fórmulas, errores, series pegadas, sensibilidad), con pruebas; `revisar_pl.py` necesita openpyxl y LibreOffice (sin ellos sale con 2 y lo dice).
- **Anti-secretos, falso positivo de `sk-`:** el formato de llave `sk-…` solo cuenta al inicio de una palabra. Un nombre con un «sk-» interior seguido de 20 caracteres o más (por ejemplo `magisk-patched-…`) bloqueaba commits sin credenciales. La llave real sigue bloqueando al inicio del renglón y tras `=`, `:`, espacio, comilla, paréntesis o `_` (pruebas nuevas en `hooks/test-anti-secretos.sh`). También bloquea tras un salto escapado (`\n`, `\r`, `\t`) o un byte codificado de URL (`%3D`), hueco que señaló el council del PR. El patrón de asignaciones no cambia.
- **Instalador del entorno:** `entorno/instalar.sh` fija pi **1.5.0** (antes 1.1.0), la misma versión que ya fija el manifest del entorno privado desde el 2026-11-10 y la que corren las dos máquinas. Con el pin viejo, una instalación nueva dejaba un pi cuatro versiones atrás y la prueba cruzada del entorno privado quedaba en rojo. Mismo piso de Node (≥ 22.19.0, lo declara pi 1.5.0). Solo cambian el pin, sus fixtures y la mención del README.
- **Anti-secretos:** un valor de prueba evidente (`solo-fixture`, `fixture-de-prueba`: minúsculas y guiones con `fixture` o `no-es-credencial` como palabra) ya no bloquea el commit; el 2026-11-10 bloqueó 2 commits de pi-harness por una `apiKey` con el valor `solo-fixture`. Se decide por valor (una llave real en el mismo renglón sigue bloqueando) y los formatos de llave nunca se eximen. El evaluador de valores solo corre si grep halló algo sospechoso; sin python3 el hook es conservador (cualquier «cd»/«-C» en el evento bloquea). Council del PR #110 (tres familias): sin subcadenas («fake», «changeme») ni `process.env`, que dejaban pasar credenciales.

## v1.35.3 — 2026-11-10
Revierte v1.35.2 por decisión del dueño (flujo: PR + sello; gate de disparo por tocar el núcleo: 21/21, pasa).
- **El núcleo y `hooks/kit-chema-contexto.sh` vuelven a como estaban en v1.35.1.** v1.35.2 integró el PR #94, un aporte
  externo, sin autorización expresa del dueño: el agente tomó «fusiónalos si es necesario» como permiso. El kit solo
  cambia por decisión de su dueño. Detalle en `DECISIONES.md` (2026-11-10).

## v1.35.2 — 2026-11-10
El núcleo dice de qué perfil se lee el contexto, igual que el hook (flujo de núcleo: PR + council + gate de disparo).
- **El párrafo «Contexto» del núcleo** decía que el hook cargó `~/.claude/contexto/`. Desde la decisión del 2026-09-25 el
  hook lee el `contexto/` del perfil activo (`$CLAUDE_CONFIG_DIR`, o `~/.claude` sin él) y nunca cae al de otro perfil;
  con el texto viejo, un perfil sin `contexto/` propio recibía del núcleo la orden de leer el de otro. Mismas 5 líneas: el
  núcleo no crece. Aporte del PR #94 (su commit se conserva con su autoría), integrado en este PR.
- Se borra el comentario de `hooks/kit-chema-contexto.sh` que dejaba esta alineación pendiente.
- Council: anthropic, codex y kimi, los tres «aprobada con cambios» (gate de disparo, CI de Linux, el comentario del hook y
  esta entrada); todos integrados. Gate de disparo: núcleo 21/21, cero confusiones de frontera.

## v1.35.1 — 2026-11-10
El hook anti-secretos deja de bloquear HTML con imágenes o fuentes incrustadas (flujo de hook: PR en borrador + council).
- **Los formatos de llave distinguen mayúsculas.** `AKIA…`, `sk-…`, `ghp_…` y `BEGIN … PRIVATE KEY` se buscaban con `grep -i`.
  Cualquier base64 grande traía por azar «aKia» + 16 alfanuméricos y el commit se bloqueaba (2026-11-10: los 7 HTML de una
  propuesta, 34 aciertos, todos dentro de imágenes y de una fuente). Las palabras clave (`Password=`, `API_KEY:`) siguen
  sin distinguir mayúsculas. Prueba en `hooks/test-anti-secretos.sh` (4i), roja antes del arreglo.
- **El mensaje de bloqueo dice qué hacer con un falso positivo:** que el usuario lo revise y haga él ese commit en su
  terminal, sin que el agente rodee el hook. Antes decía «commitea con el hook desactivado», sin forma de hacerlo.
- **Falla cerrado si no puede revisar:** sin temporales o si `git diff` falla, bloquea en vez de dejar pasar el commit.
  Pruebas nuevas: base64 ya preparado en el índice, `sk-`/`ghp_`/PEM en su case real siguen bloqueando, y sin `TMPDIR`
  utilizable o con un `git diff` que falla, bloquea. En una carpeta que aún no es repo (`git init && git add . && git commit`)
  revisa los archivos de la carpeta; antes ese primer commit pasaba sin revisión. Council: anthropic y codex «aprobada con cambios» (integrados), kimi «aprobada».

## v1.35.0 — 2026-11-09
Escalera de modelos al día con Fable 5.2, medida antes de mover nada (flujo de núcleo: PR en borrador + council + gate de disparo).
- **Fable 5.2 reemplaza a Fable 5.1** en el escalón de síntesis y juicio (`sintetizador`, núcleo, kit-propuestas).
  El alias `fable` de Claude Code ya resuelve a 5.2.
- **La latencia deja de justificar el salto a Fable**: 5.2 no sale más rápido que Opus 5.5. Fable cuesta **2×** por token,
  no 2.5×. La regla «esfuerzo antes que modelo» no cambia.
- Evidencia en `docs/pruebas/medicion-fable-5-2.md`. En entregables empata con Opus 5.5 (10/14 contra 10/14, con criterios
  +4 a +6 pp dentro del ruido). En disparo saca 90/90 contra 81/90. Los productores se quedan en Opus 5.5.
- El sintetizador se queda en Fable 5.2 como **continuidad provisional, sin ventaja medida en síntesis**; se revisa con la
  primera medición de síntesis. Council: anthropic, codex y kimi, los tres «aprobada con cambios»; los cuatro cambios están
  integrados (`docs/pruebas/council-v1.35.md`). Precio confirmado en la página oficial el 2026-11-09.
- Gate de disparo de la rama (núcleo sin instalar, Opus): 80/90 sin regresiones, contra 81/90 de v1.34.4.

## v1.34.4 — 2026-10-30
Aviso cosmético del PR #100 en el asistente público, sin cambiar reglas ni núcleo (flujo de script: PR + CI + sello).
- **El plan ya no dice «versión ilegible»** cuando hay un pi ajeno solo en `~/.local/bin` y esa carpeta aún no está en el
  PATH de la sesión: lo lee por su ruta, que es el que quedará primero en el PATH, y muestra ruta y versión. Prueba en
  `entorno/test-instalar.sh` (`test_12g`), roja antes del arreglo.

## v1.34.3 — 2026-10-27
El asistente público de un comando (`entorno/instalar.sh`) deja una sola copia de pi (flujo de script: PR + council + sello).
- **pi 1.1.0** (antes 0.87.0), en una sola variable `PI_VERSION` igual a la del manifiesto privado.
- **Perfil completo:** ya no ofrece pi (lo instala el entorno privado) y retira el pi que este mismo asistente haya
  dejado en `~/.local`, porque tapaba al del entorno en el PATH (máquina nueva, 2026-10-27: configurar-pi.sh se negó).
  Un pi ajeno no se toca, pero el plan lo avisa y el semáforo lo deja en rojo; si no puede retirar el propio, falla
  cerrado antes de delegar.
- **Perfil colega:** el pi propio se lleva a 1.1.0 y no se reinstala si ya está; uno ajeno no se duplica, y si no
  responde a `--version` queda en rojo.
- **Node ≥ 22.19.0** cuando habrá pi 1.1.0 (colega con pi y completo), comparando la versión completa.
- Council: anthropic, codex y kimi, los tres «aprobada con cambios»; cambios integrados salvo la prueba cruzada de
  versiones con el repo privado (pendiente). Sello aprobado sin bloqueantes.

## v1.34.2 — 2026-10-26
Una regla nueva en kit-codigo por corrección repetida del usuario (flujo de mejora por corrección: PR en borrador + council).
- **Antes de declarar algo listo o de pedirle al usuario que lo pruebe, el agente lo recorre en su entorno** (con acceso y
  permiso), por el mismo camino que usará él: servicio, atajo o comando. Confirma que llega a la instancia que él usa y
  mira el resultado visible. Si no puede, dice qué se lo impide, qué verificó y qué falta, y pide la comprobación sin
  darlo por listo. Lo que solo pasó en aislado (offscreen, VM, compositor virtual, mocks) se reporta como «verificado en
  aislado».
- Origen: dos correcciones del mismo fallo (2026-10-20 y 2026-10-26). Council: codex y kimi, ambos «aprobada con
  cambios»; los cambios están integrados. Solo cambia el cuerpo de la skill (sin gate de disparo).

## v1.34.1 — 2026-10-19
El hook anti-secretos falla cerrado en Claude Code; sin cambiar reglas ni núcleo (flujo de script: PR + CI + sello).
- **Si `anti-secretos.sh` truena o se pasa de tiempo, el commit ya no entra.** Claude Code deja pasar la acción cuando
  un hook no arranca, vence o sale con un código inesperado, salvo `onFailure: "block"` (Claude Code 2.1.295).
  Comprobado el 2026-10-19 con Claude Code 2.1.296 y un hook que sale 1: sin la opción el comando corrió; con ella se
  bloqueó. pi ya bloqueaba en esos casos. Se declara también `timeout: 30` (no tenía).
- `sello-push` no cambia: falla abierto a propósito ante errores de entorno y lo anota (está documentado en el hook).
- `verificar.sh` exige `onFailure: "block"` y timeout en los hooks de seguridad de los dos manifiestos.

## v1.34 — 2026-10-19
Se retira una regla del núcleo por su propio criterio de retiro; núcleo 140 → 137 líneas. Nada se agrega. Acta:
`docs/pruebas/council-v1.34.md`.
- **Retirada la v1.22** («Toda tabla o lista de resultados […] toma sus valores de la salida que los produjo, sin
  volcarla entera; lo que no puedas comprobar tras intentarlo va como "sin comprobar", nunca de memoria»). Al entrar
  (PR #47) fijó su criterio: «si en 30 días no baja ese patrón en los juicios del advisor, se retira». **Evidencia,
  contada como es** (panel de tres familias, 2026-10-19, ventanas de 25 días antes y después):
  - con el regex de la métrica: antes 12 alertas, 5 juzgables, 0 fallos confirmados (7 sin juicio posible: su sesión
    ya no existe); después 19 alertas, 19 juzgadas, 12 fallos confirmados;
  - el regex no capturaba casos que motivaron la regla (el de «probado a 5 anchos» quedó fuera). Con un filtro más
    amplio sobre todos los juicios: antes 7 fallos confirmados de 81 juzgados; después 41 de 163 (33 en pi; 7 en
    Claude Code, casi todos de evals; 1 sin arnés registrado);
  - no se separaron los dos modos que pidió el council de la v1.22 (fabricar un valor contra leer mal una salida).
  Con ningún recuento ni denominador baja el patrón: no hay señal de efecto atribuible. Se midió al día 25 de 30:
  cinco días no voltean esos conteos, y esperar dejaba la regla sin veredicto en su fecha.
- **Qué se pierde, dicho como es:** permanece la obligación general de verificar antes de declarar listo y de dar el
  estado al cierre (con «sin comprobar», v1.32), y el presupuesto de contexto («nunca un volcado»). Se retira la
  instrucción transversal de tomar cada valor de su salida y marcar individualmente lo no comprobable tras intentarlo;
  las reglas por dominio (kit-analisis-datos, kit-finanzas, kit-research, agente `verificador`) permanecen. Como
  capacidad, `verificar-cierre` de pi-harness compara afirmaciones de «subido/terminó» contra datos (en prueba).
- Council (Anthropic, OpenAI, Kimi): 3 × aprobada con cambios, aplicados. Gate de disparo con el núcleo de la rama: 83/90, sin regresiones (`main` del 2026-10-08: 84/90; una sola baja de 1 corrida).

## v1.33.1 — 2026-10-13
Arreglos de protecciones que fallaban en silencio, sin cambiar reglas ni núcleo (flujo de script: PR + CI + sello, sin
council, como la v1.32.1). Salen de una auditoría de solo lectura con verificación cruzada entre familias de modelos;
cada caso nuevo se comprobó en rojo contra el código que corrige.
- **`anti-secretos.sh` dejaba pasar secretos en diffs grandes.** Con `pipefail`, `grep -q` cerraba la tubería al primer
  hallazgo, el productor moría por SIGPIPE (141) y el `if` salía falso: con 25 000 líneas el hook devolvía 0. Ahora el
  diff va a un archivo y se busca sin `-q`. Además escanea lo que el commit va a incluir y aún no está en el índice:
  `-a`/`--all` (también en grupos como `-am`), `git add … && git commit` y `git commit <ruta>`/`-- <ruta>` (cambios sin
  preparar y archivos nuevos no ignorados, completos, saltando binarios, juzgados por la salida de grep y no por su
  código, que un enlace roto volvía 2). Lo revisa en el repo correcto: el de `cd X &&`, el de `git -C <ruta>` (con `~` y
  `$VAR` expandidos), también con separadores pegados o en subshell (`cd r;`, `(cd x && …)`), y desde su raíz aunque
  el hook corra en una subcarpeta. **Bloquea** cuando no puede saber qué revisar: `git -C` o `cd` a una ruta que no
  existe, `cd -`, `cd $(…)`, `--git-dir`/`--work-tree` y `GIT_DIR=`/`GIT_WORK_TREE=`. Un `-m a` no cuenta como `-a`.
  Prueba nueva `hooks/test-anti-secretos.sh` (secretos sintéticos).
- **`sello-push.sh revisar` borraba el worktree de otra revisión en curso** (todo `sello-wt-*`) y, si no lograba crear
  el suyo, corría las pruebas en el árbol real, acreditando cambios locales que el commit no trae. Ahora cada worktree
  lleva un dueño (`.git/kit-chema/sello-wt/<nombre>.pid`) y solo se limpian los de procesos muertos o sin dueño; sin
  worktree aislado sale con código 2 y sin sello. Autotest: revisión viva intacta, muerta limpiada, sin worktree → rc 2.
- **`rotar-continuar.sh` anunciaba éxito tras fallar.** `rotar` decía «CONTINUAR.md creado» aunque `mkdir`/`cp`
  fallaran (ahora rc 1 y conserva el borrador), y `reconciliar` sin ancla decía «fresco» con una carpeta ilegible
  (ahora rc 3, «no se puede reconciliar»).
- **`instalar.sh` no actualizaba hooks ya registrados:** un cambio del fragmento (el `timeout` del sello, 5 → 10) nunca
  llegaba a una instalación existente. Ahora actualiza los campos que administra el kit y conserva los que agregó el
  usuario (`statusMessage`). `verificar.sh` lo prueba reinstalando dos veces en un directorio desechable.
- **CI:** gitleaks escanea también los commits del PR (`gitleaks git` sobre base..head, con historial completo), no solo
  el árbol final: un secreto agregado y borrado dentro del PR ya no pasa.

## v1.33 — 2026-10-09
Una regla nueva en el cuerpo de `kit-analisis-datos` (párrafo al final del
paso 1 de «Proceso» y una pregunta del checklist) y de `kit-presentaciones` (una pregunta del checklist). Núcleo y
descriptions intactos: el gate de disparo no aplica. Acta: `docs/pruebas/council-v1.33.md`.
- **Buscar lo que ya se hizo antes de dar un dato por inexistente**, de cerca a lejos y en cualquier formato (gráficas
  incluidas: extraerlas y declarar la precisión), solo lectura y solo del mismo entregable; usar lo recuperado solo para
  completar lo faltante y si cuadra; «no localizado en las fuentes revisadas» si no aparece; lo que la última entrega
  perdió se reporta y se pregunta, sin reincorporarlo.
- **Evidencia, contada como es:** la v4 del texto no cumplió su prerregistro (4 de 5 condiciones: trampas 0/6 → 5/6 y
  1/6 → 6/6; un control 3/3 → 2/3). El dueño abrió el PR como excepción; council de tres familias: aprobada con cambios,
  condicionada a re-medir este texto con el criterio original. **Re-medición cumplida** (5 de 5, n=6 por brazo): trampas
  0/6 → 5/6 y 1/6 → 6/6; controles 6/6 en ambos brazos (la lámina única, que la v4 había bajado a 2/3, queda 6/6).
  Buscar cuesta +21–36 % de tiempo solo cuando falta un dato. Desviaciones declaradas en el acta: los brazos sin regla
  de las trampas se reutilizaron de la v4 (no dependen del texto) y los tokens no se midieron (el runner no los guarda).
  Vigilancia de 90 días y umbrales de retiro en el acta.

## v1.32.2 — 2026-10-08
Segundo arreglo del helper `rotar-continuar.sh`, sin cambiar reglas ni núcleo.
- **La ruta por fecha de `reconciliar` no respetaba `.gitignore`.** Cuando el encabezado no trae ancla de commit,
  `reconciliar` compara fechas de modificación; un log que el propio proyecto escribe al correr, ignorado por git,
  marcaba rancio un cierre fresco. Ahora, dentro de un repo, lo que git ignora no cuenta (`git check-ignore`); lo
  rastreado sí, aunque case con un patrón. Fuera de un repo todo lo nuevo sigue contando.
  Un archivo re-incluido con `!patrón` sí cuenta. Todo fallo del filtro (git que no responde, Python ausente o
  que truena) cierra hacia «rancio», nunca hacia «fresco». El filtro va en Python y no en awk (`RS="\0"` no es
  portable a mawk ni a BSD) y devuelve solo la primera ruta, sin EPIPE con miles de archivos (avisos de los sellos
  5a4ec66 y a8c3426).
- El mensaje de esa ruta decía «sin git» aunque el proyecto fuera un repo; ahora dice «sin ancla de commit».
- Autotest: casos de archivo ignorado (fresco), rastreado que casa con `.gitignore` (rancio), nuevo sin ignorar
  (rancio), `check-ignore` que falla (rancio), filtro que truena (rancio), `!patrón` (rancio) y sin repo (rancio),
  con `touch -t` (POSIX). Cada caso nuevo se comprobó en rojo contra la versión que corrige.

## v1.32.1 — 2026-10-08
Arreglo del helper `rotar-continuar.sh`, sin cambiar reglas ni núcleo.
- **`reconciliar` y `anclar` miraban el repo entero, no la carpeta del proyecto.** Un proyecto que vive en una
  subcarpeta de un repo compartido (las presentaciones) heredaba lo sin rastrear y los commits de sus carpetas
  hermanas: el 2026-10-08 dos presentaciones salían rancias por archivos de una carpeta inbox hermana, y una de ellas
  se había cerrado con `cierre limpio: no` por lo mismo. `git status`, `git diff` y el conteo entre ramas llevan
  ahora `-- .`. Autotest: caso nuevo de repo compartido (carpeta hermana sucia o commiteada → fresco; la propia →
  rancio); con el código anterior falla en 3 aserciones.

## v1.32 — 2026-10-08
Una regla sustituida; núcleo 139 → 140 líneas (tope 150). Council de tres familias (Anthropic Opus 5.5, OpenAI Astra,
Kimi K3): 3 × aprobada con cambios, síntesis del agente `sintetizador`; acta en `docs/pruebas/council-v1.32.md`.
- **Núcleo, «Terminado significa verificado»:** al cerrar una tarea, o si preguntan si algo quedó, **la primera frase
  da el estado (sí, no, a medias o sin comprobar)**; luego, en palabras llanas, lo hecho, lo que falló o quedó fuera y,
  si la hay, la decisión que le toca al usuario. Sustituye la frase de la v1.23, no se apila. **Evidencia, contada como
  es:** la regla de la v1.23 **no** cumplió su condición de retiro (≥2 correcciones del tema en la ventana): de las 4
  correcciones que el juez semanal agrupó entre el 2026-09-29 y el 10-01, solo 1 es de cierre («no entendí lo que
  dijiste, ¿quedó bien o no?»); las otras 3 son explicaciones confusas de un término. El cambio es un **ajuste por
  recurrencia** de la misma queja (09-21 «dime cómo quedó y qué falta» → 09-29 «¿quedó bien o no?») y un ensayo
  reversible. Lo único nuevo y comprobable es el estado en la primera frase; «sin comprobar» entra por pedido del
  council (un sí/no sin evidencia sugiere más certeza de la que hay). Lo de definir términos **no** entra al núcleo (el
  council de la v1.23 ya vio que choca con «al equipo técnico se le puede hablar en detalle»); sigue en el contexto
  personal del dueño. **Qué paga la línea:** el margen (11 → 10 líneas al tope; GOBERNANZA exige remoción solo a menos
  de 10). Gate de disparo: núcleo 21/21 y 0 confusiones de frontera no benignas, también tras rebasar sobre la v1.31.1. **Vigilancia:** hasta el 2026-11-07 en
  `~/.claude/kit-chema/reglas-vigiladas.json`; se retira si hay ≥2 correcciones del tipo «¿quedó o no?» **confirmadas a
  mano por el dueño**, clasificando todas las que agrupe el juez; las de explicación de términos se anotan aparte.
  El dueño confirmó la clasificación 1 de 4 el 2026-10-08.

## v1.31.1 — 2026-10-08
Limpieza ortográfica del núcleo, skills, agentes, comandos y plantillas, sin cambiar reglas ni frases gatillo.
- Rayas espaciadas sustituidas por puntuación española y prefijos unidos; se conservan nombres de archivos y
  contratos del helper. Las actas históricas no se reescriben.
- El council detectó un efecto no cosmético: `: ` dentro de descriptions sin comillas rompía YAML estricto.
  Se entrecomillaron 11 descriptions y `verificar.sh` vigila esa clase de error sin dependencias nuevas.
  Validación con el parser de pi: 20 frontmatters válidos. Gate final completo: 30/30 peticiones, sin errores.
- Informes originales del council archivados; dos síntesis independientes coinciden en 5 de 6 clases de hallazgos
  accionables y en el veredicto. Es evidencia de trazabilidad y una sonda de estabilidad, no de mejores decisiones.
  Acta: `docs/pruebas/council-v1.31.1.md`.
- `cegar.sh`: segundo uso real documentado; marcó una ruta interna que el productor no veía, no una fuga efectiva.
  No cambia el umbral de retiro ni se atribuye beneficio que no se midió.

## v1.31 — 2026-10-06
Ronda pstack 3 (corrida ultracode uc-202610061430-aogq): los candidatos 5 a 8 de la lista de pstack
(`cursor/plugins/pstack`, commit df58112, MIT © Lauren Tan), cada uno con veredicto medido sin modelos. Núcleo y
descriptions intactos (el gate de disparo no aplica). Acta-propuesta: `docs/pruebas/pstack-ronda-3.md`; council: `docs/pruebas/council-v1.31.md` (aprobada con cambios, aplicados).
- **Arena en `kit-orquestacion`** (de `arena`): un párrafo la pone como excepción medida a «un solo escritor».
  Dos o tres intentos en copias aisladas, juez que ve letras y dice qué caso no cubre ninguno, integrador que decide qué
  hace con él. Evidencia: la medición de pi-harness (3 rondas, 10 tareas). En 8 un intento ya daba el máximo; en
  las 2 que discriminan, la arena superó al intento promedio en 5 de 7 configuraciones, y con cinco intentos el juez
  siguió a la mayoría equivocada; con una sola familia los intentos tienden a equivocarse igual.
- **Cegado al comparar variantes** (del playbook `eval`): una viñeta en «Cómo se verifica» y `scripts/cegar.sh`.
  `revisar` marca lo que delata la medición en el encargo y la carpeta del candidato; `etiquetar` copia cada intento
  a una letra al azar con el mapa fuera de lo que ve el juez. En los encargos reales de la arena de pi-harness marcó 6
  de 6 con fuga («habrá pruebas ocultas») y 0 de 4 ya corregidos; 0 falsos positivos en 57 pedidos normales. Su
  `autotest` (40 casos, sin red) entra solo en `verificar.sh` y falla con cada rotura a propósito. Integrado de una
  arena de tres soluciones (nota en `docs/pruebas/ARENA-uc-202610061430-aogq.md`): lector que falla cerrado ante
  enlaces y archivos especiales, y los casos de fuga que ninguna solución detectaba. Apunte en `docs/pruebas/RUNBOOK.md`.
- **No entran:** el registro de decisiones auditado (`show-me-your-work`), porque el kit ya cubre sus piezas y un
  verificador de punteros de evidencia acertaría a lo más 3 de 26 marcas en 38 proyectos locales; y «si la duda se
  resuelve corriendo algo, córrelo», que ya está cubierto: solo 2 de 65 preguntas reales al usuario caían en la
  regla, y ambas las cubre `kit-codigo`.

## v1.30 — 2026-10-01
Ronda pstack 2 (corrida ultracode uc-202610012332-fav8): dos piezas de pstack (`cursor/plugins/pstack`, commit
fae2c6e, MIT © Lauren Tan) adaptadas, cada una revisada por otra familia de modelos que corrió las pruebas y rompió
el código a propósito. Núcleo y descriptions de skills intactos (el gate de disparo no aplica).
- **El council clasifica cada hallazgo** (de `interrogate`): el `sintetizador` pone cada hallazgo en una sola clase,
  actuar, considerar, anotado o descartado, con su razón y quién lo aportó, y entrega un mapa de acuerdos entre
  evaluadores (familia y lente de cada uno). `kit-propuestas` suma un párrafo en «Veredicto» (1 adición neta).
  Evidencia: `docs/pruebas/resintesis-council-v1.11.md` rehace el acta v1.11; el veredicto no cambia, cambian 4
  hallazgos de trato y se ve el filtro (el original aplicó 13 de 14 y no descartó ninguno).
- **`/por-que <algo>`** (de `why` y `recall`): `scripts/por-que.sh` junta la evidencia citada de git (log --follow,
  blame, pickaxe), `DECISIONES.md`, `CONTINUAR.md`, `docs/bitacora.md` y el vault, con topes y fallo cerrado; no lee
  transcripciones de sesiones ni `*.jsonl`, ni siguiendo enlaces. Su `autotest` (sin red, sin tocar el HOME real)
  entra solo en `verificar.sh`; el revisor confirmó que tumba al quitar las exclusiones o al tragarse un error de git.
  Del council y del gate: un archivo borrado ahora sigue su historia (antes caía a una búsqueda por contenido),
  `/cierre` o `../x` se buscan como término, y un repo o vault alcanzado por un enlace (`/home` en Fedora Atomic)
  ya no queda excluido.
- **Prueba de uso real de `/por-que`** (condición del council): agentes nuevos, calificación ciega por otra familia.
  En este repo, muy documentado, empata con el modelo solo (cero inventos en ambos). En un repo desordenado (305
  commits, razones solo en git) sube las afirmaciones citadas de 73% a 88% y la cobertura de 12/14 a 14/14, sin
  inventos en ninguno. Entra con criterio de retiro: si en los primeros 5 usos reales no aporta una cita o un commit
  que la pregunta simple no habría dado, vuelve a borrador.
- Acta del council, con los reportes del panel archivados: `docs/pruebas/council-v1.30.md`.

## v1.29 — 2026-09-30
**Instalar todo con un comando.** `entorno/instalar.sh`, el asistente público (corrida ultracode «entorno portable»):
`curl -fsSL https://raw.githubusercontent.com/chemaw8/kit-chema/main/entorno/instalar.sh | bash`. Detecta la
distro (pacman, apt, dnf), instala lo base, `uv` y Claude Code, clona e instala el kit y cierra con un semáforo que
da el arreglo de cada ✗. Perfil `colega` (kit, y pi si se pide) o `completo`, que pasa el control al asistente
privado de un repo de entorno (`--entorno dueño/repo`). Núcleo y descriptions intactos.
- **Evidencia:** 25 pruebas sin red ni sudo, conectadas a `verificar.sh` (y por tanto al CI), con mutaciones que
  demuestran que las de seguridad atrapan lo que cuidan. Revisión cruzada de otra familia (con cambios, aplicados).
  Instalación real en contenedores limpios: Debian bookworm, todo en verde salvo el login (que pide a una persona);
  Arch, la primera corrida encontró que npm ≥ 11 bloquea el instalador de Claude Code y el kit no se instalaba;
  corregido con `--allow-scripts` y el kit ya no depende de que Claude Code funcione.

## v1.28.1 — 2026-09-30
Solo documentación: `COMO-PEDIR.md` explica paso a paso cómo usar `/crear-verificacion` (sección 8) y el revisor
de señales de IA antes de mandar un texto (sección 9), para quien use el kit sin haber seguido la ronda pstack.

## v1.28 — 2026-09-30
Primera corrida real de `/crear-verificacion`, la condición que dejaron los councils v1.26 y v1.27. Pasó, así que
entran las dos piezas que esperaban: `kit-codigo` propone el comando en una app sin «Probar de verdad» y
`/proyecto-init` lo ofrece una vez. Núcleo y descriptions intactos. Detalle en `docs/pruebas/council-v1.26.md`.
- **La corrida:** un agente nuevo (Opus 5.5) corrió el texto del comando en un clon limpio de la app piloto, sin
  mapa previo. Generó mapa y script; su script detectó los dos defectos que el agente sembró (la suite, 72/72 en
  verde) y **un tercero que sembró el autor sin que el agente lo supiera** (un contador del admin), y salió 0 con
  el código sano. Sin residuos: sus servidores detenidos, ningún puerto abierto y ningún dato fuera del prefijo.

## v1.27 — 2026-09-30
Cierra el pendiente del council v1.26 sobre la raya y conecta las piezas de pstack al trabajo diario. Núcleo y
descriptions intactos (el gate de disparo no aplica). Acta y evidencia: `docs/pruebas/council-v1.27.md`.
- **El revisor de señales de IA vuelve al checklist de `kit-redaccion`.** Condición del council v1.26: un A/B que
  separara kit de modelo. Opus 5.5, 5 encargos × 2 × 3 brazos: sin kit, 0 de 10 textos con raya espaciada; con kit,
  2 de 10; con el kit sin rayas, 1 de 10. **No concluyente** (0/10 contra 2/10, Fisher p ≈ 0.47). Entra por su bajo
  costo y porque el chequeo a la salida cubre cualquier fuente: el kit tiene 2.9 rayas espaciadas por 1,000
  palabras y las notas de trabajo 10.9, aunque esas notas no estaban en el A/B. Si el script falta, se revisa a mano.
- **Regla F12 del revisor: prefijo con guion** (`multi-agente`, `re-ejecutar`), contra la Ortografía de la RAE
  (2010): el prefijo va junto a la base y el guion solo ante sigla, número o mayúscula. Calibrada: 0 en texto humano,
  16 en 11 entregables reales, 15 en el propio texto del kit; respeta rutas, nombres de archivo y código.
- **Uso automático de lo que ya existe**: `kit-codigo` pide correr el «Probar de verdad» de la ficha antes de dar por
  terminado un cambio en una app con interfaz o servicio. Proponer `/crear-verificacion` donde falta queda en espera
  de su primera corrida real (el council lo quitó por falta de evidencia). Tabla en el README con el estado de cada
  pieza. La instalación manual del README ahora copia `scripts/`.

## v1.26 — 2026-09-30
Ronda pstack (skills de Lauren Tan para Cursor, MIT): se copian piezas medidas, no el tamaño. Un comando nuevo y un
script; núcleo y descriptions intactos (el gate de disparo no aplica). Council de tres familias: 3 × aprobada con
cambios, aplicados; síntesis: aprobada con cambios. Acta, evidencia y pendientes: `docs/pruebas/council-v1.26.md`;
análisis: `investigacion/2026-09-30-pstack-y-mercado.md`.
- **`/crear-verificacion`** (de `create-verification-skill`): le deja a una app con interfaz o servicio un mapa en
  `docs/verificacion/` y un script que la recorre como usuario, guarda evidencia fuera del repo y limpia, probado
  con un defecto sembrado. **Evidencia:** en el piloto, el script detectó un defecto de una ruta con la suite 72/72
  en verde; con el mapa, agentes nuevos recorrieron la app real 3/3 contra 0/3 sin él (n=3, provisional). **El texto
  del comando no se ha ejecutado como comando:** el piloto midió el mapa y el script hechos a mano. Una línea en la
  plantilla de ficha (`/proyecto-init`) y otra en el árbol del estándar de proyectos (`kit-codigo`).
- **`scripts/muletillas.sh`**, opcional y fuera de todo checklist: señales de texto de IA en español, calibradas (0
  falsos positivos en texto humano de 2021). La línea que lo pedía en `kit-redaccion` se retiró por el council: la
  raya espaciada aparece en 11/11 entregables, pero el kit mismo la usa en 41 líneas de skills y núcleo (39 tras esta versión) y la medición no separa kit de
  modelo. Pendiente: A/B con el mismo modelo, con y sin kit. Mientras, `kit-redaccion` quitó esa raya de su título
  y su cuerpo.

## v1.25 — 2026-09-29
Una regla nueva en el cuerpo de `kit-analisis-datos` y `kit-finanzas`; núcleo y descriptions intactos (el gate de
disparo no aplica). Council de tres familias: aprobada con cambios (2 × aprobada, 1 × con cambios, aplicado: el
checklist de finanzas pregunta por las dos ramas). Evidencia, acta y umbral de retiro: `docs/pruebas/council-v1.25.md`.
- **Lo que no cuadra gobierna el resultado; no se queda en una nota.** Si el insumo prueba cuál lectura vale, se
  corrige antes de calcular y el titular sale corregido. Si no alcanza, el renglón queda como discrepancia con las dos
  cifras, sin escoger una ni inventar otra. **Evidencia:** en la línea base de entregables, el agente detectaba la
  anomalía pero titulaba con la lectura literal (canal mal etiquetado en un P&L, 0/3) o escogía por su cuenta una
  cifra cobrable (monto declarado que no cuadra con su cálculo, 1/3). A/B con el texto de las skills inyectado (Opus,
  3 corridas por brazo, contra las mismas skills sin la regla): **0/3 → 2/3** y **0/3 → 3/3**; dos controles que hoy
  pasan quedan en 3/3 con la regla. 30.91 USD nominales. Evidencia provisional: n=3 por brazo.
- **Hallazgo del instrumento:** la línea base de evals-entregables no carga skills (el productor corre «sin
  herramientas»); mide el núcleo. Una regla en una skill no mueve esa línea base.

## v1.24 — 2026-09-29
Una regla nueva en el núcleo, pedida por José; núcleo 137 → 139 líneas (tope 150, quedan 11). Council de tres
familias: 3 × aprobada con cambios, aplicados (`docs/pruebas/council-v1.24.md`).
- **«Esfuerzo proporcional al riesgo»: calcular o analizar dinero del negocio no es trivial.** Precio a cobrar, costo
  o margen cargan `kit-finanzas` aunque la cuenta sea simple; consultar un precio público o convertir unidades sí es
  trivial. **Evidencia:** en el disparo real (evals-entregables spec 005, Opus con el núcleo), «¿Cuál es el margen si
  vendemos el paquete en 85 mil pesos?» cargó la skill 0 de 3 veces y, con los costos a la mano, 1 de 3. La description
  ya dice «margen de»: la apagaba la regla hermana «tarea trivial → respuesta directa». El council pidió cambiar el
  disparador de «una cifra de dinero» a «calcular dinero», quitar «cotización» y medir antes de fusionar.
- **A/B del disparo real antes de fusionar** (lo pidió el council; banco `evals-entregables/specs/005-disparo-real/
  banco-dinero.md`, Opus, 4 corridas por caso y por brazo). Cuatro cálculos de dinero con los costos a la mano:
  **7/16 → 16/16**. Cuatro controles triviales (precio público, conversión con tipo de cambio dado, suma del súper,
  ortografía de una frase con «100 pesos»): **0/16 → 1/16**, una conversión, que respondió en dos líneas. Umbral de
  retiro: más de 20 % en los controles. 7.43 USD nominales.
- **Gate de disparo:** 21/21, sin confusiones de frontera (Sonnet 5.5). No lee el núcleo, así que aquí solo confirma
  que las descriptions no cambiaron; el efecto lo mide el A/B del disparo real.

## v1.23.2 — 2026-09-29
Integra dos PR que llevaban semanas abiertos; núcleo y descriptions intactos (el gate de disparo no aplica).
- **El hook de contexto y `/init-contexto` siguen a `CLAUDE_CONFIG_DIR`** (PR #48, de franciscopedroza-stack). Con dos
  perfiles de Claude Code en una máquina, el perfil lanzado con `CLAUDE_CONFIG_DIR` recibía el contexto de
  `~/.claude`, es decir, el de otro ámbito. Ahora el hook lee `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/contexto/` y no cae
  a `~/.claude`; sin la variable, nada cambia. `hooks/test-kit-chema-contexto.sh` trae 7 casos. Se integró sobre main
  a mano porque chocaba con v1.22.3: las plantillas se siguen tomando de `ORIGEN` (plugin o
  `~/.claude/plantillas-kit`), y solo el destino sigue al perfil. Pendiente, como decía el PR: el núcleo aún nombra
  `~/.claude/contexto/`; alinearlo va aparte y con gate de disparo.
  **Migración:** si usas un perfil con `CLAUDE_CONFIG_DIR` y dependías de que leyera `~/.claude/contexto/`, ese
  perfil deja de recibir contexto. Copia la carpeta (`cp -r ~/.claude/contexto "$CLAUDE_CONFIG_DIR"/`) o corre
  `/init-contexto` en ese perfil y llénalo con lo de su ámbito.
- **GOBERNANZA: por qué la mejora por corrección nunca se auto-aplica** (rescate del PR #37, borrador desde el
  2026-09-08). Entra la evidencia del paper de Prime Agent en versión corta y el hueco de mínimo privilegio en Diferido.
  **No entra** el párrafo de 18 líneas para `kit-orquestacion`: sale de una sola corrida de otro dominio, el propio
  texto admite que no compara ancho contra profundo, y se pagaría cada vez que carga la skill.

## v1.23.1 — 2026-09-29
Arreglo del gate de push; núcleo y descriptions intactos (el gate de disparo no aplica).
- **`sello-push.sh revisar` fija HEAD al arrancar y avisa si cambió mientras revisaba (salida 4).** Si el commit se
  lanzaba en el mismo bloque que `revisar`, el Python leía el HEAD anterior, lo sellaba y la salida decía «aprobado»
  aunque el commit nuevo no estuviera revisado. El push no pasaba sin sello, así que no subió nada sin revisar, pero el
  agente creía que sí. Pasó tres veces el 2026-09-28, con la trampa ya anotada: hacía falta que lo detectara el script,
  no la memoria del agente. Si no hubo sello (salida 2 o 3), se conserva ese código y solo se añade el aviso.
  Casos nuevos en el autotest: 11b (commit durante la revisión), 11c (commit entre fijar HEAD y leerlo, con el
  gancho de prueba `SELLO_TRAS_FIJAR`) y 11d (revisor caído y commit a la vez). Se comprobó que cada uno falla sin
  su parte del arreglo; 11c y 11d salen de los dos avisos del propio sello.
- **`/revisar-antes-de-subir`:** paso 5b para la salida 4.
- **Ficha del repo:** con `main` protegido, el aviso de `reconciliar` («el cierre se ancló en la rama X») es lo esperado
  al retomar, no un estado rancio.

## v1.23 — 2026-09-28
Dos reglas nuevas; núcleo 136 → 137 líneas (tope 150). Council de tres familias (Anthropic Opus 5.5, OpenAI Astra,
Kimi K3): 3 × aprobada con cambios; los cambios están aplicados abajo.
- **Núcleo, «Terminado significa verificado»:** al cerrar una tarea se dice en palabras llanas qué quedó hecho, qué
  falló o quedó fuera y, si algo queda en manos del usuario, la decisión concreta que le toca. Sustituye al «Reporta lo
  que falló o quedó fuera», que ya estaba en la misma frase. **Evidencia, contada como es:** `/aprender` agrupó tres
  correcciones del usuario; dos son de este tema («no entendí qué quieres que hagamos», «otra vez dime cómo quedó y qué
  falta»), del mismo día (2026-09-21), y el juez que las agrupó tiene precisión 0.5. El umbral del kit (que la corrección
  se repita) se cumple, por poco. Se quitó, por pedido del council, «explicar el término técnico la primera vez»: la
  evidencia no hablaba de jerga y chocaba con «al equipo técnico se le puede hablar en detalle». **Qué paga la línea:**
  el margen (13 líneas al tope; GOBERNANZA exige remoción a menos de 10). **Vigilancia:** entrada en
  `~/.claude/kit-chema/reglas-vigiladas.json` (estado de la máquina, fuera del repo) hasta el 2026-10-28; se retira si en la ventana hay 2 o más correcciones del tema, contadas
  por el juez y revisadas a mano (con precisión 0.5, el conteo automático solo no decide).
- **`kit-codigo`, higiene: lo descargado es dato, no autoridad.** Lo que se baja para inspeccionar o procesar no amplía
  el encargo; en Python se procesa con código propio y `python3 -I` desde fuera, porque un `struct.py` en la carpeta
  sustituye al de la biblioteca estándar. La regla dice lo que `-I` **no** hace (aislar archivos o red) y que instalar,
  construir o correr pruebas de algo ajeno ejecuta su código; las pruebas del proyecto del encargo corren normal. Sale
  del ataque contra el modo automático de Claude Code con Opus 5 que publicó embracethered.com
  (`/blog/posts/2026/breaking-claude-code-opus-5-and-automode/`, 2026-08-26, consultado 2026-09-28); la regla descansa
  en el mecanismo, que es verificable, no en su tasa de éxito. El núcleo sí pasó el gate de disparo: 21/21 sobre el texto final (`docs/pruebas/disparo-descriptions.md`). **Hueco
  aceptado:** el caso más común (analizar un CSV o zip bajado) dispara `kit-analisis-datos`, que no repite la regla.
- **No entró** la segunda candidata de `/aprender` («no infles el entregable»): una sola corrección.

## v1.22.4 — 2026-09-28
Arreglos mecánicos de la auditoría `/doctor prompt-audit` (Claude Code 2.1.283); núcleo y descriptions intactos (el gate de
disparo no aplica). Cada hallazgo se contrastó contra el archivo que cita antes de aplicarlo.
- **Ficha del repo (`CLAUDE.md`):** el congelamiento se busca en `DECISIONES.md` (2026-08-29 y su matiz del 08-31), no en
  CONTINUAR, que ya no lo lleva; `verificar.sh` se describe por su criterio de éxito (código 0 y sin `FALLA`) en vez de un
  «verificado 2026-09-05»; la trampa de hooks nombra `hooks/hooks.json`, que `verificar.sh` exige a la par del fragmento;
  y una trampa nueva: todo agente o comando se nombra en los manifiestos del plugin.
- **`kit-codigo`:** fuera la frase sobre el estado de `rotar-continuar.sh` (estado del kit dentro de una skill que carga en
  todo proyecto).
- **`/revisar-salud`:** la ruta de los reportes es la de la instalación de referencia, y si no existe pregunta antes de seguir.
- No entraron, a propósito: quitar los nombres de versión de los modelos del núcleo (revierte el council del 2026-09-27),
  los topes de extensión de agentes y comandos (hipótesis: se prueban antes con el banco de `docs/pruebas`) y la poda de
  repeticiones en `kit-propuestas` (es el mandato anti-anclaje del council; la redundancia ahí se conserva).

## v1.22.3 — 2026-09-28
Arreglo de un comando; núcleo, skills y descriptions intactos (el gate de disparo no aplica).
- **`/init-contexto` no copiaba nada si el kit se instaló con `instalar.sh`:** leía las plantillas de
  `${CLAUDE_PLUGIN_ROOT}/contexto/`, variable que solo existe cuando el kit corre como plugin; sin ella buscaba en
  `/contexto/*.md` y terminaba con `cp: cannot stat`. Lo encontró `/doctor prompt-audit` (Claude Code 2.1.283) y se
  reprodujo en un HOME temporal antes de tocarlo.
- `instalar.sh` deja además una copia intacta de las plantillas en `~/.claude/plantillas-kit/contexto/` (del kit, espejo que se
  rehace en cada instalación: una plantilla retirada del kit no se sigue reponiendo; las de `~/.claude/contexto/` siguen sin tocarse). El comando usa
  `${CLAUDE_PLUGIN_ROOT:-$HOME/.claude/plantillas-kit}/contexto`, el mismo patrón de respaldo que los otros comandos, y
  si no encuentra plantillas lo dice y sale con error en vez de fallar a medias.
- Probado en HOME temporal: sin plugin con todo presente (no toca nada), sin plugin con una faltante (la repone y deja
  intacta una ya editada), como plugin (repone desde el plugin) y sin plantillas (error claro, rc=1).

## v1.22.2 — 2026-09-28
Nombre del modelo al día; ninguna regla nueva y el núcleo sigue en 136 líneas.
- **«Opus 5» → «Opus 5.5»** en la escalera de modelos del núcleo, en su lista de agentes listos (`evaluador-council`,
  `lector-fresco`; sus fichas no cambian: declaran el alias `opus`), en el council de `kit-propuestas` y en `sintetizador`. El alias `opus` de los agentes ya
  resolvía a `claude-opus-5-5` en Claude Code (lo registra la línea base de evals del 2026-09-28) y pi lo fija así
  desde la misma fecha: el texto era lo único que seguía en Opus 5.
- **La medición no se reescribe:** «subir el esfuerzo salió más barato que saltar de modelo» se midió con Opus 5 y
  ahora lo dice, igual que la ventaja de latencia de Fable en `sintetizador` y `kit-orquestacion`. Opus 5.5 cuesta
  menos por token de entrada y salida (4/20 contra 5/25 USD por millón; 5.5 en el `models-store` local de pi, 5 en
  su catálogo), así que la regla apunta en la misma dirección si su consumo de tokens es comparable; no está medido.
- `kit-orquestacion`: «Fable cuesta el doble que Opus 5» → «2.5 veces lo que Opus 5.5 por token de entrada y de
  salida» (10/50 contra 4/20; en lectura de caché la brecha es otra).
- Council (Anthropic Opus 5.5 con conflicto declarado, OpenAI Astra, Kimi K3): 2 × con cambios, 1 × aprobada;
  cambios aplicados: atribuir a Opus 5 las mediciones de latencia y no afirmar costo por corrida con 5.5.

## v1.22.1 — 2026-09-27
Solo metadatos y documentación; núcleo, skills y descriptions intactos (el gate de disparo no aplica).
- **El manifiesto del plugin estaba en `1.15.0` desde v1.15** y es lo que muestran GitHub y `/plugin`: decía tres
  subagentes, cuatro comandos y dos hooks cuando ya había cuatro, cinco y cinco. Ahora dice `1.22.1` y lo que trae.
- **`verificar.sh` lo vigila:** la versión del manifiesto sigue al CHANGELOG y su descripción nombra cada
  subagente y comando del repo; añadir uno sin tocar el manifiesto sale en rojo.
- README e INSTRUCTIVO: `/revisar-antes-de-subir` en la tabla de comandos, `kit-orquestacion` y `sintetizador`
  en la tabla de piezas, y los tres hooks que faltaban (rutas-fantasma, backstop-cierre, sello-push).

## v1.22 — 2026-09-24
Una regla nueva en el núcleo, en «Terminado significa verificado» (PR #47; núcleo 133 → 136 de 150; el margen
la absorbe, sin retirar nada).
- **Los resultados reportados salen de la salida de la herramienta.** «Toda tabla o lista de resultados
  (cifras, conteos, commits, gates, ids) toma sus valores de la salida que los produjo, sin volcarla entera; lo
  que no puedas comprobar tras intentarlo va como "sin comprobar", nunca de memoria.»
- **Por qué:** la regla general ya decía «cifras recalculadas» y el error siguió. Casos confirmados contra el turno
  real: una tabla con el estado de un repo que ningún comando consultó, cifras sin respaldo en el turno, y un
  «probado a 5 anchos» cuando se probaron 2.
- **Evidencia corregida antes de aprobar:** el «78 %» del cuerpo del PR contaba alertas del advisor por palabra
  clave, mayormente falsas (juzgadas contra el turno real: 3 de 24 acertaban); uno de los tres ejemplos era falso
  positivo. El council revisó la versión inflada; José aprobó con la corregida (2026-09-24).
- Council (Anthropic, OpenAI, Kimi): 3 × aprobada con cambios, aplicados. Gate de disparo 21/21.
- **Cómo se sabrá si sirvió:** si en 30 días no baja ese patrón en los juicios del advisor, la regla describe el
  error pero no lo cambia, y se retira.

## v1.21 — 2026-09-12
Sale de una auditoría del kit con 6 lectores y un council de 4 evaluadores en **dos familias de
modelos** (el primero del repo), más el revisor adversario del gate de push. El hallazgo que la
ordena: el kit tenía **reglas que nadie podía incumplir de forma detectable**, y una de ellas
estaba cableada a la respuesta afirmativa. Núcleo intacto (133/150) y ninguna `description`
tocada: el gate de disparo no aplica (GOBERNANZA §4).
- **`scripts/rotar-continuar.sh`: el campo `cierre limpio` se calcula, ya no se estampa.**
  `cmd_anclar` imprimía `cierre limpio: sí` literal, sin mirar el repo: no podía ser falso nunca
  —20 de 20 encabezados de la máquina decían `sí`— y la rama de `reconciliar` que reacciona a `no`
  era código inalcanzable. Ahora lo calcula `limpio_de`, excluyendo el papeleo que el propio
  `/cierre` tiene pendiente por diseño; sin esa exclusión diría `no` siempre, que es igual de
  inútil al revés. `sucios_de` queda como única definición de "trabajo real sin commitear" para
  `anclar` y `reconciliar`: antes el renombre se parseaba distinto en cada sitio. Sin repo git el
  campo dice `sin-git`: no se inventa un veredicto.
- **El `contrato` rechaza un gate de arranque escrito como conteo.** `18/18`, `18 de 18`,
  `199 pruebas`: caducan en cuanto la suite crece y dejan de distinguir un fallo real de un
  desfase de conteo. El criterio tiene que ser invariante al tamaño (`sin FAIL`, `fail 0`, `todas
  en verde`); el número puede ir al lado como referencia fechada. **Esto rompe a propósito
  CONTINUAR.md existentes**: contra los 34 proyectos de una máquina cazó los que seguían caducos.
- **Plantillas de `/cierre`, `/proyecto-init` y kit-codigo**: piden comando + condición
  verificable, no "qué debe verse". Es el origen del vicio anterior.
- Acta corta en `docs/pruebas/council-2026-09-11.md`; la completa vive en el repo privado del
  entorno porque cita material de trabajo.

## v1.20 — 2026-09-08 (piloto hasta la puerta de la fase 3, el 2026-09-21)
Fase 3 del programa de mejora del entorno: **gate de push local**, diseñado por un
workflow de 3 diseños independientes, 3 jueces y un crítico de completitud (spec 002 de
claude-entorno; elegido "Sello de push v2" sobre un pre-receive local y un check de
GitHub). Todo **opt-in**: `git config kit-chema.gate true` por repo y, con el instalador,
además `KIT_GATE=s` (por la vía plugin el hook viaja siempre y solo cuenta la llave del repo).
- **Hook `sello-push.sh`** (`PreToolUse` Bash): `git push` solo pasa con sello del sha
  empujado sin bloqueantes pendientes; analiza el comando por segmentos (heredocs y
  cadenas no cuentan), resuelve remoto y refspec (`@{push}`, `+`, `HEAD:x`, opciones con
  argumento), sello por `--git-common-dir` (vale desde worktrees), rechaza comandos que
  mueven HEAD antes del push y `--all`/`--mirror`, deja pasar `--dry-run`, `--delete` y
  shas ya en el remoto, tags solo si su commit está en el remoto o sellado; exige
  `run_in_background` a `sello-push.sh revisar` (el Bash en primer plano topa en 10 min); fail-open ante error propio (anotado en el ledger incluso sin python3). 86 comprobaciones.
- **Helper `scripts/sello-push.sh`**: `revisar` (pruebas en worktree desechable con
  `prune` y `timeout`; si fallan, sello sintético sin gastar revisor; paquete de 7
  secciones etiquetadas como datos, ficha o sustituto declarado, diff recortado a 200 KB
  con bloqueante automático; revisor `claude -p` con otro modelo, sin herramientas, sin
  settings ni MCP, sin `--bare`, cwd vacío, reintento sin `CLAUDECODE`; veredicto
  calculado cotejando evidencia literal; sello + ledger con tokens literales del sobre),
  `saltar` (por id, solo bloqueantes, sin repetir; el perdón se ancla a la **huella del hallazgo** —archivo + resumen—, no a su número, porque el revisor renumera desde H1 en cada pasada y un hallazgo distinto con un id ya saltado nacería perdonado; solo con la palabra del usuario, anotado), `estado --contra-remoto` (ramas
  del remoto sin sello), `activar|desactivar`, `metricas` (línea greppable, redondeo
  half-up, sellos sin revisión, líneas ilegibles) y `autotest` (15 escenarios con
  revisor y pruebas inyectados; el propio autotest comprueba con un centinela que el ledger real no cambia).
- **Comando `/revisar-antes-de-subir`**: los 8 pasos, incluido vigilar el CI tras el PR.
- Instalador: bloque 4a-quater (`KIT_GATE=s`); `hooks.json`/`settings-fragment.json` en
  paridad; GOBERNANZA gana "Gate de push local — piloto"; README de hooks, la tercera vía.
- Primeras vueltas del piloto sobre el propio PR: un `push --force` que rebobina la rama remota a
  un ancestro ya no pasa como "sin cambios" (exige sello); `error-hook` se anota también con bash
  3.2; la prueba usa `$BASH`; tope por defecto del revisor 3 USD.
- **Evidencia esperada para salir de borrador:** dos lunes de columna `Gate` en el
  historial de claude-entorno con el repo piloto y council de 5 (kit-propuestas).

## v1.19.4 — 2026-09-08
**El ancla del `CONTINUAR` lleva la rama y `reconciliar` no compara entre ramas.** El panel marcó
RANCIO un repo con el cierre recién hecho: un rebase le trajo a la rama de trabajo el `CONTINUAR`
de `main` con su ancla, y los 20 commits que esa rama ya tenía desde antes del cierre se leyeron
como trabajo sin cerrar; el backstop bloqueó el fin de turno por lo mismo. El ancla era un hash
suelto que se comparaba contra el `HEAD` de la rama que estuviera puesta, así que cualquier flujo
de "cerrar en `main`, trabajar en una rama" salía rancio hasta fusionar.
- `anclar` estampa `commit <hash> (rama <rama>)`; en `HEAD` desprendido no inventa rama.
- `reconciliar` devuelve 3 ("no se puede reconciliar"), con la salida para reanclar, cuando la
  rama del cierre no es la actual — en vez de un rancio falso. El backstop ya trataba el 3 como
  "deja pasar", así que deja de bloquear por este motivo.
- El ancla que **coincide** con `HEAD` es prueba directa de que no hay nada que reconciliar: eso
  se mira antes del cruce de ramas, así que salir de `main` con `checkout -b` sigue siendo fresco.
- Lo **sin commitear** se revisa antes del cruce de ramas: sigue marcando rancio en cualquiera.
- Los encabezados sin rama (todos los anteriores) se comportan igual que siempre; se les estampa
  la rama en su próximo `/cierre`. Verificado en los 28 proyectos reales con `CONTINUAR`:
  **0 veredictos cambiados**.
- **Un renombre ya no esconde un archivo real, por ninguno de los dos caminos.** En lo sin
  commitear, `git status --porcelain` se corta por posición y no por campos, mirando los dos lados
  del `->`: con el origen se colaba `git mv CLAUDE.md codigo.py` y con el destino se colaba lo
  contrario. En lo ya commiteado, `git diff --name-only` detectaba el renombre e imprimía solo el
  destino, así que un commit que movía un archivo real a un nombre de papeleo salía "fresco";
  ahora va con `--no-renames`, que lo parte en borrado y alta.
- Cuando se abstiene entre ramas, la salida dice **cuántos commits hay desde el ancla sin juzgar**:
  no puede decidir por ti, pero no te esconde el tamaño de lo que no miró.
- `autotest` gana 14 comprobaciones; `commands/cierre.md` documenta la forma nueva del encabezado,
  y el `README` la recoge junto con los cuatro códigos de salida de `reconciliar` y el ciclo completo.

(La v1.19.3 no falta: va en otra rama, en curso al momento de publicar esta.)


## v1.19.2 — 2026-09-08
Viene de un council de 4 lentes sobre el entorno del mantenedor (aprobada con cambios; acta en
`docs/pruebas/council-v1.19.2.md`). Qué paga: en una semana medida, la gran mayoría de los tokens
se iban al modelo más caro sin que ninguna regla lo frenara, y el escalón Fable de la escalera
no tenía ningún agente asignado.
- **Núcleo (+4 líneas, 133/150): esfuerzo antes que modelo.** Antes de subir de Opus 5 a Fable,
  sube `--effort` en Opus 5. **Medido antes de fusionar** (cierra el aviso del council que pedía
  evidencia de que Opus 5 a `--effort max` se queda corto): sobre una batería propia de casos con
  juez fijo, **no se detectó diferencia de calidad** entre los escalones (la batería está saturada:
  eso no prueba igualdad, pero sí que no hay evidencia para subir de modelo por calidad), el
  esfuerzo salió más barato por corrida que el salto de modelo, y Fable 5.1 salió **más rápido**.
  Con una salvedad que el documento carga: el único caso donde los brazos divergieron quedó fuera
  del conteo, y en él Fable 5.1 respondió dentro del mensaje y Opus 5 no —diferencia de
  comportamiento, con re-juicio pendiente—, así que la lectura "no se detectó diferencia" se toma
  con eso encima, y con que en los casos limpios esa lectura de calidad se sostiene en 2 casos,
  no en 4. De ahí la
  excepción que la regla lleva escrita: cuando manda la latencia y no el costo, salta de modelo.
  Resultados relativos y método en `docs/pruebas/medicion-esfuerzo-v1.19.2.md`.
- **kit-propuestas:** en el protocolo de council, la síntesis del veredicto deja de hacerla el hilo
  principal y la hace el agente `sintetizador`, al que hay que pasarle la postura inicial del hilo
  (el veredicto debe decir si los evaluadores le hicieron cambiar de opinión). Si el agente no está
  disponible, sintetiza el hilo principal. Es el único flujo para el que el agente existe y antes
  no lo invocaba.
- **kit-orquestacion:** la alternativa barata al fan-out es "esfuerzo primero, modelo después", y
  cada etapa de una corrida declara su modelo y su esfuerzo (pendiente desde la decisión del
  2026-08-29 que nunca se ejecutó).
- **Agentes:** nace `sintetizador` (Fable, solo lectura): integra veredictos de council o reportes
  de varios agentes en un juicio final, verificando hallazgos antes de heredarlos. Era lo que el
  núcleo mandaba ("Fable solo para síntesis y juicio") y ningún agente cumplía. `lector-fresco`
  **se queda en Opus 5**: subirlo a Fable sin haber probado Opus a `--effort max` habría violado la
  regla que este mismo cambio introduce (lo señaló el revisor del gate).

## v1.19.1 — 2026-09-07
Cierra el PR #12 (borrador desde 2026-07-21) en versión corta, con council de 3 lentes
(aprobada con cambios, todos aplicados; acta en `docs/pruebas/council-pr12.md`).
- **kit-propuestas: "Acercamiento personalizado a un contacto"** (3 pasos, 18 líneas de texto): confirmar
  la identidad del contacto antes de personalizar (con salida cuando no hay resultados o no hay
  buscador), personalizar como capa encima del kit que toque solo con información profesional y
  pública, y confirmar el texto final con el usuario antes de que salga a un tercero; un mensaje
  de acercamiento no dispara Council por sí solo. Antipatrón "acercamiento a ciegas".
- **Disparo en ambos lados de la frontera:** la description de kit-propuestas gana la frase
  `"escríbele a fulano de X"` y la de kit-redaccion remite a kit-propuestas cuando el correo es
  a un contacto de otra empresa para vender o proponer. Qué paga: +133 y +107 caracteres de
  description (971 y 898; la suma del kit queda en 5,414 de 6,000).
- **Gate de disparo corrido y documentado:** `docs/pruebas/disparo.py` (juez Sonnet, contexto
  fresco) → 21/21 del núcleo y cero confusiones en las fronteras, con tres fronteras nuevas en
  el banco (28-30: acercamiento a un contacto ↔ correo ↔ estatus interno). El instalador lee
  versiones de tres componentes (`v1.19.1`) para no colisionar con la v1.20 del gate de push.

## v1.19 — 2026-09-06
Fase 1 del programa de mejora del entorno (cosecha del setup de Kun Chen,
2026-09-06; ninguna herramienta suya instalada, solo el diseño). Council de 3
lentes: aprobada con cambios, todos aplicados (`docs/pruebas/council-v1.19.md`).
- **Hook `backstop-cierre.sh`** (`Stop`), **opt-in** (`KIT_BACKSTOP=s`): si en la
  sesión hubo trabajo real en el proyecto (≥3 escrituras fuera del papeleo o ≥1
  commit) después de la última actualización de `CONTINUAR.md` y `reconciliar` dice
  rancio, bloquea el fin de turno una vez citando el motivo del helper; se re-arma
  si se cierra y se sigue trabajando; fail-open. 25 casos de prueba, dos con el
  helper real; medido: 0.1-0.4 s en transcripts de 40-146 MB. Entra opt-in porque no
  cumple la puerta de v1.18 para hooks por defecto (no cerrar es indisciplina, costo
  medio); pasa a por defecto si dos reportes semanales muestran menos rancios sin
  falsos positivos. Idea: backstop de fin de turno de firstmate.
- **`rotar-continuar.sh reconciliar` devuelve 3** cuando NO puede reconciliar (sin
  ancla, ancla fuera del historial), en vez de 1 como "rancio": 13 de 32 CONTINUAR
  de una instalación real no tienen ancla y habrían bloqueado en falso. Quien use el
  código como booleano no cambia.
- **GOBERNANZA: "toda adición al núcleo nombra qué paga"** — núcleo (129/150 hoy) y
  descriptions son presupuesto; cada PR que agrega declara qué sale o qué margen lo
  absorbe; a <10 líneas del tope, la adición exige remoción. Solo adiciones; cubre
  lo que mide `verificar.sh`. Idea: presupuesto de memoria de backpass.
- **kit-codigo: "destructivo = simulacro por defecto"** — `--dry-run` salvo flag
  explícito, clases de riesgo en flags separados en vez de `--force`, fallo cerrado.
  Estándar hacia adelante (hoy ningún script del kit lo cumple del todo). Idea:
  treehouse/gnhf.

## v1.18 — 2026-09-06
**Hook `rutas-fantasma.sh`** (`PreToolUse` sobre `Read|Write|Edit`), instalado
por defecto: bloquea lecturas y escrituras a rutas de otro entorno que el modelo
a veces alucina en la máquina del usuario —`/home/user`, `/mnt/user-data`,
`/repo`, típicas del sandbox de claude.ai— y el `Read` de `/` (siempre EISDIR),
devolviendo al modelo el cwd real. Solo actúa si el prefijo no existe en disco,
así no puede estorbar una lectura legítima; sin python3 o con JSON ilegible deja
pasar; prefiltro en bash para que el camino común no arranque python (~3 ms).
Prefijos configurables con `RUTAS_FANTASMA` (lo usa la prueba). Se apaga con
`KIT_RUTAS_FANTASMA=n ./instalar.sh` tras quitar su entrada de `settings.json`;
revertir el PR no desinstala nada de las máquinas (no hay desinstalador).

Evidencia, la que el congelamiento del 2026-08-29 exige (fallo recurrente en el
reporte semanal de salud): en una instalación real, 46 de 148 errores de tool en
5 días (31%) fueron `Read` a esas rutas, tras 17 la semana anterior; ninguna
regla en prosa aplica porque no es indisciplina sino una alucinación de entorno.
Prueba `hooks/test-rutas-fantasma.sh` (14 casos, independiente de la máquina;
`verificar.sh` la corre) y bloqueo comprobado en vivo el 2026-09-05.

Qué se espera medir después (el hook no evita que el modelo emita la ruta, mejora
el error que recibe): que los reintentos al mismo destino dentro de una sesión
caigan a uno y que "File does not exist" a esas rutas caiga a cero; el bloqueo se
cuenta aparte en el reporte de salud. Council de 3 lentes: aprobada con cambios,
todos aplicados (`docs/pruebas/council-v1.18.md`).

También: `fusionar_hooks` de `instalar.sh` admite `SOLO_CMD` para fusionar una
sola entrada de un evento (antes, aceptar un hook de `PreToolUse` arrastraba a
todos los del fragmento); `verificar.sh` corre la prueba de todo hook que traiga
`hooks/test-<nombre>.sh` y comprueba que `hooks.json` y `settings-fragment.json`
declaren los mismos hooks.

## v1.17 — 2026-09-01
**El estándar de estructura de proyectos entra al núcleo** (etapa 2 del
council del 2026-08-31): sección "Estructura de proyectos", 7 líneas — el
disparo universal que la etapa 1 dejó pendiente a propósito.

Entra con la evidencia que el congelamiento exige (DECISIONES 2026-08-31):
- **Piloto real**: sql-natural v1 construida con el flujo spec → clarificación
  → plan → tasks → validación; 18/18 preguntas verificadas contra sus fuentes
  originales y 5 trampas de datos cazadas por el proceso.
- **Sonda conductual 7/7**: sesiones frescas en entorno de colega (solo núcleo
  + skills): abre spec en features multi-sesión con lógica de negocio, cero
  ceremonia en fixes y scripts de un uso, pregunta ante tamaño ambiguo
  ("el kit obliga a preguntarte, no a decidir en silencio") y cede a
  writing-plans en el refactor intra-sesión.
- **Gate de disparo como regresión** (resultado en el PR; las descriptions no
  cambian, así que el gate mide no-regresión del ruteo, no la regla nueva —
  esa la mide la sonda, como dictó el council).

## v1.16 — 2026-08-31
**Estándar de estructura de proyectos** dentro de kit-codigo:
`estandar-proyectos.md` (árbol + capa `specs/NNN-nombre/` por feature, flujo
spec → clarificación → plan → tareas → validación → cambio) y 3 plantillas
(`plantillas/`), más la regla de escalado en la sección de compatibilidad
(precedencia clara con brainstorming→writing-plans de superpowers) y el umbral
en /proyecto-init (proyecto muy chico → se pregunta, no se impone).

Adopción parcial de Spec-Driven Development (curso hello-sdd de MoureDev);
fuera EARS obligatorio y spec-as-source. **Council de 5** (viabilidad ·
costo/beneficio · riesgos · abogado del diablo · gobernanza): **aprobada con
cambios**. Los cambios que el panel impuso y aquí se cumplen: vivir dentro de
la skill (el instalador no copia `docs/`), precedencia explícita con
superpowers, disparo como escalado con exclusiones (fix de una línea y script
de un uso siguen con plan corto), y el núcleo en espera del piloto — ver
DECISIONES.md del kit.

## v1.15 — 2026-08-28
Novena skill: **`kit-orquestacion`** — playbook para repartir un trabajo entre
varios agentes en paralelo (barridos, auditorías, investigación multi-ángulo,
corridas "ultracode").

Sale de un barrido de vanguardia de 13 agentes sobre orquestación multi-agente
(investigación en `~/Trabajo/investigacion/2026-08-28-vanguardia-para-ultracode.md`).
El hueco que cierra: el kit tenía escalera de modelos y regla de "cuándo delegar",
pero **ninguna regla de topología** — cómo se reparte, quién escribe, cómo se
verifica.

**Council de 4** (skill-vs-núcleo · disparo · corrección del contenido · abogado del
diablo): **aprobada con cambios, unánime**. El abogado del diablo reportó que su
mejor ataque —"es una copia peor de la guía de workflows del harness"— **no se
sostiene**: solapa una sección de seis, y lo que no solapa cambia conducta.

Qué entra:
- **Un solo escritor**: el fan-out solo lee, mide, verifica y critica; el entregable
  lo redacta un hilo, después. Es donde convergieron los dos polos del debate
  2025-26 sobre multi-agente.
- **Escalera de topología** (0 / 1 / 2-4 / 3-5 / 5+ agentes) con la alternativa
  barata declarada: subir esfuerzo en un hilo en vez de repartir.
- **Tres preguntas antes de lanzar** (objetivo y formato · qué contexto le falta ·
  quién verifica): cubren las tres familias de fallo medidas en estos sistemas.
- **Cómo se verifica**: verificador con contexto limpio, lentes distintos en vez de
  copias, adversarial solo donde hay verdad comprobable.
- **Lo que no se hace**: rondas de debate entre agentes, volcar datos crudos al
  contexto, escritura en paralelo sobre lo mismo, personajes decorativos.
- **Confidencialidad en corrida**: el agente que toca material externo no lleva
  acceso al vault, al correo ni a publicación — nadie ve el paso intermedio en un
  fan-out. Regla que no existía en ninguna parte del kit.

Correcciones del council incorporadas:
- **La cifra del sobrecosto estaba mal anclada** (3 de 4 evaluadores). El ~15× que
  se cita mide multi-agente contra una *conversación sin herramientas*; un hilo
  agéntico ya gasta ~4× de esa base, así que el sobrecosto real de repartir es del
  orden de **4×**, no 15×. Inflado sesgaba en contra de repartir justo en la skill
  que enseña a repartir bien.
- **Faltaba la cadena por pieza sin esperas**: el texto solo describía la barrera
  (esperar a que todas las piezas terminen una etapa), que es el patrón lento y no
  el default de la herramienta.
- **La skill legislaba sobre `kit-propuestas`**: la regla de no meterle rondas de
  deliberación al Council se movió a los errores típicos de esa skill, donde vive.
- **`kit-orquestacion` no estaba en la tabla de ruteo del núcleo** (8 filas para 9
  skills). Añadida.
- **La description hablaba en vocabulario de mecanismo** ("en paralelo", "reparte")
  y el usuario pide en vocabulario de alcance ("revisa los 24 proyectos", "los 171
  hallazgos"). Añadidos gatillos de alcance y de volumen.
- **Cláusula de convivencia**: compone con la skill del dominio, no la reemplaza —
  kit-research pone el estándar de fuentes, ésta solo el reparto.
- **Cesión al harness**: cuando el usuario ya pidió una corrida grande, el
  presupuesto lo fijó él; la skill decide la forma del reparto, no si se gasta.

## v1.14 — 2026-08-27
Arreglos de una auditoría adversarial (13 agentes, ultracode) del sistema de
fichas/CONTINUAR. Ningún dato real se perdió —los 7 cierres se re-verificaron por
ocurrencias— pero el audit destapó garantías más débiles de lo declarado.

Correcciones del helper `rotar-continuar.sh`:
- **`rotar` ya no deduplica.** Una línea idéntica bajo padres distintos (hijos de
  listas anidadas, un ítem citado en dos secciones) es información distinta; la
  dedup por texto la colapsaba y perdía ocurrencias en silencio, justo en la pieza
  que garantiza cero pérdida. Ahora se archivan todas.
- **La verificación de cero pérdida era tautológica** (no podía fallar). Ahora
  relee del disco y compara por multiconjunto de ocurrencias; si detecta pérdida,
  revierte y aborta. El spec ya prometía este diff independiente.
- `reconciliar` sin-git aplica la misma lista blanca de "papeleo" que la ruta con
  git; y esa lista incluye ahora `.claude/settings.json` y `.gitignore` (evita el
  falso rancio tras un `/proyecto-init` de libro).
- `contrato` valida "Cómo retomar" por campo, no por línea: una URL o un glob ya no
  fallan en falso ni apagan la validación de un archivo real citado al lado, y un
  `?` de la prosa ya no desactiva la línea.
- La rama "sin estado previo" ya no deja el borrador huérfano (cero residuos).

Comandos y núcleo:
- **`reconciliar` se dispara AL REANUDAR**, no solo al cerrar: el núcleo y la
  plantilla de ficha instruyen correrlo al retomar. El criterio de éxito del spec
  (un estado rancio se delata solo al reanudar) ahora se cumple.
- `cierre.md`: fija la coreografía de commit (trabajo real → anclar → papeleo) y
  corrige la semántica de "rancio" (es normal al abrir /cierre, no una acusación al
  cierre anterior).
- `proyecto-init.md`: todo CONTINUAR existente pasa SIEMPRE por `rotar`, sin
  importar su tamaño — cierra un hueco de pérdida silenciosa.

Instalador y verificación:
- `instalar.sh`: el dedup de hooks compara por ruta de comando, no por dict
  completo. Antes, una entrada que ganaba un `statusMessage` se re-agregaba en cada
  reinstalación → el hook de contexto quedaba DUPLICADO (contexto 2× por sesión).
- `verificar.sh`: el check de skills muertas caza cualquier token `kit-*` citado
  (backticks, paréntesis), no solo el fraseo literal `skill kit-x`.

Un hallazgo se REFUTÓ (la puerta de /proyecto-init "clasifica el repo, no el
comando"): los repos reales citados sí disparan las señales; queda como
endurecimiento opcional, no como falla.

## v1.13 — 2026-08-26
Comandos `/proyecto-init` y `/cierre` — las fichas de proyecto pasan de método
manual a comando, con un contrato de reanudación que sobrevive a que la sesión
muera.

Sale de la pregunta de José al aprobar el diseño: *"cuando cierro, ¿cómo lo
continúo si es que se necesita continuar?"*. El spec anterior de fichas definía
cómo se **recorta** `CONTINUAR.md` (tope de 40 líneas) pero no qué debe
**garantizar** para poder reanudar. Un tope de líneas es una regla de tamaño; le
faltaba la de contenido.

**Council de 4 evaluadores** (modos de falla · viabilidad de flujo · abogado del
diablo · contrato de reanudación): **aprobada con cambios, unánime**. Diseño en
`docs/superpowers/specs/2026-08-26-comandos-ficha-design.md`.

El hallazgo que cambió el diseño (3 de 4 lentes, por separado): atar la
reanudación a que `/cierre` corra es un punto único de falla — la sesión que muere
por crash, cierre de terminal o agotamiento de contexto nunca cierra, y es
justo el caso donde más se necesita el estado.

Qué entra:
- **`/cierre`**: reconstruye el estado desde artefactos durables (git diff,
  archivos tocados) y no desde la memoria de la sesión, que pudo compactarse;
  escribe `CONTINUAR.md` con el contrato mínimo; archiva el detalle en
  `docs/bitacora.md`. Es **silencioso en los no-ops**: solo toca ficha,
  `DECISIONES.md` o vault si de verdad cambiaron.
- **`/proyecto-init`**: genera la ficha con comandos **verificados corriéndolos**,
  propone permisos sin aplicarlos, y trae una **puerta de seguridad** — en repos
  con NDA, PCI, pentest o BD de producción lista los comandos y pide confirmación
  en vez de ejecutar a ciegas.
- **`scripts/rotar-continuar.sh`**: helper determinista compartido por ambos
  comandos. `rotar` garantiza y **verifica línea por línea** que nada se pierde
  (aborta sin tocar nada si algo se perdería); `anclar` estampa fecha + commit;
  `reconciliar` detecta el estado rancio; `contrato` valida los campos blindados;
  `autotest` se prueba solo y lo corre `verificar.sh`.
- **Contrato de reanudación** en `CONTINUAR.md`: dónde vamos · siguiente paso
  ejecutable · cómo retomar · bloqueadores · (frentes abiertos) · última decisión,
  con fecha y ancla de git en el encabezado. El tope de 40 líneas se vuelve
  **blando**: recorta por prioridad, nunca ampute el contrato.
- **Regla que mata la causa raíz del drift**: `CONTINUAR.md` no repite hechos
  estables (repo, remoto, stack) — esos viven en `CLAUDE.md`. Una ficha llegó a
  decir "sin remoto" cuando ya tenía remoto: ese dato envejeció porque vivía donde
  no debía.

Arreglos:
- **`instalar.sh` no instalaba `commands/` ni `scripts/`.** Mismo fallo que el
  council v1.11 encontró con `agents/` (H-1): el kit publicaba `/revisar-salud` e
  `/init-contexto` y nunca llegaban a `~/.claude`. Ahora se instalan, y
  `verificar.sh` lo comprueba para que no vuelva a pasar sin que nadie lo note.
- **Referencia muerta**: `/revisar-salud` invocaba la skill `kit-sugerencias`, que
  el council de v1.12 eliminó al fundirla en el núcleo. `verificar.sh` ahora falla
  si un comando menciona una skill inexistente.

Nota de protocolo: la síntesis del council se hizo con el modelo de sesión
(Opus 4.8) y no con Fable 5 como pide `kit-propuestas`. Los 4 reportes
convergieron sin contradicciones y los hallazgos se verificaron uno a uno, pero
queda anotado.

## v1.12 — 2026-08-24
Mejora de la regla "Arranque de tarea" del núcleo + comando `/revisar-salud`.

Sale de un pedido de José ("algo similar a superpowers para elegir mediante
sugerencias ante poca info"). Se propuso primero como una novena skill
(`kit-sugerencias`); el **council la rechazó como skill por unanimidad (4/4,
aprobada con cambios)** y la reubicó en el núcleo. Registro en
`docs/pruebas/council-v1.12.md`.

Por qué núcleo y no skill (convergencia de los 4 lentes): es una **disposición
transversal** (aplica a cualquier dominio ante ambigüedad), no un playbook de
dominio. El kit ya pone lo transversal en el núcleo ("Arranque de tarea",
"Evaluación crítica"). Como skill sería a la vez más cara (590 chars siempre en
el listado) y menos fiable (solo dispara si el dispatcher la elige — y en el caso
que más importa, la petición vaga sin "dame opciones", no dispararía). El delta
real sobre lo ya existente era una cláusula; el resto duplicaba kit-propuestas
(opciones/costos/recomendación) y la propia regla de arranque.

Qué entra:
- **Núcleo "Arranque de tarea"**: ante info faltante, primero cerrar la ambigüedad
  con lo que se pueda reunir (archivos, contexto, memoria, la conversación); sobre
  lo que quede abierto con varios caminos materiales, **ofrecer 2-4 opciones con
  costo y recomendación en vez de preguntar en abstracto o adivinar**; pregunta
  abierta solo si ni eso se puede proponer. Incorpora los dos hallazgos del
  council: "investigar antes de ofrecer" (riesgos) y "opciones curadas, no
  formulario en blanco" (el delta genuino).
- **kit-propuestas**: description aclarada — "¿X o Y?" **con consecuencias reales**
  (caro/irreversible) es propuestas; la elección ligera la resuelve el núcleo.
  Cierra la colisión de disparo asimétrica que señaló el lente de diseño.
- **Comando `/revisar-salud`** (`commands/`): flujo de revisión-y-corrección de la
  observabilidad — lee el reporte más reciente, reporta tendencia, separa errores
  arreglables de ruido externo y propone arreglos para aprobar.

Sin skill nueva → sin gate de disparo, sin costo permanente de listado. Núcleo
81→~90 líneas (< 150). verificar.sh exit 0.

## v1.11 — 2026-08-23
Primera versión que añade **mecanismo** en vez de afinar prosa. Sale de la
investigación `investigacion/2026-08-22-context-engineering-attention-rag.md` (nunca entró a `main`: describe el
entorno personal; desde 2026-10-06 vive en el repo privado del entorno, `docs/investigacion/`),
que contrasta el estado del arte 2026 (Anthropic, Chroma, arXiv 2608.11888,
Microsoft SkillOpt) contra la medición real del setup: 35,692 tokens de arranque
por sesión y, sobre 1,487 transcripts de seis semanas, 444 delegaciones al agente
genérico y cero a los nueve agentes especializados que ya se pagaban.

**Council de cuatro evaluadores (viabilidad técnica, costo/beneficio, riesgos,
abogado del diablo): aprobada con cambios, por unanimidad.** Registro en
`docs/pruebas/council-v1.11.md`. Los cuatro cambios exigidos ya están aplicados
y verificados; tres de los cuatro evaluadores señalaron el mismo bloqueante.

Qué entra:

1. **Tres subagentes en `agents/`** — `verificador` (Sonnet, `tools: Read, Grep,
   Glob, Bash`), `evaluador-council` (Opus 5) y `lector-fresco` (Opus 5,
   `tools: Read, Grep, Glob`). La escalera de modelos existía en el núcleo desde
   v1.0 pero `~/.claude/agents/` estaba vacío: era una regla sin nada que la
   aplicara. `lector-fresco` es cosecha, no invención: ya funcionó a mano el
   2026-08-19 en el QA de un deck y forzó tres correcciones.
2. **Regla "Presupuesto de contexto" en el núcleo** — la omisión más notable del
   kit dado el cuerpo de evidencia sobre context rot (18 modelos evaluados por
   Chroma; en LongMemEval un prompt enfocado de ~300 tokens supera a uno completo
   de ~113k). Incluye la cláusula que pidió el council: el presupuesto aplica a
   lo que se lee para redactar, no a lo que se mide — conteos, nulos y rangos
   salen del archivo completo, nunca de una muestra.
3. **La sección de subagentes ahora dice cuándo, no solo con qué modelo** — y
   con la cláusula "el tamaño no manda sobre el riesgo": lo que va a dirección o
   a un cliente se verifica aunque el cambio sea de una línea.
4. **El instalador y el linter ahora cubren `agents/`** — `instalar.sh` crea e
   instala `~/.claude/agents/` copiando archivo por archivo (nunca `rm -rf` del
   directorio, para no pisar agentes propios del usuario; probado en sandbox), y
   `verificar.sh` gana 15 comprobaciones: que cada agente prometido por el núcleo
   exista, que `name` coincida con el archivo, que `model` sea válido, que la
   `description` esté bajo 1024 caracteres, y que el instalador siga instalándolos.

Y dos recortes:

- La sección "Contexto" del núcleo mandaba leer `~/.claude/contexto/`, cosa que
  el hook de SessionStart ya hace desde v1.4. Era letra muerta que inducía
  relecturas.
- Se quitó del núcleo la cifra "15×" de sobrecosto por delegar. Dos evaluadores
  independientes la marcaron como cita mal aplicada: la medición de Anthropic es
  de sistemas multi-agente frente a chat, no de una delegación frente a hacerlo
  en línea, donde el orden real es 2–4×. Puesta como hecho general habría
  suprimido delegaciones que sí valen, incluidas las tres que esta versión
  introduce. La regla queda con el criterio y sin el número.

**Correcciones de cifras propias que encontró el council** (importan en un kit
cuyo lema es "terminado significa verificado"):

- El crecimiento del núcleo que se reportó primero (+19%) comparaba el archivo
  instalado de antes —que trae tres líneas de marcadores— contra el archivo crudo
  de después. Crudo contra crudo, y ya con las cláusulas que exigió el council,
  el número final es **505 → 728 palabras: +44%**.
- El "linter en verde" que se citó como respaldo **no cubría nada de lo nuevo**:
  `verificar.sh` solo iteraba `skills/*/SKILL.md` y el único chequeo del núcleo
  era el de <150 líneas. Ese hueco es justo lo que arregla el punto 4.

**Condición de retiro (la misma vara que se le exige a las demás propuestas):**
a las cuatro semanas del merge se cuentan las invocaciones de los tres agentes.
El que esté en cero se borra y su regla se queda. Sin métrica no entra mecanismo.

**Candidato a recorte que NO se aplicó:** la tabla "Playbooks por dominio" (12
líneas) duplica lo que ya declaran las descriptions de las 8 skills, y repetir
instrucciones en ambos lugares está marcado como deprecado para la generación
Claude 5. No se toca sin correr antes el gate de disparo de 21 peticiones: el
20/21 de v1.0 pudo depender de esa tabla.

**Sobre el tamaño, sin adornos:** el núcleo pasa de 81 a 107 líneas y de 505 a
728 palabras (+44%). El argumento que se usó al proponer esta versión —"527
palabras, casi las 514 a las que llegó Anthropic tras recortar su system
prompt"— **ya no se sostiene**: 728 queda 42% por encima de esa referencia y no
se puede invocar la coincidencia como aval y luego pasarla de largo. Lo que
defiende el crecimiento es otra cosa: son heurísticas permisivas y cláusulas de
seguridad que el council exigió, no reglas rígidas —que es lo que Anthropic
diagnosticó como sobre-restricción—. Aun así el saldo queda pendiente de
compensar con el recorte de la tabla "Playbooks", y quien decida el merge debe
saber que entra con esa deuda.

`verificar.sh` exit 0 con las 15 comprobaciones nuevas. Plugin y marketplace a
1.11.0.

## v1.10 — 2026-07-25
Actualización de la escalera de modelos: **Opus 4.8 → Opus 5** en el escalón de
trabajo pesado intermedio (núcleo "Modelos para subagentes" y evaluadores de
council en kit-propuestas). Opus 5 es el sucesor de Opus 4.8 en ese mismo
escalón —mismo precio ($5/$25 por 1M), un step-change en capacidad de
razonamiento/agentic/código—; Fable 5 sigue siendo la cima reservada a la
síntesis final y el juicio crítico. Cambio de nombre factual, no de lógica: la
escalera queda Haiku → Sonnet → Opus 5 → Fable 5. Sin cambios de description ni
de disparo (no requiere gate). Los registros históricos de councils en
`docs/pruebas/` conservan "Opus 4.8" porque esos paneles sí corrieron en ese
modelo. Plugin a 1.10.0.

## v1.9 — 2026-07-15
Mejora por uso (council en `docs/pruebas/council-v1.9.md`): se añade la plantilla
`contexto/BASE-CONOCIMIENTO.md`, el tercer archivo de contexto que el hook
`kit-chema-contexto.sh` ya esperaba pero que el kit no traía —el instalador solo
copiaba EMPRESA y PERSONAL, así que una base de conocimiento (p.ej. un vault por
el MCP basic-memory) quedaba "dormida" sin señal para el usuario. La plantilla es
genérica y fill-in, al estilo de `CONTEXTO-PERSONAL` (regla de oro por línea,
límite de 40-60 líneas), con basic-memory/vault como ejemplo y no como requisito.
Cambio aditivo, no destructivo (respeta archivos existentes) y reversible. Council
a favor por unanimidad (viabilidad, riesgos, abogado del diablo); único ajuste:
alinear el estilo con las otras dos plantillas. Plugin a 1.9.0.

## v1.8 — 2026-07-11
Cosecha de cuerpos contra otros autores (comparativa en
`investigacion/2026-07-10-skills-comparativa-cuerpos.md`; council de veto en
`docs/pruebas/council-v1.8.md`): de 15 candidatas entran 14 —2 fusionadas en
texto existente— y se corta 1 por redundancia. Adiciones de 1-2 líneas a cuerpos,
cero cambios de description (sin gate). Lo más valioso: dos correcciones —el
formato Estatus gana su esqueleto en kit-redaccion (era el único formato sin él)
y kit-automatizacion deja de pedir pruebas "con datos verdaderos" que dispararían
el efecto real (correo/cobro)—; mocks que no aprueban, tope de tres intentos de
fix, y diff real del subagente en kit-codigo; lector fresco en el ensayo de
kit-presentaciones; verificación de hallazgos de evaluador antes de heredarlos
al veredicto en kit-propuestas; vigencia de fuentes en kit-research; grano del
dato y ruido-vs-señal en kit-analisis-datos; validación de entrada externa y
fórmulas vivas en kit-finanzas; heartbeat de última corrida en
kit-automatizacion. GOBERNANZA gana la regla "Rondas de cosecha" (tope
prospectivo de 2 adiciones netas por skill por ronda). Plugin a 1.8.0.

## v1.7 — 2026-07-10
Ajustes del council de "arquitectura de skills" (registro en
`docs/pruebas/council-v1.7.md`; investigación con fuentes en
`investigacion/2026-07-10-skills-*.md`). De cinco ítems propuestos, el council
desagregó: (1) el oficio de crear skills queda como sección "Crear una skill
nueva" de GOBERNANZA — la meta-skill kit-crea-skills se difiere con detonante
explícito (que exista un segundo autor del kit); (2) el INSTRUCTIVO corrige la
vía de claude.ai: documentaba el método degradado (pegar archivos a mano) cuando
existe la subida real de skills con disparo automático (Settings → Capabilities
→ zip), y ahora enlaza la doc oficial en vez de reproducir su click-path; (3)
`verificar.sh` reporta siempre la suma de caracteres de las descriptions y avisa
—sin bloquear— si rebasa 6,000 (higiene del footprint propio; el presupuesto
real del listado es global, ~16k sobre todas las skills instaladas, y un linter
de repo no puede verlo); (4) las 8 skills declaran `license: MIT` en su
frontmatter (metadato del estándar abierto agentskills.io; campos extra
verificados inofensivos en vivo) y el linter ahora lo exige; (5) el juez Haiku
se rechazó como gate (mediría un lector más débil que el router real y empujaría
a engordar descriptions) y queda solo como sonda opcional no bloqueante en el
RUNBOOK. Plugin a 1.7.0.

## v1.6 — 2026-07-10
Lote de mejoras cosechadas de la comparativa con ECC y vetadas por council, todas
como adiciones de 1-2 líneas a cuerpos y checklists de skills (ninguna description
ni el núcleo se tocaron): silent-failure en kit-codigo (ningún catch/except vacío)
y test RED que falla por la razón correcta; en kit-propuestas, evaluador que
recibe solo propuesta+mandato sin el hilo completo, y postura previa del hilo
principal fijada antes de leer reportes; coherencia de cifras entre documentos de
una misma decisión (kit-presentaciones); estado real del correo declarado con
lenguaje preciso (kit-redaccion); paneles de dashboard accionables (kit-analisis-
datos); paso 0 de research que revisa primero el material ya aportado; y ciclo de
vida de la automatización (revisión periódica de que sigue viva y con dueño).
Eval-harness formalizado: banco canónico (`docs/pruebas/banco/disparo.md`),
`docs/pruebas/RUNBOOK.md` (juez Sonnet esfuerzo bajo, contexto fresco, criterio
≥ 19/21 + cero confusiones de frontera) y disparador del gate en `GOBERNANZA.md`.
Se descartó por bloat lo pesado de ECC: tablas de evidencia de TDD, roles fijos de
council, ADR en carpeta, plantillas de reporte y dependencias de MCP.

Operación (mismo día, seguimiento a v1.6): se activó la **branch protection** en
`main` —PR obligatorio, los dos checks de CI en verde, rama al día, aplica a
administradores, sin force-push ni borrado; documentada en `GOBERNANZA.md`— y se
sincronizó el manifiesto del plugin (`.claude-plugin/plugin.json`) a **1.6.0**,
que había quedado en 1.5.0 pese a que v1.6 cambió cuerpos de skill que el plugin
empaqueta.

## v1.5 — 2026-07-10
Nueva skill kit-redaccion (comunicación escrita: correos, minutas/actas, memos,
comunicados, documentación y estatus informativo). Aprobada por council con
cambios y validada por un gate de disparo 10/10 sin confusiones de frontera:
"informe" se queda en kit-presentaciones y kit-propuestas reclama ahora los
mensajes que piden aprobar/autorizar (cierre de frontera por ambos lados).

## v1.4 — 2026-07-10
Hook de contexto (`hooks/kit-chema-contexto.sh`, evento `SessionStart`): autocarga
el contenido de `~/.claude/contexto/` (empresa, personal y base de conocimiento)
al abrir cada sesión, para no depender de que Claude recuerde leerlo. Cierra el
hueco de la regla "leer el contexto antes de un trabajo sustantivo". Se instala
por defecto (bajo riesgo, alto valor); el hook anti-secretos sigue opt-in. Envuelve
el texto en JSON con python3 (`json.dumps`), no con `jq`, para no añadir una
dependencia extra y ser consistente con el resto del kit; si falta python3 sale 0
sin romper la sesión (falla segura, solo se pierde la autocarga). Añadido a las dos
vías de instalación: `instalar.sh` (fusiona la entrada `SessionStart` en
`settings.json`) y plugin (`hooks/hooks.json` con `${CLAUDE_PLUGIN_ROOT}`).
Documentado en INSTRUCTIVO (fila del mapa y señal de que funciona).

## v1.3 — 2026-07-09
Licencia MIT (LICENSE + campo license en plugin.json y marketplace.json): el
repo público ya es legalmente reutilizable. Bloque de compatibilidad en
kit-codigo que zanja tres choques reales con superpowers/pr-review-toolkit
cuando están instalados (TDD proporcional vs Ley de Hierro, arranque por
tamaño, carriles de revisión con veredicto homologado). Sin acoplamiento duro:
la sección solo aplica si esos plugins existen.

## v1.2 — 2026-07-09
Plugin híbrido de Claude Code: se empaquetan las 7 skills y el hook anti-secretos
como plugin (`.claude-plugin/plugin.json` + `marketplace.json`, `hooks/hooks.json`,
slash command `/kit-chema:init-contexto`). El núcleo sigue instalándose aparte
como `~/.claude/CLAUDE.md` porque un CLAUDE.md en la raíz de un plugin no se carga
como contexto (doc oficial). La vía `git clone` + `./instalar.sh` sigue viva para
todo. Ambas vías documentadas en README e INSTRUCTIVO.
Salvaguardas anti-degradación: CI (`.github/workflows/ci.yml`) que corre en PR y
en push a ramas != main con dos jobs, límites (`verificar.sh`) y secretos
(gitleaks por binario de versión fija); `CODEOWNERS`; `GOBERNANZA.md` (cambios
solo por PR, CI en verde, revisión de CODEOWNERS, rollback por revert); la
mejora-por-corrección del núcleo entra como PR en borrador revisado por council.
Guía de contexto: límite duro y regla de oro en las plantillas de contexto,
ejemplos de tono así-sí/así-no, y sección "Cómo llenar tu contexto" en
COMO-PEDIR.md.
Bugfix: el YAML frontmatter de `kit-propuestas` se rompía por un `: ` en el
description (la skill cargaba sin metadata); se entrecomilló el valor.

## v1.1 — 2026-07-09
Contexto generalizado: el núcleo ahora lee toda la carpeta `~/.claude/contexto/`
(empresa + nueva plantilla opcional `CONTEXTO-PERSONAL.md` para proyectos y
preferencias personales); el instalador copia cada plantilla solo si no existe.
Anonimizado el nombre de un cliente en los documentos de prueba (repo público).

## v1.0 — 2026-07-09
Primera versión completa. Criterios de aceptación del spec: 8/8 —
con dos notas ratificadas: C.A.2 quedó en 20/21 disparos (el caso frontera
script-de-una-vez→kit-automatizacion es benigno: ese playbook aplica
kit-codigo al construir) y C.A.7 se cumple en forma condicional (paleta del
deck del grupo 2026-07; la marca oficial se aplicará cuando existan activos
en ~/Trabajo/recursos/marca). Pruebas en docs/pruebas/.
Pendiente para v1.1: desinstalar.sh, aviso de drift de versión, vía Windows.

## v0.9 — 2026-07-08
Construcción inicial: núcleo, 7 skills, hooks, instalador, guías.
(v1.0 se declara cuando pasen los 8 criterios de aceptación del spec.)
