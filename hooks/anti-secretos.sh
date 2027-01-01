#!/usr/bin/env bash
# Hook PreToolUse (Bash) del Kit Chema: bloquea git commit si el diff
# staged contiene patrones de credenciales. Exit 2 = bloquear (stderr al modelo).
set -uo pipefail
# Sin esto, `git status` corre el programa que diga `core.fsmonitor` en la configuración del repo, y ese repo lo pudo preparar otro.
_n="${GIT_CONFIG_COUNT:-0}"; case "$_n" in *[!0-9]*) _n=0 ;; esac; _n=$((10#$_n))          # se suma a lo que ya traiga el entorno
export "GIT_CONFIG_COUNT=$((_n + 1))" "GIT_CONFIG_KEY_$_n=core.fsmonitor" "GIT_CONFIG_VALUE_$_n=false"
input=$(cat)
cmd=$(printf '%s' "$input" | python3 -I -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null || echo "")
# Si python3 falla o no está disponible, usar el JSON crudo como comando: esto cierra el fallo-abierto (mejor un falso positivo que dejar de escanear).
if [ -z "$cmd" ] && [ -n "$input" ]; then
  cmd="$input"
fi
# Filtro barato y amplio (`git -C ruta commit`, `git -c x=y commit`): el análisis fino va abajo.
case "$cmd" in
  *git*commit*) ;;
  *) exit 0 ;;
