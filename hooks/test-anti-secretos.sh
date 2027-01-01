#!/usr/bin/env bash
# Prueba de hooks/anti-secretos.sh con secretos SINTÉTICOS en un repo temporal.
# Cubre: diff chico y grande (SIGPIPE con pipefail), commit -a / -am, `git add … && git commit`,
# archivos nuevos sin rastrear, falsos positivos evitables y comandos que no son commit.
set -uo pipefail
HOOK="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/anti-secretos.sh"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
SECRETO="AKIA""IOSFODNN7EXAMPLE"   # partido para que el propio repo no lo contenga literal
f=0
fallo() { echo "FALLA $*"; f=1; }
nuevo_repo() { rm -rf "$t/r"; git init -q "$t/r"; printf 'x=1\n' > "$t/r/a.txt"; git -C "$t/r" add -A; git -C "$t/r" commit -qm base; }
correr() { # correr <comando> → imprime el código de salida del hook
  local json; json=$(python3 -c 'import json,sys; print(json.dumps({"tool_input":{"command":sys.argv[1]}}))' "$1")
  (cd "$t/r" && printf '%s' "$json" | bash "$HOOK" >/dev/null 2>&1); echo $?
}
espera() { local rc; rc=$(correr "$2"); [ "$rc" = "$1" ] || fallo "$3 (esperaba $1, dio $rc)"; }

# 1. secreto staged, diff chico → bloquea
nuevo_repo; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"; git -C "$t/r" add a.txt
espera 2 "git commit -m x" "secreto staged en diff chico"

# 2. secreto staged al inicio de un diff grande → bloquea (antes: SIGPIPE + pipefail lo dejaba pasar)
nuevo_repo; { printf 'k=%s\n' "$SECRETO"; seq 1 30000; } > "$t/r/grande.txt"; git -C "$t/r" add grande.txt
espera 2 "git commit -m x" "secreto al inicio de un diff de 30 000 líneas"

# 3. commit -am con el secreto solo en el árbol de trabajo → bloquea
nuevo_repo; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"
espera 2 "git commit -am x" "commit -am con secreto sin preparar"
espera 2 "git commit --all -m x" "commit --all con secreto sin preparar"
espera 2 "git commit -a -m x" "commit -a -m con secreto sin preparar"

# 4. `git add -A && git commit` con un archivo nuevo → bloquea
nuevo_repo; printf 'k=%s\n' "$SECRETO" > "$t/r/nuevo.txt"
espera 2 "git add -A && git commit -m x" "git add && commit con secreto en archivo nuevo"

# 4b. un archivo binario nuevo no debe cegar el escaneo del resto
nuevo_repo; printf 'k=%s\n' "$SECRETO" > "$t/r/nuevo.txt"; printf 'a\0b\0c' > "$t/r/img.bin"
espera 2 "git add -A && git commit -m x" "un binario sin rastrear no debe ocultar el secreto de otro archivo"

# 4c. `git -C <ruta> commit -a` y `git -c x=y commit -a`: el repo es el de -C, no el directorio actual
nuevo_repo; mkdir -p "$t/r/sub"; git -C "$t/r/sub" init -q; printf 'x=1\n' > "$t/r/sub/a.txt"
git -C "$t/r/sub" add -A; git -C "$t/r/sub" commit -qm base; printf 'k=%s\n' "$SECRETO" >> "$t/r/sub/a.txt"
espera 2 "git -C sub commit -am x" "git -C ruta commit -am"
nuevo_repo; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"
espera 2 "git -c user.name=x commit -a -m x" "git -c x=y commit -a"
# 4e. `git -C ~/…`: se expande; una ruta que no existe bloquea en vez de escanear otro repo
mkdir -p "$t/home"; rm -rf "$t/home/r"; cp -r "$t/r" "$t/home/r"
rc=$(cd / && printf '%s' '{"tool_input":{"command":"git -C ~/r commit -am x"}}' | HOME="$t/home" bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 2 ] || fallo "git -C ~/ruta commit -am con secreto (esperaba 2, dio $rc)"
git -C "$t/home/r" checkout -q -- . 2>/dev/null   # el mismo repo limpio: si ~ se expande, el hook lo encuentra y deja pasar
rc=$(cd / && printf '%s' '{"tool_input":{"command":"git -C ~/r commit -am x"}}' | HOME="$t/home" bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 0 ] || fallo "git -C ~/ruta limpio debe pasar: ~ se expande al repo (dio $rc)"
espera 2 "git -C /no/existe commit -m x" "git -C con ruta inexistente debe bloquear"

# 4e-bis. --git-dir / --work-tree: no se sabe qué repo revisar → bloquea
espera 2 "git --git-dir=/otro/.git commit -am x" "git --git-dir= debe bloquear"
espera 2 "git --work-tree /otro commit -m x" "git --work-tree debe bloquear"

# 4f. un archivo nuevo grande con el secreto al final (antes solo se leían 2 MB)
nuevo_repo; { seq 1 600000; printf 'k=%s\n' "$SECRETO"; } > "$t/r/grande.log"
espera 2 "git add -A && git commit -m x" "secreto al final de un archivo nuevo de más de 2 MB"

