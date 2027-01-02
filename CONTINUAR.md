# CONTINUAR — kit-chema  ·  cierre 2027-01-01  ·  commit edf01d8 (rama main)  ·  cierre limpio: sí
## Dónde vamos
v2.0.0 (2027-01-02): el repositorio dejó de llamarse `claude-kit-chema`, son 15 skills y se usa con cuatro familias de modelos. Junta 30 cambios, entre ellos kit-diseno (#151), kit-documentacion (#152), entregas a la primera (#150) e instalar sin permisos de administrador (#146).

## Siguiente paso
- [ ] **Medir la línea base con la v2.0.0** (`evals-entregables`): la última es del 2026-12-18 con la v1.38.0. Terminado = `estado/ultima-corrida.json` dice v2.0.0.
- [ ] **La tabla del núcleo no nombra modelo de negocio, cálculo, estudio ni entregables,** y dos de ellas a veces no se cargan en pi (`evals-entregables/disparo_pi.py`). Terminado = se agregan las filas y sube sin que baje otra.
- [ ] **kit-diseno, con uso real:** las seis reglas que se agregaron después del voto no pasaron por otro, y el celular no entró en la prueba. Terminado = diez encargos de verdad anotados en su memoria de gusto; si en menos de seis escoge una de las tres primeras propuestas, se revisa cómo propone.
- [ ] **`entorno/instalar.sh` sin sudo:** si falta git, curl, python3, node o npm y no hay sudo, el «Arreglo» del semáforo solo dice volver a correr el instalador, y eso falla igual. Terminado = dice cómo conseguir el que falta sin ser administrador, con su prueba.
- [ ] **Que el sello guarde la salida completa cuando las pruebas fallan** (`scripts/sello-push.sh`: hoy enseña las últimas 40 líneas y la `FALLA` puede quedar antes); terminado = la próxima
      falla intermitente dice qué prueba fue y por qué.
- [ ] **Decidir si `cierre.py` se ataca una vez más.** La última ronda completa (la octava) todavía encontró 24 fallas; la novena, solo contra esos arreglos, diez y ninguna grave.
      Terminado = el dueño dice «basta» o se corre otra completa con dos familias a la vez (unos 25 min).
- [ ] **Usar la regla de atacar en un proyecto más** que publique, borre o corra solo, y anotar en `DECISIONES.md` si encontró algo que las pruebas no vieran (el segundo uso, control de pantalla
      por voz, 2026-12-29: 46 fallas en cinco rondas, con las pruebas en verde); terminado =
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
- 2027-01-01  Una skill que escribe documentos no le gana a pedirlo sin ella: queda solo el revisor  → `docs/pruebas/kit-documentacion-2027-01-01.md`
- 2026-12-29  Con `AGENTS.md` de por medio la ficha va dentro de él y `CLAUDE.md` lo importa  → DECISIONES.md
- 2026-12-28  `/cierre` comprueba siempre y sube solo con permiso; atacar antes entra en prueba  → DECISIONES.md

Vault: actualizado `proyectos/kit-chema/kit-chema.md`

---
## Detalle vivo
- `cierre.py`: un repositorio compartido pide `git config kit-chema.respaldo true` **en cada máquina**; la configuración local de git no viaja con el clon.
- `cierre.py` no ve claves dentro de lo comprimido, y no sube archivos sin commit, stash ni etiquetas. La lista completa está en «Límites conocidos» de la spec.
- Los informes de ataque no se guardan en el repo: lo que encontraron está en las pruebas. El de la tercera ronda se perdió a medias.
- El backstop da por cerrada una sesión si vio la orden `cierre.py terminar`, aunque haya salido con código 2 (aviso del sello de #138).
- Medir skills y comandos desde pi exige pi-anthropic-auth 3.9.0: con la 3.0.1 los modelos Claude corrían en esfuerzo bajo (pi-harness, 2026-12-25).
- Disparo real 2026-12-01: 154/165 sin regresiones (estado en evals-entregables). Línea base de entregables 10/14.
- `test_economia.py` (LibreOffice) falló intermitente 3 veces el 2026-11-26; ahora perfil propio y diagnóstico. Si vuelve, guardar su salida.
- **Una falla intermitente de `verificar.sh` sin identificar:** dos veces el 2026-12-29, la segunda dentro del sello; no volvió en 24 corridas (sola, saturada, tres a la vez, sin red, en copia aparte). La
  segunda no fue `test_economia.py` ni ninguna de las que corren después de `hooks/test-anti-secretos.sh`.
- La copia `skills/kit-calculo/scripts/revisar_igualdades.py` se corrige en la canónica (pi-harness `extensiones/auditar/aritmetica.py`) y se copia; la cabecera lleva el commit de origen.
- Specs nuevas en `specs/NNN-nombre/`, no en `docs/superpowers/`.
- El efecto de #142 en los entregables no se ha medido.
- `main` está protegida: este cierre entra por PR.
