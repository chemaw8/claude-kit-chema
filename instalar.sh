#!/usr/bin/env bash
# Instalador del Kit Chema. No destructivo: nunca pisa contenido ajeno.
set -euo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIR="${CLAUDE_DIR:-$HOME/.claude}"
INI="<!-- kit-chema:inicio -->"
FIN="<!-- kit-chema:fin -->"
VER=$(grep -m1 -oE '## v[0-9]+\.[0-9]+(\.[0-9]+)?' "$KIT/CHANGELOG.md" | cut -d' ' -f2)

mkdir -p "$DIR" "$DIR/skills" "$DIR/contexto" "$DIR/hooks" "$DIR/agents" \
         "$DIR/commands" "$DIR/scripts"

# 1. Núcleo dentro de marcadores
bloque=$(printf '%s\n<!-- Kit Chema %s — no editar dentro de los marcadores; se actualiza con instalar.sh -->\n%s\n%s' "$INI" "$VER" "$(cat "$KIT/nucleo/CLAUDE.md")" "$FIN")
destino="$DIR/CLAUDE.md"
if [ ! -f "$destino" ]; then
  printf '%s\n' "$bloque" > "$destino"
  echo "núcleo: instalado (nuevo $destino)"
else
  ini_n=$(grep -nxF "$INI" "$destino" | cut -d: -f1 || true)
  fin_n=$(grep -nxF "$FIN" "$destino" | cut -d: -f1 || true)
  if [ -z "$ini_n" ]; then ini_count=0
  elif [[ "$ini_n" == *$'\n'* ]]; then ini_count=2
  else ini_count=1
  fi
  if [ -z "$fin_n" ]; then fin_count=0
  elif [[ "$fin_n" == *$'\n'* ]]; then fin_count=2
  else fin_count=1
  fi

  if [ "$ini_count" -eq 0 ] && [ "$fin_count" -eq 0 ]; then
    # Sin marcadores (o solo como subcadena dentro de otra línea): se añade al final.
    printf '\n%s\n' "$bloque" >> "$destino"
    echo "núcleo: añadido al final de tu CLAUDE.md existente (no se tocó tu contenido)"
  elif [ "$ini_count" -eq 1 ] && [ "$fin_count" -eq 1 ] && [ "$fin_n" -gt "$ini_n" ]; then
    cp "$destino" "$destino.pre-kit-chema.bak"
    { head -n $((ini_n-1)) "$destino"; printf '%s\n' "$bloque"; tail -n +$((fin_n+1)) "$destino"; } > "$destino.tmp" && mv "$destino.tmp" "$destino"
    echo "núcleo: sección kit-chema actualizada a $VER"
    echo "núcleo: respaldo del archivo anterior guardado en $destino.pre-kit-chema.bak"
  else
    echo "núcleo: ERROR — los marcadores de Kit Chema en $destino están mal formados." >&2
    echo "Se esperaba encontrar, cada uno en su propia línea completa y exactamente una vez," >&2
    echo "primero '$INI' y más abajo '$FIN'." >&2
    echo "No se ha modificado ningún archivo. Corrige a mano los marcadores en $destino" >&2
    echo "(añade el que falte, elimina duplicados, o pon '$INI' antes de '$FIN') y vuelve a ejecutar instalar.sh." >&2
    exit 1
  fi
fi

# 2. Skills (solo las del kit; sobrescribe únicamente kit-*)
for d in "$KIT"/skills/kit-*/; do
  nombre=$(basename "$d")
  rm -rf "$DIR/skills/$nombre"
  cp -r "$d" "$DIR/skills/$nombre"
  echo "skill: $nombre"
done