# 4d. el hook corre en una subcarpeta y el archivo nuevo está en la raíz
nuevo_repo; mkdir -p "$t/r/sub"; : > "$t/r/sub/.keep"; printf 'k=%s\n' "$SECRETO" > "$t/r/x.txt"
rc=$(cd "$t/r/sub" && printf '%s' '{"tool_input":{"command":"git add -A && git commit -m x"}}' | bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 2 ] || fallo "desde una subcarpeta, un archivo nuevo en la raíz con secreto (esperaba 2, dio $rc)"

# 4g. un enlace roto sin rastrear no debe apagar el escaneo de los archivos nuevos (grep rc 2, xargs rc 123)
nuevo_repo; printf 'k=%s\n' "$SECRETO" > "$t/r/nuevo.txt"; ln -s /no/existe "$t/r/roto"
espera 2 "git add -A && git commit -m x" "un enlace roto no debe ocultar el secreto de un archivo nuevo"

# 4g-bis. `cd <repo> && git commit -am`: el repo es el del cd, no el directorio del hook
nuevo_repo; mkdir -p "$t/otro"; rm -rf "$t/otro/r"; cp -r "$t/r" "$t/otro/r"; printf 'k=%s\n' "$SECRETO" >> "$t/otro/r/a.txt"
espera 2 "cd $t/otro/r && git commit -am x" "cd <repo> && git commit -am con secreto"

# 4g-ter. `cd` sin argumento va a HOME (no toma «&&» como carpeta); un HOME limpio deja pasar
nuevo_repo; mkdir -p "$t/home"; rm -rf "$t/home/.git"; git -C "$t/home" init -q
rc=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"cd && git commit -m x"}}' | HOME="$t/home" bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 0 ] || fallo "cd sin argumento a un HOME limpio debe pasar (dio $rc)"
rm -rf "$t/home/.git"

# 4g-cuater. separadores pegados, subshell y GIT_DIR=
nuevo_repo; mkdir -p "$t/p"; rm -rf "$t/p/r"; cp -r "$t/r" "$t/p/r"
rc=$(cd "$t/p" && printf '%s' '{"tool_input":{"command":"cd r; git commit -m x"}}' | bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 0 ] || fallo "cd r; git commit (separador pegado) a un repo limpio debe pasar (dio $rc)"
printf 'k=%s\n' "$SECRETO" >> "$t/p/r/a.txt"
espera 2 "(cd $t/p/r && git commit -am x)" "subshell (cd X && git commit -am) con secreto"
espera 2 "GIT_DIR=/otro/.git git commit -m x" "GIT_DIR= debe bloquear"
nuevo_repo
espera 2 "GIT_DIR=/otro/.git git -C $t/r commit -m x" "GIT_DIR= no se borra con un -C absoluto posterior"
espera 2 "git --git-dir=/otro/.git -C $t/r commit -m x" "--git-dir no se borra con un -C absoluto posterior"

# 4g-quinto. el cd de una subshell no sale de ella; el mensaje de bloqueo no ejecuta nada
nuevo_repo; mkdir -p "$t/limpio"; git -C "$t/limpio" init -q; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"; git -C "$t/r" add a.txt
espera 2 "(cd $t/limpio && true) && git commit -m x" "(cd otro && …) && git commit: el commit es en el actual"
msg=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"cd - && git commit -m x"}}' | bash "$HOOK" 2>&1 >/dev/null)
case "$msg" in *"command not found"*|*"orden no encontrada"*) fallo "el mensaje de bloqueo ejecutó una sustitución de comando";; esac
case "$msg" in *'cd $(…)'*) ;; *) fallo "el mensaje de bloqueo debe mostrar «cd \$(…)» literal";; esac

# 4g-sexto. `git -C $(…)` sin comillas: repo incierto → bloquea; el mensaje con heredoc entre comillas sí pasa
nuevo_repo
espera 2 'git -C $(git rev-parse --show-toplevel) commit -am x' "git -C \$(…) sin comillas debe bloquear"
espera 0 "git commit -m \"\$(cat <<'EOF'
mensaje largo
EOF
)\"" "mensaje con heredoc entre comillas en un repo limpio debe pasar"

# 4g-séptimo. pushd como cd; --git-dir sin commit no bloquea
nuevo_repo; rm -rf "$t/pp"; cp -r "$t/r" "$t/pp"; printf 'k=%s\n' "$SECRETO" >> "$t/pp/a.txt"
espera 2 "pushd $t/pp && git commit -am x" "pushd X && git commit -am con secreto"
espera 0 "git --git-dir=/x/.git cat-file commit HEAD" "--git-dir sin git commit no debe bloquear"

# 4h. commit con rutas explícitas: toma esas rutas del árbol de trabajo, no del índice
nuevo_repo; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"
espera 2 "git commit a.txt -m x" "git commit <ruta> con secreto sin preparar"
espera 2 "git commit -m x -- a.txt" "git commit -- <ruta> con secreto sin preparar"

