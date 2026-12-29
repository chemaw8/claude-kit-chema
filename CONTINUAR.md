# CONTINUAR — claude-kit-chema  ·  cierre 2026-12-29  ·  commit 41b1519 (rama cierre/octava-ronda)  ·  cierre limpio: sí
## Dónde vamos
v1.38.0 más `/cierre` con programa (#138) y «atacar antes de la primera corrida real» en prueba (#139), en `main` e instalados en laptop y escritorio.

## Siguiente paso
- [ ] **Decidir si `cierre.py` se ataca una vez más.** La última ronda completa (la octava) todavía encontró 24 fallas; la novena, solo contra esos arreglos, diez y ninguna grave.
      Terminado = el dueño dice «basta» o se corre otra completa con dos familias a la vez (unos 25 min).
- [ ] **Usar la regla de atacar en dos proyectos más** que publiquen, borren o corran solos, y anotar en `DECISIONES.md` si encontró algo que las pruebas no vieran; terminado =
      se queda o se retira (se retira si no encuentra nada en ninguno).
- [ ] **Decidir `/ambicioso` con uso real:** va uno de tres (2026-12-28); terminado = se queda o se retira (se retira si no gana en ninguno).
- [ ] **2027-03-28 — revisar `cierre.py`:** contar en el CHANGELOG los arreglos que pidió y quién más encendió `kit-chema.subir`; terminado = se queda, o se recorta si pasó de
      tres arreglos.
- [ ] Afinar kit-estudio con uso real: tras cada guía o sesión Tutor, anotar en `skills/kit-estudio/referencias/tutor.md` qué ayudó; terminado = un PR con al menos un ajuste salido de una sesión real.

## Cómo retomar
- Abrir:    `specs/002-cierre-comprobado/spec.md` y la cola de `DECISIONES.md`
- Correr:   `python3 ~/.claude/scripts/cierre.py estado` → qué está en GitHub y qué no
- Verificar arranque: `bash verificar.sh` → código 0 sin líneas `FALLA` (unos 4 min; incluye `skills/kit-estudio/scripts/test_verificar_pasos.py` vía `uv --with sympy`)

## Bloqueadores / esperas
- El dueño: PR en borrador 132 (Node roto y fish) y 91 (kit-insumos): fusionar o cerrar (desde 2026-12-25).

## Última decisión relevante
- 2026-12-28  `/cierre` comprueba siempre y sube solo con permiso; atacar antes entra en prueba  → DECISIONES.md

Vault: actualizado `temas/Revisión cruzada entre familias de modelos — qué encuentra y cuánto cuesta.md`

---
## Detalle vivo
- `cierre.py`: un repositorio compartido pide `git config kit-chema.respaldo true` **en cada máquina**; la configuración local de git no viaja con el clon.
- `cierre.py` no ve claves dentro de lo comprimido, y no sube archivos sin commit, stash ni etiquetas. La lista completa está en «Límites conocidos» de la spec.
- Los informes de ataque no se guardan en el repo: lo que encontraron está en las pruebas. El de la tercera ronda se perdió a medias.
- El backstop da por cerrada una sesión si vio la orden `cierre.py terminar`, aunque haya salido con código 2 (aviso del sello de #138).
- Medir skills y comandos desde pi exige pi-anthropic-auth 3.9.0: con la 3.0.1 los modelos Claude corrían en esfuerzo bajo (pi-harness, 2026-12-25).
- Disparo real 2026-12-01: 154/165 sin regresiones (estado en evals-entregables). Línea base de entregables 10/14.
- `test_economia.py` (LibreOffice) falló intermitente 3 veces el 2026-11-26; ahora perfil propio y diagnóstico. Si vuelve, guardar su salida.
- La copia `skills/kit-calculo/scripts/revisar_igualdades.py` se corrige en la canónica (pi-harness `extensiones/auditar/aritmetica.py`) y se copia; la cabecera lleva el commit de origen.
- Specs nuevas en `specs/NNN-nombre/`, no en `docs/superpowers/`.
- `main` está protegida: este cierre entra por PR.
