# CONTINUAR — claude-kit-chema  ·  cierre 2026-12-25  ·  commit 6238072 (rama cierre/2026-12-25)  ·  cierre limpio: sí
> Estado vivo de sesión. Los hechos estables (repo, remoto, stack) viven en
> CLAUDE.md, no aquí.

## Dónde vamos
v1.38.0 más `/ambicioso` como borrador en `main` (PR 135, council de tres familias), instalado en laptop y escritorio.

## Siguiente paso
- [ ] **Decidir `/ambicioso` con uso real:** usarlo en tres problemas abiertos o estancados y anotar en `DECISIONES.md` si ganó al pedido normal; terminado =
      se queda o se retira (se retira si no gana en ninguno).
- [ ] **Hook anti-secretos (PR con council):** fuera de un repo, si la orden trae «git», «commit» e «init» en cualquier parte, hace `grep -r` de toda la
      carpeta y desde `~` se pasa del plazo. Exigir que `init` sea de verdad un subcomando de git. Volvió a bloquear trabajo legítimo el 2026-12-23 y el 25.
- [ ] Afinar kit-estudio con uso real: tras cada guía o sesión Tutor, anotar en `skills/kit-estudio/referencias/tutor.md` qué ayudó; terminado = un PR con al menos un ajuste salido de una sesión real.

## Cómo retomar
- Abrir:    `commands/ambicioso.md` y la cola de `DECISIONES.md`
- Correr:   `bash verificar.sh`
- Verificar arranque: `bash verificar.sh` → código 0 sin líneas `FALLA` (incluye `skills/kit-estudio/scripts/test_verificar_pasos.py` vía `uv --with sympy`)

## Bloqueadores / esperas
- El dueño: PR en borrador 133 (`/cierre` dice qué quedó sin subir), 132 (Node roto y fish) y 91 (kit-insumos): fusionar o cerrar.

## Última decisión relevante
- 2026-12-25  `/ambicioso` entra como borrador, solo a mano  → DECISIONES.md

Vault: actualizado `proyectos/claude-kit-chema/claude-kit-chema.md`

---
## Detalle vivo
- Medir skills y comandos desde pi exige pi-anthropic-auth 3.9.0: con la 3.0.1 los modelos Claude corrían en esfuerzo bajo (pi-harness, 2026-12-25).
- Disparo real 2026-12-01: 154/165 sin regresiones (estado en evals-entregables). Línea base de entregables 10/14.
- `test_economia.py` (LibreOffice) falló intermitente 3 veces el 2026-11-26; ahora perfil propio y diagnóstico. Si vuelve, guardar su salida.
- La copia `skills/kit-calculo/scripts/revisar_igualdades.py` se corrige en la canónica (pi-harness `extensiones/auditar/aritmetica.py`) y se copia; la cabecera lleva el commit de origen.
- Specs nuevas en `specs/NNN-nombre/`, no en `docs/superpowers/`.
- `main` está protegida: este cierre entra por PR.