# 4i. los formatos de llave distinguen mayúsculas: un base64 con «aKia…»/«AkIA…» (imágenes o fuentes incrustadas en
# un HTML) no es una llave de AWS; antes `grep -i` lo bloqueaba (una propuesta en HTML, 2026-11-10)
# (cadenas partidas, como SECRETO: el hook viejo las bloquearía en este mismo repo)
nuevo_repo; printf '<img src="data:image/png;base64,iVBOR%sw0KGgo=">\n' "aKia""53Ay6ZnKkQ9oetZ8""AkIA""lQUI3wIjXA0xIFwc" > "$t/r/p.html"
espera 0 "git add -A && git commit -m x" "base64 con «aKia…» en minúsculas mezcladas no es una llave"
nuevo_repo; printf 'x = "GHP_%s"\n' "abcdefghijklmnopqrstuvwxyz0123456789" > "$t/r/b.txt"
espera 0 "git add -A && git commit -m x" "«GHP_…» en mayúsculas no es un token de GitHub"
nuevo_repo; printf '<img src="data:image/png;base64,iVBOR%sw0KGgo=">\n' "aKia""53Ay6ZnKkQ9oetZ8""AkIA""lQUI3wIjXA0xIFwc" > "$t/r/p.html"
git -C "$t/r" add p.html
espera 0 "git commit -m x" "el mismo base64 ya preparado en el índice no es una llave"
# … y los formatos de llave en su case real siguen bloqueando
nueva="abcdefghijklmnopqrstuvwxyz0123456789"
for llave in "sk-""proj-abcdefghijklmnopqrstuvwx" "ghp_""abcdefghijklmnopqrstuvwxyz0123456789" "-----BEGIN OPENSSH ""PRIVATE KEY-----" \
  "github_""pat_11${nueva}_${nueva}" "gho_""$nueva" "ghu_""$nueva" "ghs_""$nueva" "ghr_""$nueva" "gl""pat-$nueva" "xo""xb-$nueva" "np""m_$nueva" "AI""za${nueva%?}" "AS""IAIOSFODNN7EXAMPLE" \
  "sk_""live_$nueva" "S""G.${nueva:0:22}.$nueva" "-----BEGIN PGP ""PRIVATE KEY BLOCK-----"; do
  nuevo_repo; printf 'v = %s\n' "$llave" > "$t/r/k.txt"
  espera 2 "git add -A && git commit -m x" "formato de llave en su case real: ${llave:0:12}…"
done
for nombre in SECRET_""KEY aws_secret_access_""key PRIVATE_""KEY DB_""PASS; do
  nuevo_repo; printf '%s=%s\n' "$nombre" "$nueva" > "$t/r/.env"
  espera 2 "git add -A && git commit -m x" "nombre que anuncia una clave: $nombre"
done
# Un byte que no es UTF-8 antes de la llave (texto de Windows), un color de terminal o una comilla escapada de JSON la escondían.
for antes in '\223' '\033[32m' '\\u0022'; do
  nuevo_repo; printf "clave: ${antes}%s\n" "sk-""proj-abcdefghijklmnopqrstuvwx" > "$t/r/w.txt"
  espera 2 "git add -A && git commit -m x" "llave nueva tras «$antes»"
  git -C "$t/r" add -A; espera 2 "git commit -m x" "llave preparada tras «$antes»"
done
# La configuración de quien hace el commit no puede dejar ciego al gancho.
for par in "color.ui always" "diff.external /bin/true" "color.diff always"; do
  nuevo_repo; git -C "$t/r" config ${par% *} "${par#* }"; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"; git -C "$t/r" add a.txt
  espera 2 "git commit -m x" "secreto preparado con $par"
  nuevo_repo; git -C "$t/r" config ${par% *} "${par#* }"; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"; espera 2 "git commit -am x" "secreto sin preparar con $par"
done
nuevo_repo; printf 'first_pass = calcular_primera_vuelta(x)\nkey = secretaria_general\n' > "$t/r/c.py"
espera 0 "git add -A && git commit -m x" "«first_pass» y «key» solos no anuncian una clave"
# un temporal que no se puede crear bloquea (falla cerrado), no deja pasar el commit sin revisar.
# Cambio LIMPIO en el índice: el único camino al 2 es fallar cerrado (con un secreto, el 2 no probaría nada)
nuevo_repo; printf 'y=2\n' >> "$t/r/a.txt"; git -C "$t/r" add a.txt
rc=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"git commit -m x"}}' | TMPDIR=/no/existe bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 2 ] || fallo "sin poder crear temporales el hook debe bloquear (dio $rc)"
# un `git diff` que falla también bloquea (antes dejaba el temporal vacío y el commit pasaba)
mkdir -p "$t/gitfalso"; real_git=$(command -v git)
printf '#!/bin/sh\n[ "$1" = diff ] && exit 128\nexec "%s" "$@"\n' "$real_git" > "$t/gitfalso/git"; chmod +x "$t/gitfalso/git"
nuevo_repo; printf 'y=2\n' >> "$t/r/a.txt"; git -C "$t/r" add a.txt   # limpio, como arriba
rc=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"git commit -m x"}}' | PATH="$t/gitfalso:$PATH" bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 2 ] || fallo "si git diff falla el hook debe bloquear (dio $rc)"
# carpeta que aún no es repo: `git init && git add . && git commit` revisa los archivos de la carpeta
# (antes pasaba sin revisar nada; con el fallo cerrado de `git diff` se habría bloqueado siempre)
corre_en() { (cd "$1" && printf '%s' "$(python3 -c 'import json,sys; print(json.dumps({"tool_input":{"command":sys.argv[1]}}))' "$2")" | bash "$HOOK" >/dev/null 2>&1); echo $?; }
rm -rf "$t/sinrepo"; mkdir -p "$t/sinrepo"; printf 'x=1\n' > "$t/sinrepo/a.txt"
rc=$(corre_en "$t/sinrepo" "git init && git add . && git commit -m init"); [ "$rc" = 0 ] || fallo "carpeta nueva limpia con git init debe pasar (dio $rc)"
rc=$(corre_en "$t/sinrepo" "git commit -m x"); [ "$rc" = 0 ] || fallo "git commit fuera de un repo y sin init debe pasar: falla solo (dio $rc)"
printf 'k=%s\n' "$SECRETO" > "$t/sinrepo/llave.txt"
rc=$(corre_en "$t/sinrepo" "git init && git add . && git commit -m init"); [ "$rc" = 2 ] || fallo "carpeta nueva con secreto y git init debe bloquear (dio $rc)"
# … pero las palabras clave siguen sin distinguir mayúsculas
nuevo_repo; printf 'API_KEY: "%s"\n' "abc123def456ghi789" > "$t/r/c.txt"
espera 2 "git add -A && git commit -m x" "«API_KEY:» en mayúsculas sigue bloqueando"
nuevo_repo; printf 'Password=%s\n' "abc123def456ghi789" >> "$t/r/a.txt"; git -C "$t/r" add a.txt
espera 2 "git commit -m x" "«Password=» staged sigue bloqueando"

