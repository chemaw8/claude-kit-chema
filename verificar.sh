#!/usr/bin/env bash
# Verifica los límites cuantitativos del Kit Chema (spec P1, P4).
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
fallas=0
total_desc=0

chk() { # chk <descripcion> <condicion(0=ok)>
  if [ "$2" -eq 0 ]; then echo "OK    $1"; else echo "FALLA $1"; fallas=1; fi
}

# 1. Núcleo < 150 líneas
if [ -f nucleo/CLAUDE.md ]; then
  lineas=$(wc -l < nucleo/CLAUDE.md)
  [ "$lineas" -lt 150 ]; chk "nucleo/CLAUDE.md tiene $lineas líneas (< 150)" $?
fi

# 2. Descriptions < 1024 caracteres (las frases gatillo se validan aparte, con jueces)
for f in skills/*/SKILL.md; do
  [ -e "$f" ] || continue
  desc=$(awk '/^description:/{sub(/^description:[ ]*/,""); gsub(/^["'"'"']|["'"'"']$/,""); print; exit}' "$f")
  n=${#desc}
  total_desc=$((total_desc+n))
  [ "$n" -gt 0 ] && [ "$n" -lt 1024 ]; chk "$f description $n chars (0<n<1024)" $?
done

# 2b. Suma de descriptions: informativa siempre; aviso sin bloquear si > 6000.
# El presupuesto real del listado de skills es global (~16k chars sobre todas
# las instaladas, del kit y ajenas — issue claude-code#13099); un linter de repo
# solo ve las del kit: esto es higiene del footprint propio, no un blindaje.
echo "INFO  descriptions del kit suman $total_desc chars"
if [ "$total_desc" -gt 6000 ]; then
  echo "AVISO la suma rebasa 6000 chars: considera adelgazar antes de añadir más (no bloquea)"
fi

# 2d. description sin comillas que trae «: » no es YAML válido: pi la parsea estricto y descarta el archivo
# (pi-harness/docs/validacion-001.md; council v1.31.1). Claude Code la tolera, por eso nadie lo ve en uso.
for f in skills/*/SKILL.md agents/*.md commands/*.md; do
  [ -e "$f" ] || continue
  awk 'NR==1&&$0!="---"{exit} NR>1&&$0=="---"{exit} /^description: [^"'"'"']/&&/: .*: /{bad=1} END{exit bad}' "$f"
  chk "$f description sin «: » fuera de comillas (YAML estricto)" $?
done

# 2c. license: declarada en el frontmatter de cada skill (estándar agentskills.io)
for f in skills/*/SKILL.md; do
  [ -e "$f" ] || continue
  grep -q '^license:' "$f"; chk "$f declara license: en frontmatter" $?
done

# 3. SKILL.md < 5000 palabras
for f in skills/*/SKILL.md; do
  [ -e "$f" ] || continue
  palabras=$(wc -w < "$f")
  [ "$palabras" -lt 5000 ]; chk "$f tiene $palabras palabras (< 5000)" $?
done

# 3b. Subagentes: los que el núcleo promete tienen que existir, ser válidos y
# ser instalables. Sin esto el kit puede anunciar agentes que nadie instala
# (council v1.11, hallazgo H-1: instalar.sh no copiaba agents/).
prometidos=$(awk '/^Agentes listos del kit:/,/^$/' nucleo/CLAUDE.md | grep -oE '`[a-z-]+`' | tr -d '`' | sort -u)
for nombre in $prometidos; do
  f="agents/$nombre.md"
  [ -f "$f" ]; chk "el núcleo promete '$nombre' y existe $f" $?
done
for f in agents/*.md; do
  [ -e "$f" ] || continue
  fm=$(awk '/^---$/{c++;next} c==1' "$f")
  # name coincide con el nombre de archivo
  nm=$(printf '%s\n' "$fm" | awk '/^name:/{sub(/^name:[ ]*/,"");print;exit}')
  [ "$nm" = "$(basename "$f" .md)" ]; chk "$f name '$nm' coincide con el archivo" $?
  # model válido
  mdl=$(printf '%s\n' "$fm" | awk '/^model:/{sub(/^model:[ ]*/,"");print;exit}')
  case "$mdl" in haiku|sonnet|opus|fable|inherit) ok=0 ;; *) ok=1 ;; esac
  chk "$f model '$mdl' es válido" $ok
  # description presente y < 1024 chars (mismo presupuesto que las skills)
  d=$(printf '%s\n' "$fm" | awk '/^description:/{sub(/^description:[ ]*/,"");print;exit}')
  n=${#d}
  [ "$n" -gt 0 ] && [ "$n" -lt 1024 ]; chk "$f description $n chars (0<n<1024)" $?
done
# el instalador debe copiar agents/ (si no, los agentes nunca llegan a ~/.claude)
grep -q 'DIR/agents' instalar.sh; chk "instalar.sh instala agents/" $?

# 3c. Comandos y scripts: mismo riesgo que los agentes — el kit puede publicar
# comandos que el instalador nunca copia (pasó con /revisar-salud hasta v1.13).
grep -q 'DIR/commands' instalar.sh; chk "instalar.sh instala commands/" $?
bash scripts/test-aislados.sh >/dev/null 2>&1; chk "ningún gancho corre un módulo de Python de la carpeta del proyecto (scripts/test-aislados.sh)" $?
bash scripts/test-lista-skills.sh >/dev/null 2>&1; chk "instalar.sh da espacio a la lista de skills (scripts/test-lista-skills.sh)" $?
grep -q 'DIR/scripts' instalar.sh;  chk "instalar.sh instala scripts/" $?

for f in commands/*.md; do
  [ -e "$f" ] || continue
  d=$(awk '/^---$/{c++;next} c==1 && /^description:/{sub(/^description:[ ]*/,"");print;exit}' "$f")
  n=${#d}
  [ "$n" -gt 0 ] && [ "$n" -lt 1024 ]; chk "$f description $n chars (0<n<1024)" $?
done

# Los comandos no deben invocar skills que ya no existen (referencia muerta).
# Se extrae CUALQUIER token kit-<algo> (no solo el fraseo literal 'skill kit-x':
# también entre backticks, con Skill(...), etc.) y se compara contra skills/. La
# lista blanca cubre los kit-* que NO son skills (el kit mismo, el hook).
SKILL_WHITELIST="kit-chema kit-chema-contexto"
for f in commands/*.md; do
  [ -e "$f" ] || continue
  muertas=0
  for s in $(grep -oE 'kit-[a-z]+(-[a-z]+)*' "$f" | sort -u); do
    case " $SKILL_WHITELIST " in *" $s "*) continue;; esac
    [ -d "skills/$s" ] || { echo "      $f menciona la skill inexistente '$s'"; muertas=1; }
  done
  chk "$f no invoca skills inexistentes" $muertas
done

# Los scripts auxiliares deben ser ejecutables y pasar su propia prueba.
for f in scripts/*.sh; do
  [ -e "$f" ] || continue
  [ -x "$f" ]; chk "$f es ejecutable" $?
  if grep -q '^  autotest)' "$f"; then
    bash "$f" autotest >/dev/null 2>&1; chk "$f pasa su autotest" $?
  fi
done

for f in scripts/test_*.py; do
  [ -e "$f" ] || continue
  command -v python3 >/dev/null 2>&1 || { echo "INFO  sin python3: no se corre $f"; continue; }
  sal=$(python3 "$f" 2>&1); rc=$?
  chk "$f pasa" $rc; [ "$rc" -eq 0 ] || printf '%s\n' "$sal" | tail -20
done
# Todo script que un comando nombra tiene que llegar a la instalación (instalar.sh solo copiaba los .sh), y sin sus pruebas.
ts="$(mktemp -d)"; CLAUDE_DIR="$ts" KIT_GATE=n KIT_HOOKS=n bash instalar.sh </dev/null >/dev/null 2>&1; faltan=""
for s in $(grep -ohE '[a-z-]+\.(sh|py)' commands/*.md | sort -u); do
  if [ -f "scripts/$s" ] && [ ! -x "$ts/scripts/$s" ]; then faltan="$faltan $s"; fi
done
[ -z "$faltan" ] && [ -x "$ts/scripts/cierre.py" ] && [ -z "$(ls "$ts"/scripts/test_* 2>/dev/null)" ]
chk "la instalación trae los scripts que nombran los comandos, sin sus pruebas$faltan" $?
# …y con lo que se instala por omisión (sin ganchos activados) se puede cerrar un proyecto.
if command -v python3 >/dev/null 2>&1; then
  mkdir "$ts/p"; git -C "$ts/p" init -q
  printf '## Dónde vamos\nx\n\n## Siguiente paso\n- [ ] y\n\n## Cómo retomar\n- Correr: ls\n\n## Bloqueadores / esperas\n- Ninguno\n\nVault: sin cambios — es una prueba de instalación\n' |
    HOME="$ts" GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t python3 "$ts/scripts/cierre.py" terminar "$ts/p" --borrador - --repo "$ts/p" >/dev/null 2>&1
  [ "$(git -C "$ts/p" log --format=%s 2>/dev/null | grep -c '^Cierre ')" = 1 ]; chk "con la instalación por omisión, cierre.py terminar cierra un proyecto" $?
fi
rm -rf "$ts"

# El asistente de un comando (entorno/instalar.sh) trae su prueba sin red ni sudo.
if [ -f entorno/test-instalar.sh ]; then
  bash entorno/test-instalar.sh >/dev/null 2>&1; chk "entorno/test-instalar.sh pasa (asistente de un comando)" $?
fi

# Reinstalar converge: un hook ya registrado con parámetros viejos (timeout) se actualiza, conserva
# lo que el usuario le agregó (statusMessage) y no se duplica. Todo en un CLAUDE_DIR desechable.
if command -v python3 >/dev/null 2>&1; then
  ti="$(mktemp -d)"
  printf '%s' '{"hooks":{"PreToolUse":[{"matcher":"Bash","hooks":[{"type":"command","command":"$HOME/.claude/hooks/sello-push.sh","timeout":5,"statusMessage":"propio"}]},{"matcher":"Bash","hooks":[{"type":"command","command":"$HOME/.claude/hooks/anti-secretos.sh"}]}]}}' > "$ti/settings.json"
  CLAUDE_DIR="$ti" KIT_GATE=s KIT_HOOKS=s bash instalar.sh </dev/null >/dev/null 2>&1
  CLAUDE_DIR="$ti" KIT_GATE=s KIT_HOOKS=s bash instalar.sh </dev/null >/dev/null 2>&1
  python3 - "$ti/settings.json" <<'PYI'
import json, sys
s = json.load(open(sys.argv[1]))
h = [x for e in s["hooks"]["PreToolUse"] for x in e["hooks"] if x["command"].endswith("sello-push.sh")]
a = [x for e in s["hooks"]["PreToolUse"] for x in e["hooks"] if x["command"].endswith("anti-secretos.sh")]
sys.exit(0 if len(h) == 1 and h[0].get("timeout") == 10 and h[0].get("statusMessage") == "propio"
         and h[0].get("onFailure") == "block"
         and len(a) == 1 and a[0].get("onFailure") == "block" else 1)
PYI
  chk "instalar.sh actualiza un hook ya registrado (timeout), conserva lo propio y no duplica" $?
  # En otro perfil (CLAUDE_DIR) los hooks apuntan a los de ESE perfil: con onFailure: block, una ruta que no existe bloquea todo Bash.
  tp="$ti/otro perfil"; mkdir -p "$tp"; HOME="$ti/casa" CLAUDE_DIR="$tp" KIT_GATE=s KIT_HOOKS=s bash instalar.sh </dev/null >/dev/null 2>&1
  python3 - "$tp/settings.json" "$ti/casa" <<'PYP'
import json, os, subprocess, sys
h = [x["command"] for es in json.load(open(sys.argv[1]))["hooks"].values() for e in es for x in e["hooks"]]
malos = [c for c in h if subprocess.run(["bash", "-c", f"set -- {c}; test -f \"$1\""], env={**os.environ, "HOME": sys.argv[2]}).returncode]
sys.exit(0 if h and not malos else 1)
PYP
  chk "instalar.sh con otro CLAUDE_DIR registra hooks que existen" $?
  rm -rf "$ti"
fi

# Los hooks que traen prueba deben pasarla: hooks/test-<nombre>.sh prueba hooks/<nombre>.sh.
for t in hooks/test-*.sh; do
  [ -e "$t" ] || continue
  h="hooks/$(basename "$t" .sh | sed 's/^test-//').sh"
  [ -x "$h" ]; chk "$h es ejecutable" $?
  bash "$t" "$h" >/dev/null 2>&1; chk "$h pasa $t" $?
done

# Los scripts de una skill que traen prueba deben pasarla: skills/*/scripts/test_*.py.
for t in skills/*/scripts/test_*.py; do
  [ -e "$t" ] || continue
  command -v python3 >/dev/null 2>&1 || { echo "INFO  sin python3: no se corre $t"; continue; }
  if grep -q "uv run --with sympy" "$t" && command -v uv >/dev/null 2>&1; then
    # Primero se comprueba aparte que uv consiga sympy; así un fallo REAL de la prueba nunca pasa por «sin red» (sello).
    if ! uv run -q --with sympy python -c "import sympy" >/dev/null 2>&1; then
      # En CI (CI=true) no hay excusa: sin sympy el job debe salir en rojo, no en verde con un INFO (sello).
      if [ "${CI:-}" = "true" ]; then chk "$t: uv consigue sympy en CI" 1; continue; fi
      echo "INFO  $t: uv no pudo instalar sympy (¿sin red?); no se corrió (no cuenta como pasada)"; continue
    fi
    sal=$(uv run -q --with sympy python "$t" 2>&1); rc=$?   # kit-estudio: sus pruebas necesitan sympy
  elif grep -q "uv run --with sympy" "$t"; then
    echo "INFO  sin uv: $t necesita sympy y no se corrió (no cuenta como prueba pasada)"; continue
  else
    sal=$(python3 "$t" 2>&1); rc=$?
  fi
  case "$rc$sal" in 0*"SE SALTA"*) echo "INFO  $t se saltó: ${sal##*SE SALTA: }";; *) chk "$t pasa" $rc;; esac
done

# hooks.json (vía plugin) y settings-fragment.json (vía instalador) deben declarar
# los mismos hooks: con tres ya es fácil que uno gane una entrada y el otro no.
if command -v python3 >/dev/null 2>&1; then
  python3 - <<'PYH'
import json, os, sys
def hooks(p):
    d = json.load(open(p))
    return sorted((ev, e.get("matcher", ""), os.path.basename(h["command"].strip('"')))
                  for ev, es in d["hooks"].items() for e in es for h in e["hooks"])
sys.exit(0 if hooks("hooks/hooks.json") == hooks("hooks/settings-fragment.json") else 1)
PYH
  chk "hooks/hooks.json y hooks/settings-fragment.json declaran los mismos hooks" $?
fi

# Los hooks de seguridad fallan CERRADOS: en Claude Code un hook que no arranca, vence o sale con un código
# inesperado deja pasar la acción salvo `onFailure: "block"` (2.1.295; comprobado el 2026-10-19 con un hook que
# sale 1: sin la opción el comando corrió, con ella se bloqueó). pi ya bloquea en esos casos (adaptador-hooks).
if command -v python3 >/dev/null 2>&1; then
  python3 - <<'PYF'
import json, os, sys
CERRADOS = {"anti-secretos.sh", "sello-push.sh"}
ok = True
for p in ("hooks/hooks.json", "hooks/settings-fragment.json"):
    vistos = set()
    for ev, es in json.load(open(p))["hooks"].items():
        for e in es:
            for h in e["hooks"]:
                n = os.path.basename(h["command"].strip('"'))
                if n in CERRADOS:
                    vistos.add(n)
                    ok &= h.get("onFailure") == "block" and isinstance(h.get("timeout"), int)
    ok &= vistos == CERRADOS          # que falte en un manifiesto también es falla
sys.exit(0 if ok else 1)
PYF
  chk "los hooks de seguridad fallan cerrados (onFailure: block y timeout declarado)" $?
fi

# El manifiesto del plugin es lo que GitHub y /plugin muestran: se quedó en 1.15.0 durante siete
# versiones (hallado 2026-09-27). Su versión sigue al CHANGELOG y su descripción nombra cada
# subagente y comando del repo, para que añadir uno sin tocar el manifiesto salga en rojo.
if command -v python3 >/dev/null 2>&1; then
  python3 - <<'PYP'
import json, os, re, sys
ver = re.search(r"^## v(\d+\.\d+(?:\.\d+)?)", open("CHANGELOG.md").read(), re.M).group(1)
p = json.load(open(".claude-plugin/plugin.json"))
m = json.load(open(".claude-plugin/marketplace.json"))
v = p["version"]
ok = v == ver or v == ver + ".0"
for d, pre in (("agents", ""), ("commands", "/")):
    for f in os.listdir(d):
        if f.endswith(".md"):
            n = pre + f[:-3]
            ok = ok and n in p["description"] and n in m["plugins"][0]["description"]
sys.exit(0 if ok else 1)
PYP
  chk ".claude-plugin: versión = CHANGELOG y nombra todos los subagentes y comandos" $?
fi

# 4. Sin gritos: mayúsculas de énfasis prohibidas en contenido instalable
if grep -rnE '(CRITICAL|IMPORTANTE:|OBLIGATORIO:|NUNCA HAGAS|SIEMPRE DEBES)' nucleo/ skills/ agents/ 2>/dev/null | grep -v ':#'; then
  chk "sin énfasis gritado en nucleo/, skills/ y agents/" 1
else
  chk "sin énfasis gritado en nucleo/, skills/ y agents/" 0
fi

exit $fallas
