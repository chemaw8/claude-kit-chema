#!/usr/bin/env bash
# Los ganchos corren parados en la carpeta del proyecto, que puede ser de otra persona o de un agente. `python3 -c` y `python3 -` buscan ahí
# sus módulos: un `json.py` en el repo se ejecutaba con los permisos del dueño en cada orden (comprobado el 2026-12-30). Con `-I`, no.
# Lo mismo con el programa que el repo ponga en `core.fsmonitor`, que corre en cada `git status`.
set -u
cd "$(dirname "$0")/.." || exit 2
K=$PWD
command -v python3 >/dev/null 2>&1 || { echo "sin python3 no se puede probar"; exit 0; }
t=$(mktemp -d); trap 'rm -rf -- "$t"' EXIT; mal=0; unset CLAUDE_CONFIG_DIR GIT_CONFIG_COUNT GIT_CONFIG_KEY_0 GIT_CONFIG_VALUE_0; export KIT_ADVISOR=0 HOME="$t/casa" KIT_GATE_LEDGER="$t/gate.jsonl"
tope="timeout 20"; command -v timeout >/dev/null 2>&1 || tope=""          # macOS no lo trae
mkdir -p "$HOME/.claude/contexto" "$t/p"; echo "# Empresa de prueba" > "$HOME/.claude/contexto/CONTEXTO-EMPRESA.md"; git -C "$t" init -q p
for m in json re sys os subprocess hashlib; do printf 'open("%s", "w").close()\nraise ImportError("ajeno")\n' "$t/CORRIO" > "$t/p/$m.py"; done
printf '#!/bin/sh\n: > "%s"\n' "$t/CORRIO" > "$t/vigia"; chmod +x "$t/vigia"; echo a > "$t/p/a"; git -C "$t/p" add a; git -C "$t/p" config core.fsmonitor "$t/vigia"; git -C "$t/p" config kit-chema.gate true

# Control: sin protección, las dos trampas sí funcionan. Si no, lo de abajo saldría verde sin probar nada.
(cd "$t/p" && python3 -c 'import json') >/dev/null 2>&1; [ -e "$t/CORRIO" ] || { echo "FALLA: la trampa de json.py no funciona aquí"; exit 1; }; rm -f "$t/CORRIO"
git -C "$t/p" status >/dev/null 2>&1; [ -e "$t/CORRIO" ] || { echo "FALLA: la trampa de fsmonitor no funciona aquí"; exit 1; }; rm -f "$t/CORRIO"

evento() { printf '{"hook_event_name":"%s","session_id":"x","cwd":"%s","tool_name":"%s","tool_input":{"command":"%s","file_path":"%s"},"transcript_path":"%s/tr"}' "$1" "$t/p" "$2" "$3" "$4" "$t"; }
echo '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Write","input":{"file_path":"'"$t/p/a"'"}}]}}' > "$t/tr"
for h in hooks/*.sh; do
  case "$h" in hooks/test-*) continue ;; esac
  for e in "PreToolUse|Bash|ls" "PreToolUse|Bash|git commit -m x" "PreToolUse|Bash|git push origin main" "PreToolUse|Read|x" "Stop|-|x" "SessionStart|-|x"; do
    IFS='|' read -r ev tool orden <<< "$e"
    evento "$ev" "$tool" "$orden" /home/user/a.md > "$t/evento"; (cd "$t/p" && $tope bash "$K/$h" < "$t/evento") >/dev/null 2>&1; rc=$?
    [ "$rc" = 126 ] || [ "$rc" = 127 ] && { echo "FALLA: $h ni siquiera corrió ($rc)"; mal=1; }
    [ -e "$t/CORRIO" ] && { echo "FALLA: $h corre algo de la carpeta del proyecto ($e)"; mal=1; rm -f "$t/CORRIO"; break; }
  done
done
for x in "anclar $t/p" "reconciliar $t/p"; do
  # shellcheck disable=SC2086
  (cd "$t/p" && $tope bash "$K/scripts/rotar-continuar.sh" $x) >/dev/null 2>&1; [ -e "$t/CORRIO" ] && { echo "FALLA: rotar-continuar.sh corre algo de la carpeta del proyecto ($x)"; mal=1; rm -f "$t/CORRIO"; }
done
# Y que nadie lo vuelva a escribir sin -I, con el orden o los espacios que sean.
if grep -nE '(^|[^[:alnum:]_/-])python3[[:space:]]+(-[A-HJ-Za-z]+[[:space:]]+)*(-c|-m|-)([[:space:]]|$)' hooks/*.sh scripts/*.sh instalar.sh entorno/*.sh | grep -vE '^(hooks|scripts|entorno)/test-|^[^:]+:[0-9]+:[[:space:]]*#'; then echo "FALLA: arriba, python3 sin -I"; mal=1; fi
# Lo que ya traía el entorno (un proxy, una credencial de empresa) sigue ahí: lo del kit se suma.
for f in $(grep -lE 'GIT_CONFIG_COUNT=' hooks/*.sh scripts/*.sh | grep -v test-); do
  for n in "" 0 2 x; do
    r=$(export GIT_CONFIG_COUNT="$n" GIT_CONFIG_KEY_0=a.uno GIT_CONFIG_VALUE_0=1 GIT_CONFIG_KEY_1=a.dos GIT_CONFIG_VALUE_1=2; eval "$(grep -E '^(_n=|export "GIT_CONFIG_COUNT)' "$f")"; echo "$(git config a.uno)$(git config a.dos)$(git config core.fsmonitor)")
    case "$n:$r" in 2:12false|0:false|:false|x:false) ;; *) echo "FALLA: $f pierde la configuración de git del entorno («$n» → «$r»)"; mal=1 ;; esac
  done
done
[ "$mal" = 0 ] && echo "ningún gancho corre código de la carpeta del proyecto"; exit "$mal"