esac
# Dos patrones: las palabras clave (`Password=`, `API_KEY:`) se buscan sin distinguir mayúsculas; los formatos de llave
# (AKIA…, sk-…, ghp_…, github_pat_…, BEGIN … PRIVATE KEY) tienen mayúsculas fijas y se buscan tal cual. Con `-i` sobre todo, cualquier
# base64 grande (imágenes o fuentes incrustadas en un HTML) traía «aKia» + 16 alfanuméricos y bloqueaba sin razón.
# «sk-» solo cuenta al inicio de una palabra: «magisk-patched-…» o «risk-assessment-…» seguidos de 20 caracteres o más no son llaves
# (2026-11-17, dos commits legítimos bloqueados). Tras «=», «:», espacio, comilla, «_» o al inicio del renglón sí.
# También tras un salto escapado («\n», «\r», «\t»), un byte de URL («%3D»), un color de terminal («[32m») o un «\u0022» de JSON: ahí el carácter previo es alfanumérico
# y puede ir una llave real (un .env dentro de una cadena JSON, una URL codificada). Council del PR #112.
patron_i='(api[_-]?key|secret[_-]?key|secret[_-]?access[_-]?key|private[_-]?key|db_pass|smtp_pass|mysql_pass|secret|token|passw(or)?d)["'"'"']?[[:space:]]*[:=][[:space:]]*(["'"'"']?)([A-Za-z0-9_/+.-]{12,})'
# 2026-12-28: solo se conocía «ghp_», y GitHub hoy da «github_pat_» y otras cuatro; se agregan también las de GitLab, Slack, npm, Google, Stripe, SendGrid,
# las temporales de AWS y los nombres SECRET_KEY, PRIVATE_KEY y DB_PASS. En 77 repositorios los formatos nuevos no marcan nada, y los nombres, 10 renglones
# más (de 97 a 107). Se midieron y quedaron fuera por ruidosos: direcciones con usuario:clave@ (6 repos), JWT y «Bearer …».
patron='AKIA[0-9A-Z]{16}|(^|[^A-Za-z0-9]|\\[nrt]|%[0-9A-Fa-f]{2}|\[[0-9;]*m|\\u[0-9A-Fa-f]{4})(ASIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|glpat-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{20,}|npm_[A-Za-z0-9]{36}|AIza[A-Za-z0-9_-]{35}|[sr]k_live_[A-Za-z0-9]{16,}|SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,})|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,}|-----BEGIN [A-Z ]*PRIVATE KEY( BLOCK)?-----'
# ¿Qué repo y qué incluye el commit? El hook corre ANTES del comando: lo que `-a`/`--all` (también en
# grupos como `-am`) o un `git add` del mismo comando vayan a meter todavía no está en el índice, y con
# `git -C <ruta>` el repo no es el directorio actual. Si python3 falla: escanear de más, en el actual.
analisis=$(printf '%s' "$cmd" | python3 -I -c '
import os, re, shlex, sys
c = sys.stdin.read()
try:   # punctuation_chars separa `;`, `&&`, `|`, `(` y `)` aunque vengan pegados (`cd r;`, `(cd x`)
    lx = shlex.shlex(c, posix=True, punctuation_chars=True); lx.whitespace_split = True; toks = list(lx)
except ValueError: toks = c.split()
SEP = {";", "&&", "||", "|", "&", "(", ")", ";;", "|&"}
amplio, repo, dir_cd, pila, hay_commit = 0, ".", ".", [], False
# Una vez que el repo es incierto (GIT_DIR=, --git-dir, --work-tree, cd -, cd $(…)), un -C o cd absoluto posterior no
# lo aclara: git sigue escribiendo donde diga GIT_DIR. Se queda incierto y el hook bloquea.
opaco = any(re.match(r"GIT_(DIR|WORK_TREE)=", t) or t.startswith(("--git-dir", "--work-tree")) for t in toks)
i = 0
while i < len(toks):
    if toks[i] == "(": pila.append(dir_cd); i += 1; continue   # el cd de una subshell no sale de ella
    if toks[i] == ")": dir_cd = pila.pop() if pila else dir_cd; i += 1; continue
    if toks[i] in ("cd", "pushd"):                              # `cd X && git commit`: el repo es X
        sig = toks[i+1] if i + 1 < len(toks) else None
        if sig is None or sig in SEP: dir_cd = os.path.expanduser("~"); i += 1; continue   # `cd` solo: HOME
        if sig == "-" or "$(" in sig or "`" in sig: dir_cd = "?"; i += 2; continue        # `cd -`, `cd $(…)`: no se sabe a dónde
        dir_cd = os.path.join(dir_cd, os.path.expandvars(os.path.expanduser(sig))); i += 2; continue
    if re.match(r"GIT_(DIR|WORK_TREE)=", toks[i]): dir_cd = "?"; i += 1; continue   # repo por variable: no se sabe cuál
    if toks[i] != "git": i += 1; continue
    i += 1; ruta = dir_cd
    while i < len(toks) and toks[i].startswith("-"):           # opciones globales: git -C <ruta> -c x=y …
        if toks[i] == "-C" and i + 1 < len(toks):
            v = toks[i+1]
            if v in ("$", "`") or v.startswith(("$(", "`")):     # `-C $(…)` sin comillas: incierto, y se salta entera
                opaco = True; i += 2
                if v == "$" and i < len(toks) and toks[i] == "(":
                    hondo = 0
                    while i < len(toks):
                        hondo += (toks[i] == "(") - (toks[i] == ")"); i += 1
                        if hondo == 0: break
                elif v == "`":
                    while i < len(toks) and toks[i] != "`": i += 1
                    i += 1
                continue
            ruta = os.path.join(ruta, os.path.expandvars(os.path.expanduser(v))); i += 2; continue
        if toks[i].startswith(("--git-dir", "--work-tree")):                                 # sin traducir a un repo: se bloquea
            ruta = "?"; i += 1 if "=" in toks[i] else 2; continue
        if toks[i] in ("-c", "--namespace") and i + 1 < len(toks): i += 2; continue
        i += 1
    if i >= len(toks): break
    sub = toks[i]; i += 1
    if sub == "add": amplio = 1; repo = ruta; continue
    if sub != "commit": continue
    hay_commit = True; repo = ruta; salta = False
    while i < len(toks) and toks[i] not in SEP:
        x = toks[i]; i += 1
        if salta: salta = False; continue
        if x == "--all": amplio = 1; continue
        if not x.startswith("-") or x == "--": amplio = 1; continue   # rutas: se toman del árbol de trabajo, no del índice
        if x in ("--message", "--file", "--author", "--date", "--template", "--reuse-message", "--reedit-message"): salta = True; continue
        if re.fullmatch(r"-[A-Za-z]+", x):
            for j, ch in enumerate(x[1:]):
                if ch == "a": amplio = 1
                if ch in "mFCct": salta = (j == len(x) - 2); break
if opaco and hay_commit: repo = "?"     # sin git commit no hay nada que bloquear
print(f"{amplio}\t{repo}")' 2>/dev/null) || {
  # Sin python3 no se sabe a qué repo apunta un `cd`/`-C`/`GIT_DIR`: revisar el actual dejaría pasar el otro (council
  # del PR #110). Solo el commit local inequívoco se revisa aquí; lo demás se bloquea.
  # Sin python3 no se intenta reconocer la forma (`cmd` puede ser el JSON crudo, con «cd;», «cd\t», «(cd»…): cualquier
  # «cd», «pushd», «-C» o «GIT_» bloquea. Sobran falsos positivos, pero solo cuando falta python3 (sellos de cbb9670).
  case "$cmd" in *cd*|*pushd*|*-C*|*GIT_*|*--git-dir*|*--work-tree*) analisis=$'1\t?' ;; *) analisis=$'1\t.' ;; esac
}
amplio=${analisis%%$'\t'*}; repo=${analisis#*$'\t'}
if [ "$repo" = "?" ]; then
  echo "Kit Chema: no puedo saber qué repo revisar en busca de secretos (--git-dir, --work-tree, GIT_DIR=, cd - o cd \$(…)). Haz el commit desde el repo, con cd a una ruta o git -C." >&2
  exit 2
fi
if [ -n "$repo" ] && ! cd -- "$repo" 2>/dev/null; then
  # Sin ubicar el repo de `git -C` no se puede escanear: bloquear antes que revisar otro repo y dejarlo pasar.
  echo "Kit Chema: no pude ubicar el repo $repo (de cd o git -C) para revisar secretos. Corre el commit desde ese repo o con la ruta ya expandida." >&2
  exit 2
fi
top=$(git rev-parse --show-toplevel 2>/dev/null) && cd -- "$top"   # ls-files --others solo ve el directorio actual hacia abajo
# Se escanea a archivo y sin `grep -q`: con pipefail, un grep que cierra temprano deja al productor en
# SIGPIPE (141) y el `if` sale falso justo con los diffs grandes. `-a`: un byte raro no vuelve binario
# todo el temporal; los archivos nuevos binarios ni se copian (grep -I los descarta).
# Sin temporales no se puede revisar: se bloquea (falla cerrado) en vez de dejar pasar el commit sin mirar.
bloquear_es() { echo "Kit Chema: no pude revisar el commit en busca de secretos ($1); bloqueo por precaución." >&2; exit 2; }
# Los temporales van juntos en una carpeta: si el plazo del hook vence, lo matan sin que corra el `trap`, y desde una carpeta con muchos archivos sin seguir uno
# dejó 2.7 GB en /tmp, que es memoria (2026-12-31). La carpeta que quede así la quita la siguiente revisión; el plazo es de segundos, así que con 5 minutos ya nadie la usa. La «/» final: en macOS /tmp es un enlace. Primero se barre: si lo abandonado llenó el disco, sin esto no habría dónde crear la nueva.
find "${TMPDIR:-/tmp}/" -maxdepth 1 -type d -name 'kit-secretos.??????' -user "$(id -u)" -mmin +5 -exec rm -rf -- {} + 2>/dev/null
trabajo=$(mktemp -d "${TMPDIR:-/tmp}/kit-secretos.XXXXXX") || bloquear_es "no se pudo crear un temporal"; trap 'rm -rf -- "$trabajo"' EXIT
TOPE_CANDIDATOS=50000000
msg_secreto="Kit Chema: el diff del commit parece contener credenciales (clave API, token o llave privada). Revísalo y quítalas antes de commitear. Si es un falso positivo, dilo y pide al usuario que lo revise y haga él ese commit en su terminal; no intentes rodear el hook."
revisar_coincidencias() { # <archivo con líneas candidatas>; nunca eximir un renglón completo
  local rc
  # Solo los renglones que grep marca llegan a python, y python tiene que reconocer CADA uno (si no, bloquea). Sin
  # ninguno, no hace falta python3: un commit limpio pasa aunque falte (council del PR #110). Un error de grep (≥ 2)
  # no es «sin coincidencias»: bloquea.
  local cand g1 g2
  cand=$(mktemp "$trabajo/XXXXXX") || bloquear_es "no se pudo crear un temporal"
  # LC_ALL=C en todos los grep: en UTF-8, un byte inválido (texto de Windows) no cuenta como carácter, y la llave pegada a él se volvía invisible.
  LC_ALL=C grep -aiE "$patron_i" -- "$1" > "$cand" 2>/dev/null; g1=$?
  LC_ALL=C grep -aE "$patron" -- "$1" >> "$cand" 2>/dev/null; g2=$?
  if [ "$g1" -gt 1 ] || [ "$g2" -gt 1 ]; then rm -f "$cand"; bloquear_es "grep falló al revisar el diff"; fi
  if [ ! -s "$cand" ]; then rm -f "$cand"; return 0; fi
  python3 -I - "$patron_i" "$patron" "$cand" 2>/dev/null <<'PY'
import re, sys
# Misma detección que grep; grupos 3 y 4: comilla y comienzo del valor. No cambia el umbral de 12.
asignacion = re.compile(sys.argv[1].replace("[[:space:]]", r"\s"), re.I | re.A)
formatos = re.compile(sys.argv[2])
# Un valor de prueba se ve como tal ENTERO (council del PR #110): solo minúsculas, dígitos y guiones, hasta 48
# caracteres, con «fixture» o «no-es-credencial» como palabra («solo-fixture», «fixture-de-prueba»). Una subcadena
# no basta: «…fakeL8x4…» o «Changeme123!» pueden ser credenciales reales. process.env tampoco se exime: en
# «process.env.X || "<literal>"» escondía el literal.
de_prueba = re.compile(r"(?=[a-z0-9-]{1,48}$)(?:[a-z0-9]+-)*(?:fixture|no-es-credencial)(?:-[a-z0-9]+)*")
# Renglones como los ve grep (solo «\n» los separa): con los saltos universales de Python, un «\r» suelto partía
# «token=\r<llave>» en dos y ninguno casaba (aviso del sello de 745768c). Y si grep vio algo que aquí no casa con
# nada, se bloquea: lo que no se pudo evaluar no se exime.
# Después del valor de prueba solo puede venir fin de renglón, separador o comentario: «"solo-fixture" || "<llave>"»,
# «solo-fixture!<llave>» o «'solo-fixture'<llave>» (concatenación de shell) escondían una llave (council del PR #110).
# Sin comillas: el valor termina en espacio o en fin de renglón («solo-fixture,<llave>» es un solo valor en un .env).
# Con comillas: cierres y separadores, y luego fin, comentario o la siguiente clave de un JSON; nada de operadores
# («"solo-fixture") || "<llave>"»). Aviso del sello de 602aa10.
# Un comentario necesita espacio antes («'solo-fixture'#<llave>» es una sola palabra en shell), y sin comillas lo
# que sigue tras el espacio solo puede ser comentario u otra asignación: en YAML o dotenv «solo-fixture <llave>» es
# un solo valor (avisos del sello de 29378c1).
# Sin comillas, tras el valor solo fin o comentario con espacio («//» no es comentario en YAML ni dotenv, y
# «solo-fixture X=<llave>» es un solo valor en INI o YAML). Con comillas, cierres y separadores y luego fin o
# comentario; la siguiente clave de un JSON solo con «:» y una coma: tras «=», «"solo-fixture""<llave>"» es una
# concatenación de shell (3ª ronda del council del PR #110). Separador = espacio o tabulador: \v, \f o \r no lo son.
cierre_sin = re.compile(r"[ \t]*\r?$")   # ni comentario: en INI «solo-fixture #<llave>» es un solo valor (confirmación del council)
fin_con = r"[ \t]*(?:[,;)\]}][ \t]*)*(?:\r?$|(?<=[ \t])(?:#|//))"   # «\r» solo al final: CRLF
cierre_con = {"=": re.compile(fin_con), ":": re.compile(fin_con), "json": re.compile(fin_con + r"|[ \t]*(?:[)\]}][ \t]*)*,[ \t]*\x22[^\x22]*\x22[ \t]*:")}
with open(sys.argv[3], encoding="utf-8", errors="surrogateescape", newline="") as archivo:
    for linea in archivo.read().split("\n"):
        if not linea: continue
        vistas = 0
        if formatos.search(linea): sys.exit(2)  # formatos de llave: sin excepciones, ni siquiera «fixture»
        # Búsqueda solapada: el valor de una asignación puede contener la palabra clave de la siguiente
        # («tok…=fixture-<clave>=<llave>»); finditer la saltaría (aviso del sello de a2c009b).
        pos = 0
        while (m := asignacion.search(linea, pos)):
            pos = m.start() + 1
            vistas += 1
            comilla = m[3]
            resto = linea[m.start(4):]
            if comilla:
                # Dobles: respetar escapes. Simples: primer cierre (en shell la barra inversa es literal).
                # Ante esa ambigüedad entre lenguajes, no buscar una marca más allá del primer cierre simple.
                literal = re.match(r"[^']*'" if comilla == "'" else r'(?:\\.|[^\\"])*"', resto)
                if literal is None: sys.exit(2)  # valor ambiguo o truncado: no eximir
                valor = literal[0][:-1]
                despues = resto[literal.end():]
            else:
                valor = m[4]  # sin comillas, el valor es justo lo que casó: «=» y «:» lo terminan
                despues = linea[m.end(4):]
            entre = linea[m.start():m.start(3)]
            # JSON solo si la clave va entre comillas («"apiKey": …»); «password: "x", "y": …» en INI es un solo valor.
            operador = "=" if "=" in entre else ("json" if re.search(r"[\x22'][ \t]*:", entre) else ":")
            if not de_prueba.fullmatch(valor) or not (cierre_con[operador] if comilla else cierre_sin).match(despues): sys.exit(2)
        if vistas == 0 and not formatos.search(linea): sys.exit(2)  # grep lo marcó y aquí no casa: no se exime
PY
  rc=$?
  rm -f "$cand"
  case "$rc" in
    0) ;;
    2) echo "$msg_secreto" >&2; exit 2 ;;
    *) bloquear_es "no se pudieron evaluar las coincidencias" ;;
  esac
}
if ! git rev-parse --git-dir >/dev/null 2>&1; then
  # Aún no es repo. Con `git init` en el mismo comando, se revisan los archivos de la carpeta.
  # Sin `init`, el commit fallará solo: no hay nada que revisar.
  # Basta con que aparezcan las palabras: un script puede armar la orden con una función propia y aquí no se nota.
  case "$cmd" in *git*init*) ;; *) exit 0 ;; esac
  # Que la orden esté ESCRITA («git … init», o en una lista: ["git", "init"]) solo decide qué hacer si la carpeta no cabe en el plazo del hook (10 s en pi).
  # Desde ~ la revisión no acababa y se bloqueaban por tiempo comandos que solo mencionaban las palabras: 10 en una semana (2026-12-27).
  orden=$(printf '%s\n' "$cmd" | sed -e ':a' -e '/\\$/{N;s/\\\n/ /;ba' -e '}')
  # Entre «git» e «init» solo caben opciones (-C ruta, -c clave=valor): en «git commit -m init» es el mensaje.
  valor='("[^"]*"|'"'"'[^'"'"']*'"'"'|[^-[:space:]"'"'"'][^[:space:]]*)'
  escrita='(^|[^[:alnum:]_.-])git([[:space:]]+-[^[:space:]]+([[:space:]]+'$valor')?)*[[:space:]]+init($|[^[:alnum:]_-])|["'"'"']git["'"'"']([[:space:]]*,[[:space:]]*["'"'"']-[^"'"'"']*["'"'"']([[:space:]]*,[[:space:]]*[^],)"'"'"']+|[[:space:]]*,[[:space:]]*["'"'"'][^-"'"'"'][^"'"'"']*["'"'"'])?)*[[:space:]]*,[[:space:]]*["'"'"']init["'"'"']'
  no_cabe() {
    if grep -qE "$escrita" <<<"$orden"; then bloquear_es "$(pwd) es demasiado grande para revisarla a tiempo: haz el git init dentro de la carpeta del proyecto"; fi
    exit 0
  }
  case "$(cd -- "${HOME:-/}" 2>/dev/null && pwd -P)/" in "$(pwd -P | sed 's:/$::')"/*) no_cabe ;; esac   # ~ o algo por encima
  en_carpeta=$(mktemp "$trabajo/XXXXXX") || bloquear_es "no se pudo crear un temporal"
  # Por salida, no por código: grep da 2 con un archivo ilegible aunque el resto esté limpio, y ese archivo tampoco
  # entraría al commit (git add falla igual). Como en la rama de archivos nuevos (aviso del sello de a2c009b).
  # 3 s y 1 MB de renglones por pasada; sin `timeout` (macOS) no hay tope de tiempo, como siempre. Lo hallado antes del tope cuenta.
  tope="timeout 3"; command -v timeout >/dev/null 2>&1 || tope=""
  incompleta=0
  pasada() { # <opciones de grep> <patrón>
    local antes; antes=$(wc -c < "$en_carpeta")
    LC_ALL=C $tope grep "$1" --exclude-dir=.git "$2" . 2>/dev/null | head -c 1000000 >> "$en_carpeta"
    # 124 = venció. Que se llenó el megabyte se ve por el tamaño, no por el 141 de SIGPIPE: donde esa señal viene ignorada (GitHub Actions) grep sale con 2.
    if [ "${PIPESTATUS[0]}" -eq 124 ] || [ $(($(wc -c < "$en_carpeta") - antes)) -ge 1000000 ]; then incompleta=1; fi
  }
  pasada -rIhiE "$patron_i"
  pasada -rIhE "$patron"
  revisar_coincidencias "$en_carpeta"
  [ "$incompleta" -eq 0 ] || no_cabe
  exit 0
fi
diff=$(mktemp "$trabajo/XXXXXX") || bloquear_es "no se pudo crear un temporal"
ver="--no-color --no-ext-diff --no-textconv"                       # con color o con un diff externo los renglones no empiezan con «+» y no se veía nada
git diff --cached $ver 2>/dev/null > "$diff" || bloquear_es "no se pudo leer el diff preparado"
if [ "$amplio" != 0 ]; then
  git diff $ver 2>/dev/null >> "$diff" || bloquear_es "no se pudo leer el diff sin preparar"
  # Sin `-r`: el xargs de macOS anterior a 13 no lo conoce, fallaba callado y los archivos nuevos no se revisaban. Sin archivos, grep lee una entrada vacía y no halla nada.
  # Archivos nuevos: un grep por tanda (xargs), sin límite de tamaño; -I salta los binarios. Se guardan solo
  # las líneas candidatas, no los nombres, para evaluar cada valor. Se mira la SALIDA: grep da 2 con un
  # enlace roto aunque halle algo, y xargs 123 si una tanda no halló nada; antes eso apagaba la detección.
  hallados=$(mktemp "$trabajo/XXXXXX") || bloquear_es "no se pudo crear un temporal"
  caben() { [ "$(wc -c < "$hallados")" -lt "$TOPE_CANDIDATOS" ] || bloquear_es "hay demasiados renglones que evaluar en los archivos nuevos: agrega solo los que van (git add <archivo>)"; }
  git ls-files -z --others --exclude-standard 2>/dev/null | LC_ALL=C xargs -0 grep -IhiE "$patron_i" -- 2>/dev/null | head -c "$TOPE_CANDIDATOS" > "$hallados"; caben
  git ls-files -z --others --exclude-standard 2>/dev/null | LC_ALL=C xargs -0 grep -IhE "$patron" -- 2>/dev/null | head -c "$TOPE_CANDIDATOS" >> "$hallados"; caben
  revisar_coincidencias "$hallados"
fi
agregadas=$(mktemp "$trabajo/XXXXXX") || bloquear_es "no se pudo crear un temporal"
LC_ALL=C grep -aE '^\+' -- "$diff" > "$agregadas"; [ $? -le 1 ] || bloquear_es "no se pudo leer el diff"   # 1 = sin líneas nuevas
revisar_coincidencias "$agregadas"
exit 0