# 4j. excepciones por VALOR, nunca por línea: una fixture no tapa otra asignación ni un formato de llave.
# Los valores sin marca también son sintéticos; se arman con printf para no alertar sobre esta prueba.
probar_linea() { # <salida> <texto> <nombre> [indice|trabajo|nuevo|sinrepo]
  local esperado=$1 texto=$2 nombre=$3 modo=${4:-indice} rc comando
  if [ "$modo" = sinrepo ]; then
    rm -rf "$t/sinrepo"; mkdir -p "$t/sinrepo"; printf '%s\n' "$texto" > "$t/sinrepo/a.txt"
    rc=$(corre_en "$t/sinrepo" "git init && git add . && git commit -m init")
    [ "$rc" = "$esperado" ] || fallo "$nombre ($modo: esperaba $esperado, dio $rc)"
    return
  fi
  nuevo_repo
  case "$modo" in
    indice) printf '%s\n' "$texto" >> "$t/r/a.txt"; git -C "$t/r" add a.txt; comando="git commit -m x" ;;
    trabajo) printf '%s\n' "$texto" >> "$t/r/a.txt"; comando="git commit -am x" ;;
    nuevo) printf '%s\n' "$texto" > "$t/r/nuevo.txt"; comando="git add -A && git commit -m x" ;;
  esac
  espera "$esperado" "$comando" "$nombre ($modo)"
}
falsa=$(printf '"apiKey": "%s",' "solo-fixture")
real=$(printf '"apiKey": "%s",' "abC123deF456ghI789")
for modo in indice trabajo nuevo sinrepo; do
  probar_linea 0 "$falsa" "fixture explícita" "$modo"
  probar_linea 2 "$real" "misma asignación sin marca de prueba" "$modo"
  probar_linea 2 "$falsa $real" "falsa seguida de real en la misma línea" "$modo"
  probar_linea 2 "$real $falsa" "real seguida de falsa en la misma línea" "$modo"
  probar_linea 2 "$(printf "token = '%s'; fixture_api_key = '%s'" 'abcdefghijklmnop\' 'solo-fixture')" "backslash literal en comillas simples de shell" "$modo"
  for separador in ';' ',' '&&' '||' '('; do
    probar_linea 2 "$(printf 'api_key=%s%stoken=%s' 'abC123deF456ghI789' "$separador" 'solo-fixture')" "asignaciones sin espacios, separadas por $separador" "$modo"
  done
  probar_linea 2 "$real // fixture" "marca en comentario no exime el valor" "$modo"
  probar_linea 2 "$(printf '"fixture_apiKey": "%s"' 'abC123deF456ghI789')" "marca en nombre no exime el valor" "$modo"
  for llave in "$SECRETO" "AKIA""FIXTURE123456789" "sk-""ant-oat-fixture-no-es-credencial" \
    "ghp_""fixtureabcdefghijklmnopqrstuvwxyz" "-----BEGIN OPENSSH ""PRIVATE KEY-----"; do
    probar_linea 2 "$(printf 'token = "%s"; %s' "$llave" "$falsa")" "formato de llave no se exime por fixture" "$modo"
  done
done
# Un valor de prueba se ve como tal entero (council del PR #110): minúsculas y guiones, con «fixture» como palabra.
for valor in fixture-de-x solo-fixture fixture-de-prueba prefijo-fixture-sufijo valor-no-es-credencial; do   # ≥ 12: si no, grep ni lo marca
  probar_linea 0 "$(printf "Password = '%s'" "$valor")" "valor de prueba $valor"
done
probar_linea 0 "$(printf 'API_KEY=%s' 'prefijo-fixture-sufijo')" "fixture sin comillas"
probar_linea 0 "$falsa $falsa" "dos valores falsos en la misma línea"
probar_linea 0 "$(printf '%s\r' "$falsa")" "fin de renglón CRLF"
# Lo que antes eximía por subcadena y podía ser una credencial real (partidas para que no casen escritas aquí).
for valor in "q7F9v2fake""L8x4Q1wzR6n3" "Change""me123456!" "YWJfake""Nq8vR2sL5==" "abC123deF456ghI789 (exam""ple)" \
  "FiXtUrE-abc123def456" "solofixture1234" "$(printf 'a%.0s' $(seq 45))-fixture" "prefijo-test-sufijo" "prefijo-demo-sufijo" "prefijo-ejemplo-sufijo"; do
  probar_linea 2 "$(printf 'api_key = "%s"' "$valor")" "no es valor de prueba: $valor"