# 2b. Subagentes del kit (sobrescribe solo los del kit, por nombre)
for a in "$KIT"/agents/*.md; do
  [ -f "$a" ] || continue
  nombre=$(basename "$a")
  cp "$a" "$DIR/agents/$nombre"
  echo "agente: ${nombre%.md}"
done

# 2c. Comandos del kit (sobrescribe solo los del kit, por nombre)
for c in "$KIT"/commands/*.md; do
  [ -f "$c" ] || continue
  nombre=$(basename "$c")
  cp "$c" "$DIR/commands/$nombre"
  echo "comando: /${nombre%.md}"
done

# 2d. Scripts auxiliares que los comandos invocan
for s in "$KIT"/scripts/*.sh "$KIT"/scripts/*.py; do
  case "$s" in */test_*) continue ;; esac      # las pruebas se quedan en el repo
  [ -f "$s" ] || continue
  nombre=$(basename "$s")
  cp "$s" "$DIR/scripts/$nombre" && chmod +x "$DIR/scripts/$nombre"
  echo "script: $nombre"
done

# 3. Contexto: cada plantilla solo si no existe (son del usuario). Copia intacta
# aparte, del kit, para que /init-contexto pueda reponer una sin plugin.
mkdir -p "$DIR/plantillas-kit/contexto"
rm -f "$DIR/plantillas-kit/contexto/"*.md   # espejo: una plantilla retirada del kit no se repone
cp "$KIT"/contexto/*.md "$DIR/plantillas-kit/contexto/"
for plantilla in "$KIT"/contexto/*.md; do
  nombre=$(basename "$plantilla")
  if [ ! -f "$DIR/contexto/$nombre" ]; then
    cp "$plantilla" "$DIR/contexto/"
    echo "contexto: plantilla $nombre instalada — edítala con tus datos"
  else
    echo "contexto: $nombre ya existe, no se toca"
  fi
done

# 4. Hooks. Fusiona en $DIR/settings.json solo los eventos indicados del
# fragmento, sin pisar hooks que ya tengas y sin duplicar si ya están.
fusionar_hooks() { # fusionar_hooks <evento> [evento...]
  python3 -I - "$DIR/settings.json" "$KIT/hooks/settings-fragment.json" "$@" <<'PY'
import json, sys, os, shlex
destino, fragmento = sys.argv[1], sys.argv[2]
solo = set(sys.argv[3:])  # eventos a fusionar; si va vacío, se fusionan todos
solo_cmd = os.environ.get("SOLO_CMD", "")  # si se define, solo entradas cuyo comando lo contenga
s = json.load(open(destino)) if os.path.exists(destino) else {}
f = json.load(open(fragmento))
# Los hooks se copian a ESTE perfil. El fragmento dice «$HOME/.claude»: en otro CLAUDE_DIR se registra su ruta, porque
# con onFailure: block una que no existe deja sin Bash.
perfil = os.path.dirname(os.path.abspath(destino))
if os.path.realpath(perfil) != os.path.realpath(os.path.expanduser("~/.claude")):
    propios = {h["command"] for es in f["hooks"].values() for e in es for h in e.get("hooks", [])}
    for hs in (f["hooks"], s.get("hooks") or {}):
        for h in (h for es in hs.values() for e in es for h in e.get("hooks", []) if h.get("command") in propios):
            h["command"] = h["command"].replace("$HOME/.claude", shlex.quote(perfil), 1)
hooks = s.setdefault("hooks", {})
for evento, entradas in f["hooks"].items():
    if solo and evento not in solo:
        continue
    actuales = hooks.setdefault(evento, [])
    # Identidad del hook = el conjunto de comandos que corre, NO el dict completo:
    # si una entrada ya instalada gana un statusMessage, comparar el dict entero la
    # vería "distinta" y la re-agregaría, duplicando el hook en cada reinstalación.
    def cmds(entry):
        return tuple(sorted(h.get("command", "") for h in entry.get("hooks", [])))
    presentes = {cmds(x) for x in actuales}
    for e in entradas:
        if solo_cmd and not any(solo_cmd in c for c in cmds(e)):
            continue
        if cmds(e) in presentes:
            # Ya registrado: se actualizan los campos que el kit administra (matcher, timeout, type)
            # y se conserva lo que el usuario le agregó (statusMessage u otros); si no, un cambio
            # del fragmento (timeout 5 → 10) nunca llega a una instalación existente.
            x = next(a for a in actuales if cmds(a) == cmds(e))
            if "matcher" in e: x["matcher"] = e["matcher"]
            for h in e.get("hooks", []):
                for xh in x.get("hooks", []):
                    if xh.get("command") == h.get("command"): xh.update(h)
            continue
        actuales.append(e); presentes.add(cmds(e))
json.dump(s, open(destino, "w"), indent=2, ensure_ascii=False)
PY
}

# 4z. Espacio para la lista de skills. Claude Code reserva el 1 % de la ventana para los nombres y descriptions
# de todas las skills (skillListingBudgetFraction, 0.01); si no caben, a las de menor prioridad les quita la
# description y el agente ya no sabe cuándo usarlas (2026-11-24: 26-35 skills sin description; kit-entregables cargó
# 9/15 en el disparo real, 13/15 con 0.02). Se sube a 0.02 solo si no hay valor o es menor; KIT_LISTA=n lo omite.
if [ "${KIT_LISTA:-s}" != "n" ] && command -v python3 >/dev/null 2>&1; then
  python3 -I - "$DIR/settings.json" <<'PY'
import json, os, sys
p = sys.argv[1]
s = json.load(open(p)) if os.path.exists(p) else {}
v = s.get("skillListingBudgetFraction")
try:   # un número guardado como texto («"0.05"») cuenta por su valor; un booleano no es fracción (sello)
    n = None if isinstance(v, bool) else float(v)
except (TypeError, ValueError):
    n = None
if n is None or n < 0.02:
    s["skillListingBudgetFraction"] = 0.02
    json.dump(s, open(p, "w"), indent=2, ensure_ascii=False)
    print("lista de skills: skillListingBudgetFraction = 0.02 (antes " + ("sin valor" if v is None else str(v)) + ")")
else:
    print(f"lista de skills: skillListingBudgetFraction ya vale {v}, no se toca")
PY
fi

# 4a. Hook de contexto (SessionStart): por defecto. Es de bajo riesgo (solo
# inyecta texto al arrancar) y alto valor (Claude arranca con tu contexto).
if command -v python3 >/dev/null 2>&1; then
  cp "$KIT/hooks/kit-chema-contexto.sh" "$DIR/hooks/" && chmod +x "$DIR/hooks/kit-chema-contexto.sh"
  fusionar_hooks SessionStart
  echo "hook contexto: instalado (SessionStart autocarga tu contexto al abrir sesión)"
else
  echo "hook contexto: omitido — necesita python3 para fusionar settings.json y no se encontró en este sistema."
  echo "hook contexto: instala python3 y vuelve a correr ./instalar.sh para activarlo."
fi

# 4a-bis. Hook rutas-fantasma (PreToolUse Read|Write|Edit): por defecto. Solo
# bloquea rutas a prefijos que no existen en esta máquina (típicas del sandbox de
# claude.ai: /home/user, /mnt/user-data, /repo) y el Read de "/", así que no puede
# estorbar una lectura legítima. Evidencia y diseño en CHANGELOG v1.18. Se omite
# con KIT_RUTAS_FANTASMA=n (después de quitar su entrada de settings.json, si ya
# estaba: el instalador no borra hooks).
if [ "${KIT_RUTAS_FANTASMA:-}" = "n" ]; then
  echo "hook rutas-fantasma: omitido por KIT_RUTAS_FANTASMA=n"
elif command -v python3 >/dev/null 2>&1; then
  cp "$KIT/hooks/rutas-fantasma.sh" "$DIR/hooks/" && chmod +x "$DIR/hooks/rutas-fantasma.sh"
  SOLO_CMD=rutas-fantasma fusionar_hooks PreToolUse
  echo "hook rutas-fantasma: instalado (bloquea lecturas a rutas de otro entorno que aquí no existen)"
else
  echo "hook rutas-fantasma: omitido — necesita python3 para fusionar settings.json y no se encontró en este sistema."
fi

# 4a-ter. Hook backstop-cierre (Stop): opt-in (KIT_BACKSTOP=s). Si la sesión hizo
# trabajo real en el proyecto y su CONTINUAR.md quedó rancio sin actualizarse,
# bloquea el fin de turno una vez para que Claude decida cerrar. Fail-open. Pasa a
# "por defecto" cuando dos reportes semanales muestren menos rancios sin falsos
# positivos (council v1.19).
if [ "${KIT_BACKSTOP:-}" != "s" ]; then
  echo "hook backstop-cierre: omitido (KIT_BACKSTOP=s ./instalar.sh para activarlo)"
elif command -v python3 >/dev/null 2>&1; then
  cp "$KIT/hooks/backstop-cierre.sh" "$DIR/hooks/" && chmod +x "$DIR/hooks/backstop-cierre.sh"
  SOLO_CMD=backstop-cierre fusionar_hooks Stop
  echo "hook backstop-cierre: activado (el fin de turno no pasa ciego con trabajo sin cerrar)"
else
  echo "hook backstop-cierre: omitido — necesita python3 para fusionar settings.json y no se encontró en este sistema."
fi

# 4a-quater. Hook sello-push (PreToolUse Bash): opt-in (KIT_GATE=s) — gate de push local.
# En repos con `git config kit-chema.gate true`, un `git push` desde Claude Code solo pasa
# si el commit tiene sello de revisión (`scripts/sello-push.sh revisar`: pruebas → revisor
# con otro modelo → veredicto calculado). Dos llaves: esta (máquina) y el git config (repo);
# sin la segunda el hook es inerte. Fail-open ante error propio; si no arranca o vence, bloquea
# (onFailure). Una instalación previa lo recibe al reinstalar con KIT_GATE=s. Piloto: spec 002 de
# claude-entorno; pasa a por defecto solo con dos reportes semanales y council de 5.
if [ "${KIT_GATE:-}" != "s" ]; then
  echo "hook sello-push: omitido (KIT_GATE=s ./instalar.sh para activarlo; luego 'sello-push.sh activar' en cada repo)"
elif command -v python3 >/dev/null 2>&1; then
  cp "$KIT/hooks/sello-push.sh" "$DIR/hooks/" && chmod +x "$DIR/hooks/sello-push.sh"
  SOLO_CMD=sello-push fusionar_hooks PreToolUse
  echo "hook sello-push: activado (git push exige sello de revisión en los repos con kit-chema.gate=true)"
else
  echo "hook sello-push: omitido — necesita python3 para fusionar settings.json y no se encontró en este sistema."
fi

# 4b. Hook anti-secretos (PreToolUse): opt-in, sigue preguntando.
resp="${KIT_HOOKS:-}"
if [ -z "$resp" ] && [ -t 0 ]; then
  read -r -p "¿Instalar hook anti-secretos (bloquea commits con credenciales)? [s/N] " resp || true
fi
activar_hooks=0
case "$resp" in
  [sS]) activar_hooks=1 ;;
esac

# Se copia aunque no se active: /cierre le pregunta antes de guardar o subir, y sin él no podría cerrar.
cp "$KIT/hooks/anti-secretos.sh" "$DIR/hooks/" && chmod +x "$DIR/hooks/anti-secretos.sh"
if [ "$activar_hooks" -eq 1 ] && ! command -v python3 >/dev/null 2>&1; then
  echo "hook anti-secretos: omitido — necesita python3 para fusionar settings.json y no se encontró en este sistema."
  echo "hook anti-secretos: instala python3 y vuelve a correr KIT_HOOKS=s ./instalar.sh para activarlo."
elif [ "$activar_hooks" -eq 1 ]; then
  SOLO_CMD=anti-secretos fusionar_hooks PreToolUse
  echo "hook anti-secretos: activado"
else
  echo "hook anti-secretos: copiado sin activar (KIT_HOOKS=s ./instalar.sh para que revise cada commit)"
fi

echo
echo "Kit Chema $VER instalado en $DIR. Verifica: abre una conversación nueva y pide un deck — Claude debe preguntar audiencia y objetivo."
