# CONTINUAR — kit-chema  ·  cierre 2027-01-02  ·  commit b892678 (rama cierre/2027-01-02)  ·  cierre limpio: sí
## Dónde vamos
v2.0.0 (2027-01-02), instalada en las dos máquinas del dueño: el repositorio dejó de llamarse `claude-kit-chema`, son 15 skills y se usa con cuatro familias de modelos. La línea base de entregables quedó igual que con la v1.38.0 en criterios (108 de 132) y con un caso más (11 de 14).

## Siguiente paso
- [ ] **La tabla del núcleo no nombra modelo de negocio, cálculo, estudio ni entregables,** y dos de ellas a veces no se cargan en pi (`evals-entregables/disparo_pi.py`). Terminado = se agregan las filas y sube en dos familias o más sin que baje otra.
- [ ] **kit-diseno, con uso real:** las seis reglas que se agregaron después del voto no pasaron por otro, y el celular no entró en la prueba. Terminado = diez encargos de verdad anotados en su memoria de gusto; si en menos de seis escoge una de las tres primeras propuestas, se revisa cómo propone.
- [ ] **kit-presentaciones con el mismo método:** tres opciones en imagen, memoria de lo que escogió y un programa que revise el PowerPoint. Nunca ha pasado por un voto. Terminado = 9 de 12 pares a ciegas, con la regla escrita antes, o se queda como está.
- [ ] **`entorno/instalar.sh` sin sudo:** si falta git, curl, python3, node o npm y no hay sudo, el «Arreglo» del semáforo solo dice volver a correr el instalador, y eso falla igual. Terminado = dice cómo conseguir el que falta sin ser administrador, con su prueba.
- [ ] **Que el sello guarde la salida completa cuando las pruebas fallan** (`scripts/sello-push.sh`: hoy enseña las últimas 40 líneas y la `FALLA` puede quedar antes); terminado = la próxima falla intermitente dice qué prueba fue y por qué.
- [ ] **Decidir si `cierre.py` se ataca una vez más.** La última ronda completa (la octava) todavía encontró 24 fallas; la novena, solo contra esos arreglos, diez y ninguna grave. Terminado = el dueño dice «basta» o se corre otra completa con dos familias a la vez (unos 25 min).
- [ ] **Usar la regla de atacar en un proyecto más** que publique, borre o corra solo, y anotar en `DECISIONES.md` si encontró algo que las pruebas no vieran (el segundo uso, control de pantalla por voz, 2026-12-29: 46 fallas en cinco rondas, con las pruebas en verde); terminado = se queda o se retira.
- [ ] **Decidir `/ambicioso` con uso real:** van dos de tres (2026-12-28 y 2026-12-31); terminado = se queda o se retira (se retira si no gana en ninguno).
- [ ] **2027-03-28 — revisar `cierre.py`:** contar en el CHANGELOG los arreglos que pidió y quién más encendió `kit-chema.subir`; terminado = se queda, o se recorta si pasó de tres arreglos.
- [ ] Afinar kit-estudio con uso real: tras cada guía o sesión Tutor, anotar en `skills/kit-estudio/referencias/tutor.md` qué ayudó; terminado = un PR con al menos un ajuste salido de una sesión real.

## Cómo retomar
- Abrir:    la cola de `DECISIONES.md` y `docs/pruebas/kit-diseno-2027-01-01.md`
- Correr:   `python3 ~/.claude/scripts/cierre.py estado` → qué está en GitHub y qué no
- Verificar arranque: `bash verificar.sh` → código 0 sin líneas `FALLA` (unos 4 min; incluye `skills/kit-estudio/scripts/test_verificar_pasos.py` vía `uv --with sympy`)

## Bloqueadores / esperas
- El dueño: PR en borrador 132 (Node roto y fish) y 91 (kit-insumos): fusionar o cerrar (desde 2026-12-25).

## Última decisión relevante
- 2027-01-01  El repositorio pasa de `claude-kit-chema` a `kit-chema`  → DECISIONES.md
- 2027-01-01  Una skill que escribe documentos no le gana a pedirlo sin ella: queda solo el revisor  → `docs/pruebas/kit-documentacion-2027-01-01.md`
- 2026-12-28  `/cierre` comprueba siempre y sube solo con permiso; atacar antes entra en prueba  → DECISIONES.md

Vault: actualizado `proyectos/kit-chema/kit-chema.md`

---
## Detalle vivo
- `cierre.py`: un repositorio compartido pide `git config kit-chema.respaldo true` **en cada máquina**; la configuración local de git no viaja con el clon.
- `cierre.py` no ve claves dentro de lo comprimido, y no sube archivos sin commit, stash ni etiquetas. La lista completa está en «Límites conocidos» de la spec.
- Para fusionar: `gh api -X PUT repos/chemaw8/kit-chema/pulls/<n>/merge -f merge_method=merge`, con los dos checks en verde; `gh pr merge` puede cerrar el PR sin fusionarlo.
- Al agregar una skill se cambia el conteo en `README.md`, `plugin.json` y `marketplace.json`, y se revisa si ya toca versión nueva: se juntaron 30 cambios con la 1.38 puesta.