done
probar_linea 2 "$(printf 'api%s = process.env.API_KEY || "%s"' Key 'abC123deF456ghI789')" "process.env con literal de respaldo"
probar_linea 2 "$(printf 'tok%s=\rabC123deF456ghI%s' en 789)" "un \\r suelto no parte el renglón para eximirlo"
# Segunda ronda del council: el valor de prueba no puede seguir con más expresión.
for cola in ' || "abC123deF456ghI789"' ' + "abC123deF456ghI789"' ' && x' "abC123deF456ghI789"; do
  probar_linea 2 "$(printf 'api%s = "solo-fixture"%s' Key "$cola")" "valor de prueba seguido de: $cola"
done
probar_linea 2 "$(printf 'pass%s=solo-fixture!Q7r9V2m4' word)" "valor sin comillas con sufijo"
probar_linea 2 "$(printf "PASS%s='solo-fixture'Q7r9V2m4" WORD)" "concatenación de shell tras el valor"
for cola in ',Q7r9V2m4xx' '#abC123deF456ghI789' ';abC123deF456ghI789'; do
  probar_linea 2 "$(printf 'pass%s=solo-fixture%s' word "$cola")" "sin comillas, pegado al valor: $cola"
done
probar_linea 2 "$(printf 'api%s = "solo-fixture") || "abC123deF456ghI789"' _key)" "cierre seguido de otra expresión"
probar_linea 0 "$(printf '{"api%s": "solo-fixture", "model": "fx"}' Key)" "JSON en un renglón: la siguiente clave no es expresión"
probar_linea 2 "$(printf 'export API_%s=solo-fixture OTRA=1' KEY)" "otra asignación detrás: ambiguo (en INI es un solo valor)"
probar_linea 2 "$(printf 'pass%s=solo-fixture X=Q7r9V2m4aB6c' word)" "INI: «X=» detrás sigue siendo el valor"
probar_linea 2 "$(printf 'export PASS%s="solo-fixture""abC123deF456ghI789":' WORD)" "concatenación de shell que parece clave JSON"
probar_linea 2 "$(printf "export PASS%s='solo-fixture''abC123deF456ghI789'" WORD)" "concatenación de shell con comillas simples"
probar_linea 2 "$(printf 'TOK%s=solo-fixture\vX=abC123deF456ghI789' EN)" "\\v no separa palabras en shell"
probar_linea 2 "$(printf 'API_%s=solo-fixture  # de prueba' KEY)" "sin comillas seguido de «#»: en INI es parte del valor"
probar_linea 2 "$(printf 'tok%s=solo-fixture #Q7r9V2m4aB6c' en)" "INI: «#» a media línea no es comentario"
probar_linea 2 "$(printf 'pass%s: "solo-fixture", "x": "Q7r9V2m4aB6c"' word)" "clave sin comillas: no es JSON"
probar_linea 2 "$(printf "PASS%s='solo-fixture'#abC123deF456ghI789" WORD)" "# pegado a la comilla concatena en shell"
probar_linea 2 "$(printf 'api_%s: solo-fixture abC123deF456ghI789' key)" "YAML: el valor sigue tras el espacio"
probar_linea 2 "$(printf 'api_%s: solo-fixture //abC123deF456ghI789' key)" "YAML: // no es comentario"
probar_linea 2 "$(printf 'api_%s: solo-fixture X=abC123deF456ghI789' key)" "YAML: «X=» detrás sigue siendo el valor"
probar_linea 2 "$(printf 'api_%s: solo-fixture # de prueba' key)" "sin comillas, ni comentario (YAML o INI: ambiguo)"
for cola in ',' ';' ')' ' # comentario' ' // comentario' '}'; do
  probar_linea 0 "$(printf 'api%s = "solo-fixture"%s' Key "$cola")" "valor de prueba seguido de $cola"
done
for valor in '$API_KEY' '${API_KEY}' 'os.environ["API_KEY"]' "os.environ['API_KEY']"; do
  probar_linea 0 "$(printf 'api_key = %s' "$valor")" "referencia a variable $valor (no casa con el patrón)"
done
probar_linea 2 "$real $(printf 'descripcion = "%s"' 'solo-fixture')" "marca en otro campo no exime el valor"
probar_linea 2 "$(printf 'token = "%s"; descripcion = "fixture"' 'abcdefghijklmnop\\')" "comilla tras escape no absorbe otro campo"
probar_linea 2 "$(printf 'password = "%s' 'solo-fixture')" "valor sin comilla de cierre no se exime"
# Avisos del sello de a2c009b: un valor sin comillas no se traga la asignación siguiente, y en una carpeta sin repo
# un archivo ilegible no bloquea un commit limpio.
# Armadas al correr: escritas literales, el hook instalado (anterior a este arreglo) bloquearía su propio commit.
probar_linea 2 "$(printf 'tok%s=fixture-api_%s=abC123deF456ghI%s' en key 789)" "fixture pegado a otra asignación no exime la llave real"
probar_linea 0 "$(printf 'tok%s=solo-fixture-de-prueba' en)" "fixture sin comillas, solo"
rm -rf "$t/sinrepo"; mkdir -p "$t/sinrepo"; printf 'y=2\n' > "$t/sinrepo/limpio.txt"; printf 'z\n' > "$t/sinrepo/ilegible.txt"; chmod 000 "$t/sinrepo/ilegible.txt"
if [ -r "$t/sinrepo/ilegible.txt" ]; then
  echo "AVISO: el archivo 000 es legible (¿root?): no se prueba la carpeta con un ilegible"; rc=0
else
  rc=$(cd "$t/sinrepo" && printf '%s' '{"tool_input":{"command":"git init && git add limpio.txt && git commit -m x"}}' | bash "$HOOK" >/dev/null 2>&1; echo $?)
fi
chmod 600 "$t/sinrepo/ilegible.txt"
[ "$rc" = 0 ] || fallo "carpeta sin repo con un archivo ilegible y nada secreto no debe bloquear (dio $rc)"
# Si falla el evaluador: un diff limpio pasa (no hace falta python3) y uno sospechoso bloquea (falla cerrado).
mkdir -p "$t/pythonfalso"; printf '#!/bin/sh\nexit 1\n' > "$t/pythonfalso/python3"; chmod +x "$t/pythonfalso/python3"
nuevo_repo; printf 'y=2\n' >> "$t/r/a.txt"; git -C "$t/r" add a.txt
rc=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"git commit -m x"}}' | PATH="$t/pythonfalso:$PATH" bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 0 ] || fallo "sin python3, un diff limpio debe pasar (dio $rc)"
nuevo_repo; printf '%s\n' "$falsa" >> "$t/r/a.txt"; git -C "$t/r" add a.txt
rc=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"git commit -m x"}}' | PATH="$t/pythonfalso:$PATH" bash "$HOOK" >/dev/null 2>&1; echo $?)
[ "$rc" = 2 ] || fallo "sin python3, una línea sospechosa bloquea aunque sea de prueba (dio $rc)"
# Sin python3, un commit hacia otro repo (cd / -C) no se revisa en el directorio actual: se bloquea.
nuevo_repo; mkdir -p "$t/otro2"; git init -q "$t/otro2"; printf 'k=%s\n' "$SECRETO" > "$t/otro2/s.txt"; git -C "$t/otro2" add s.txt
for c in "cd $t/otro2 && git commit -m x" "git -C $t/otro2 commit -m x" "cd\\t$t/otro2 && git commit -m x" "cd;git commit -m x" "(cd;git commit -m x)"; do
  rc=$(cd "$t/r" && printf '{"tool_input":{"command":"%s"}}' "$c" | PATH="$t/pythonfalso:$PATH" bash "$HOOK" >/dev/null 2>&1; echo $?)
  [ "$rc" = 2 ] || fallo "sin python3, «$c» debe bloquear (dio $rc)"
done

# 5. el secreto solo está sin preparar y el commit no lo incluye → no bloquea
nuevo_repo; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"; printf 'y=2\n' > "$t/r/b.txt"; git -C "$t/r" add b.txt
espera 0 "git commit -m 'usa la bandera -a luego'" "commit sin -a no debe escanear lo no preparado"

# 6. un -m con una «a» en el mensaje no es -a
espera 0 "git commit -m a" "-m a no es commit -a"

# 7. diff limpio, y comando que no es commit
nuevo_repo; printf 'y=2\n' >> "$t/r/a.txt"; git -C "$t/r" add a.txt
espera 0 "git commit -m x" "diff limpio"
nuevo_repo; printf 'k=%s\n' "$SECRETO" >> "$t/r/a.txt"; git -C "$t/r" add a.txt
espera 0 "git status" "un comando que no es commit"

# «sk-» dentro de una palabra más larga no es una llave (2026-11-17: un nombre de archivo «magisk-patched-…» bloqueó un commit
# legítimo dos veces). Las cadenas se arman partidas para que este archivo no contenga el patrón que prueba. La llave real sigue bloqueando: al inicio del renglón, tras «=», «:», espacio o comilla.
nuevo_repo; printf 'archivo: magis%s.img\n' 'k-patched-cotejado-30700' >> "$t/r/a.txt"; git -C "$t/r" add a.txt
espera 0 "git commit -m x" "«sk-» dentro de una palabra (magisk-…) no debe bloquear"
nuevo_repo; printf 'nota del ris%s pendiente\n' 'k-assessment-completo-2026-11' >> "$t/r/a.txt"; git -C "$t/r" add a.txt
espera 0 "git commit -m x" "«sk-» dentro de una palabra (risk-…) no debe bloquear"
# Council del PR #112: tras un salto escapado («\n», «\r», «\t») o un byte codificado de URL («%3D») el carácter previo
# es una letra o un dígito, y ahí sí puede ir una llave real (un .env metido en una cadena JSON, una URL con la llave).
nuevo_repo; printf 'tabla de ries%s y de des%s\n' 'k-assessment-completo-2026-11' 'k-particionado-de-prueba-01' >> "$t/r/a.txt"; git -C "$t/r" add a.txt
espera 0 "git commit -m x" "«sk-» tras una letra que no es escape sigue sin bloquear"
for prefijo in '' 'k=' 'k: ' 'k="' "k='" 'usa ' '(' '`' 'x_' 'A=1\n' 'a\r' 'a\t' 'u?k%3D' 'u?k%3d'; do
  nuevo_repo; printf '%ssk-%s\n' "$prefijo" 'abcdefghij0123456789ABCD' >> "$t/r/a.txt"; git -C "$t/r" add a.txt
  espera 2 "git commit -m x" "llave sk- real tras «$prefijo» debe bloquear"
done

# Fuera de un repo se revisa la carpeta en cuanto aparecen «git», «commit» e «init». Lo que no cabe en el plazo solo se bloquea si la orden está escrita
# (2026-12-27: desde ~ el hook agotaba su plazo y bloqueaba scripts que solo mencionaban las palabras, 10 en una semana).
mkdir -p "$t/suelta/casa/proyecto" "$t/lento"; printf 'k=%s\n' "$SECRETO" > "$t/suelta/s.txt"
afuera() { # <rc esperado> <comando> <qué se prueba> [carpeta]
  local rc; rc=$(cd "${4:-$t/suelta}" && python3 -c 'import json,sys; print(json.dumps({"tool_input":{"command":sys.argv[1]}}))' "$2" | HOME="${CASA_FALSA:-$HOME}" PATH="${TOPE_FALSO:+$TOPE_FALSO:}$PATH" bash "$HOOK" >/dev/null 2>&1; echo $?)
  [ "$rc" = "$1" ] || fallo "$3 (dio $rc)"
}
MENCIONA=$'python3 - <<\'E\'\nprint("git"); print("commit"); print("init")\nE'
LISTA=$'python3 - <<\'E\'\nimport subprocess as s\ns.run(["git", "-C", ".", "init", "-q"]); s.run(["git", "commit", "-am", "x"])\nE'
PROPIA=$'python3 - <<\'E\'\ng = lambda *a: run(["git", *a])\ng("init"); g("commit", "-m", "x")\nE'
afuera 2 "git init -q && git add . && git commit -m x" "un repo nuevo con una llave debe bloquear"
afuera 2 "git -C . init; git add .; git commit -m x" "git con opciones antes de init también"
afuera 2 $'git \\\n  init -q\ngit add .\ngit commit -m x' "init en el renglón siguiente, continuado con barra"
afuera 2 'bash -c "git init && git add . && git commit -m x"' "dentro de un bash -c"
afuera 2 "$LISTA" "desde Python, como lista"
afuera 2 "$PROPIA" "desde Python, con una función propia"
afuera 2 "$MENCIONA" "con una llave en la carpeta, ante la duda se bloquea"
# ~ y lo que está por encima no se recorren: con la orden escrita se bloquea al momento; si solo se mencionan las palabras, pasa
rm -f "$t/suelta/s.txt"; printf 'y=1\n' > "$t/suelta/casa/proyecto/a.txt"
export CASA_FALSA="$t/suelta/casa"
afuera 2 "git init && git add a && git commit -m x" "crear el repo en ~ se bloquea con su motivo" "$CASA_FALSA"
afuera 2 "git init && git add a && git commit -m x" "y por encima de ~ también" "$t/suelta"
afuera 2 "$LISTA" "en ~, también como lista" "$CASA_FALSA"
afuera 0 "$MENCIONA" "en ~, solo mencionar las palabras no bloquea" "$CASA_FALSA"
afuera 0 "git commit -m init" "en ~, «init» como mensaje no es crear un repo" "$CASA_FALSA"
for l in '["git", "commit", "-m", "init"]' '["git", "log", "--grep", "init"]'; do afuera 0 "python3 -c 'import subprocess as s; s.run($l); s.run([\"git\", \"commit\"])'" "en ~, «$l» tampoco" "$CASA_FALSA"; done
for l in '["git", "init"]' '["git", "-C", d, "init", "-q"]' "['git', '-c', 'a.b=c', 'init']"; do afuera 2 "python3 - <<E
import subprocess as s
s.run($l); s.run([\"git\", \"commit\", \"-m\", \"x\"])
E" "en ~, «$l» sí" "$CASA_FALSA"; done
afuera 2 'git -C "mi carpeta" init && git commit -m x' "en ~, con -C y una ruta con espacios" "$CASA_FALSA"
afuera 0 "git init && git add a && git commit -m x" "en la carpeta de un proyecto limpio pasa" "$CASA_FALSA/proyecto"
afuera 0 "cd proyecto && git init && git add a.txt && git commit -m x" "desde ~, con cd a un proyecto limpio pasa" "$CASA_FALSA"
unset CASA_FALSA
# otra carpeta enorme: la revisión vence a medias
printf '#!/bin/sh\n[ -z "$HALLADO" ] || printf "%%s\\n" "$HALLADO"\nexit 124\n' > "$t/lento/timeout"; chmod +x "$t/lento/timeout"; export TOPE_FALSO="$t/lento"
afuera 2 "git init && git add . && git commit -m x" "si no se alcanzó a revisar, la orden escrita se bloquea" "$t/suelta/casa/proyecto"
afuera 0 "$MENCIONA" "si no se alcanzó a revisar, mencionar no bloquea" "$t/suelta/casa/proyecto"
HALLADO="k=$SECRETO" afuera 2 "$MENCIONA" "una llave hallada antes de vencer sí cuenta" "$t/suelta/casa/proyecto"
unset TOPE_FALSO
# muchos megabytes de renglones que evaluar: se responde dentro del plazo de pi (10 s) y la orden escrita no pasa sin revisar
python3 -c 'import sys; print((sys.argv[1] + "\n") * 2000000)' "$falsa" > "$t/suelta/casa/proyecto/muchos.txt"; inicio=$SECONDS
afuera 2 "git init && git add . && git commit -m x" "con demasiados renglones que evaluar, la orden escrita se bloquea" "$t/suelta/casa/proyecto"
[ $((SECONDS - inicio)) -lt 9 ] || fallo "con demasiados renglones que evaluar tardó $((SECONDS - inicio)) s"
(trap '' PIPE; afuera 2 "git init && git add . && git commit -m x" "lo mismo donde SIGPIPE viene ignorado" "$t/suelta/casa/proyecto"; exit "$f") || f=1

# Temporales: ninguno queda, ni al pasar ni al bloquear; lo que dejó una revisión a la que mataron lo quita la siguiente, y lo de una en curso no se toca.
nuevo_repo; mkdir "$t/tmp"; export TMPDIR="$t/tmp"
espera 0 "git commit -m x" "un commit limpio pasa"; printf 'k=%s\n' "$SECRETO" > "$t/r/nuevo.txt"; espera 2 "git add -A && git commit -m x" "y uno con llave no"
[ -z "$(ls -A "$TMPDIR")" ] || fallo "quedaron temporales: $(ls "$TMPDIR")"
viejos() { touch -d '10 minutes ago' "$@" 2>/dev/null || touch -A -001000 "$@"; }
mkdir "$TMPDIR/kit-secretos.viejo1" "$TMPDIR/kit-secretos.ahora1" "$TMPDIR/kit-secretos.de-otro-programa" "$TMPDIR/ajeno"; viejos "$TMPDIR/kit-secretos.viejo1" "$TMPDIR/kit-secretos.de-otro-programa" "$TMPDIR/ajeno"
espera 2 "git add -A && git commit -m x" "sigue bloqueando"
[ "$(ls "$TMPDIR" | sort | tr '\n' ' ')" = "ajeno kit-secretos.ahora1 kit-secretos.de-otro-programa " ] || fallo "el barrido de temporales dejó: $(ls "$TMPDIR" | tr '\n' ' ')"
# A uno que matan de verdad a media revisión le queda su carpeta; la siguiente, pasado el plazo, la quita
rm -rf "$TMPDIR"/*; mkdir "$t/pausa"; printf '#!/bin/sh\ncase "$*" in *--cached*) sleep 3 ;; esac\nexec %s "$@"\n' "$(command -v git)" > "$t/pausa/git"; chmod +x "$t/pausa/git"
(cd "$t/r" && exec env PATH="$t/pausa:$PATH" bash "$HOOK" <<< '{"tool_input":{"command":"git commit -m x"}}' >/dev/null 2>&1) & muere=$!; sleep 1.5; kill -9 "$muere" 2>/dev/null; wait "$muere" 2>/dev/null
[ "$(ls "$TMPDIR" | wc -l)" -eq 1 ] || fallo "la prueba de matarlo a medias no dejó una carpeta: $(ls "$TMPDIR")"
viejos "$TMPDIR"/*; espera 2 "git add -A && git commit -m x" "tras uno muerto sigue bloqueando"; [ -z "$(ls -A "$TMPDIR")" ] || fallo "quedó la carpeta del que mataron"
# Si lo abandonado no deja crear la carpeta nueva (disco lleno), se barre primero: aquí un mktemp que falla mientras quede algo viejo
mkdir "$TMPDIR/kit-secretos.llena1" "$t/lleno"; viejos "$TMPDIR/kit-secretos.llena1"; printf '#!/bin/sh\n[ -d "%s/kit-secretos.llena1" ] && exit 1\nexec %s "$@"\n' "$TMPDIR" "$(command -v mktemp)" > "$t/lleno/mktemp"; chmod +x "$t/lleno/mktemp"
dice=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"git add -A && git commit -m x"}}' | PATH="$t/lleno:$PATH" bash "$HOOK" 2>&1 >/dev/null); [[ "$dice" == *credenciales* ]] || fallo "con lo viejo llenando el disco no se pudo revisar: $dice"
# El xargs de un macOS viejo no conoce «-r»: los archivos nuevos se revisan igual
mkdir "$t/xviejo"; printf '#!/bin/sh\nfor a; do case "$a" in -r) echo "xargs: illegal option -- r" >&2; exit 1 ;; grep) break ;; esac; done\nexec %s "$@"\n' "$(command -v xargs)" > "$t/xviejo/xargs"; chmod +x "$t/xviejo/xargs"
rc=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"git add -A && git commit -m x"}}' | PATH="$t/xviejo:$PATH" bash "$HOOK" >/dev/null 2>&1; echo $?); [ "$rc" = 2 ] || fallo "con un xargs sin -r pasó una llave en un archivo nuevo (rc $rc)"
# Más renglones sospechosos de los que caben: se bloquea con su razón, dentro del plazo, y sin dejar la copia
nuevo_repo; rm -rf "$TMPDIR"/*; python3 -c 'print("token = solo-fixture-de-prueba\n" * 1700000)' > "$t/r/enorme.txt"; inicio=$SECONDS
dice=$(cd "$t/r" && printf '%s' '{"tool_input":{"command":"git add -A && git commit -m x"}}' | bash "$HOOK" 2>&1 >/dev/null); rc=$?
{ [ "$rc" = 2 ] && [[ "$dice" == *"demasiados renglones"* ]]; } || fallo "50 MB de renglones sospechosos (rc $rc: $dice)"
[ $((SECONDS - inicio)) -lt 9 ] || fallo "50 MB de renglones sospechosos tardó $((SECONDS - inicio)) s"
[ -z "$(ls -A "$TMPDIR")" ] || fallo "al bloquear por tamaño quedaron temporales"
unset TMPDIR

[ "$f" -eq 0 ] && echo "TODO OK"
exit "$f"
