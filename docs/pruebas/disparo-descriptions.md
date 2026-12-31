# Prueba de disparo de descriptions — 2026-07-09

Método: 21 peticiones naturales en español (3 por dominio), redactadas como las
diría un colega no técnico y sin nombrar la skill. Cada petición fue juzgada por
un agente Sonnet de contexto fresco que solo vio los 7 pares nombre+description
y eligió qué skill cargaría (o "ninguna").

Resultado: 20/21 aciertos — criterio del spec: >= 19/21 y cero
confusiones entre dominios vecinos (datos vs finanzas vs research). Cumplido.

| # | Petición | Esperada | Obtenida | OK |
|---|---|---|---|---|
| 1 | Necesito mostrarle a los de Ordenaris cómo vamos con el proyecto del trimestre | kit-presentaciones | kit-presentaciones | sí |
| 2 | Ayúdame a armar unas láminas para la junta del viernes con el cliente | kit-presentaciones | kit-presentaciones | sí |
| 3 | Tengo que presentar los resultados del año a dirección, ¿me ayudas? | kit-presentaciones | kit-presentaciones | sí |
| 4 | Aquí está el Excel de ventas de las tiendas, dime qué está pasando | kit-analisis-datos | kit-analisis-datos | sí |
| 5 | ¿Por qué bajaron las ventas en junio? Te paso el CSV | kit-analisis-datos | kit-analisis-datos | sí |
| 6 | Hazme un dashboard con las métricas de este archivo | kit-analisis-datos | kit-analisis-datos | sí |
| 7 | Investiga qué sistemas de punto de venta usan las cadenas de retail en México | kit-research | kit-research | sí |
| 8 | ¿Qué hay sobre la nueva norma de facturación electrónica? Necesito entenderla | kit-research | kit-research | sí |
| 9 | Compárame opciones de proveedores de hosting para el proyecto | kit-research | kit-research | sí |
| 10 | Haz un script que renombre todas las fotos de la carpeta con su fecha | kit-codigo | kit-automatizacion | NO |
| 11 | El sistema tira un error cuando subo el archivo, arréglalo | kit-codigo | kit-codigo | sí |
| 12 | Crea el proyecto base para la API de inventarios | kit-codigo | kit-codigo | sí |
| 13 | ¿Te parece buena idea migrar todo a la nube este año? Dame tu opinión seria | kit-propuestas | kit-propuestas | sí |
| 14 | Escríbeme la propuesta para el cliente de la app de pedidos | kit-propuestas | kit-propuestas | sí |
| 15 | Estoy pensando en contratar dos desarrolladores más en vez de subcontratar, evalúalo | kit-propuestas | kit-propuestas | sí |
| 16 | ¿Cuánto le cobramos al cliente por el desarrollo del portal? | kit-finanzas | kit-finanzas | sí |
| 17 | Hazme el presupuesto del proyecto para el próximo semestre | kit-finanzas | kit-finanzas | sí |
| 18 | ¿Cuál es el margen si vendemos el paquete en 85 mil pesos? | kit-finanzas | kit-finanzas | sí |
| 19 | Quiero que el reporte de ventas se mande solo cada lunes por correo | kit-automatizacion | kit-automatizacion | sí |
| 20 | Conecta el formulario de la página con la hoja de cálculo para que se llene solo | kit-automatizacion | kit-automatizacion | sí |
| 21 | Cada vez que llegue una factura al correo, que se guarde en la carpeta del cliente | kit-automatizacion | kit-automatizacion | sí |

## Análisis del fallo (petición 10)

"Haz un script que renombre todas las fotos de la carpeta con su fecha" disparó
kit-automatizacion en vez de kit-codigo. La frontera es genuinamente ambigua (un
script de una sola vez vs. un proceso que corre solo) y el impacto es nulo en la
práctica: el proceso de kit-automatizacion aplica kit-codigo en su paso de
construcción, así que la higiene de código opera igual. No se reescribe ninguna
description: el criterio se cumple y engordar las descriptions por un caso
frontera va contra el principio anti-bloat del kit (P1/P4 del spec).

## Re-corrida a 8 skills — 2026-07-10 (entrada de kit-redaccion)

Tras añadir kit-redaccion, gate de disparo en las fronteras críticas. Primer
intento: 25/26, con 1 confusión de frontera ("un mensaje a dirección para que
aprueben contratar" → redacción en vez de propuestas). Se cerró la frontera por
ambos lados: kit-redaccion excluye explícitamente lo que pide aprobar, y
kit-propuestas ahora reclama los mensajes/correos que piden aprobar/autorizar
(antes solo redacción los rechazaba, y el juez waffleaba). Re-corrida enfocada
(10 fronteras): **10/10, cero confusiones**. "informe" se queda en
kit-presentaciones; correo/minuta/memo/documentación → kit-redaccion;
aprobar/decidir → kit-propuestas; estatus informativo → kit-redaccion.

| # | Petición | Esperada | Resultado |
|---|---|---|---|
| 1 | Mostrar avance a Ordenaris | kit-presentaciones | ✅ |
| 2 | Presentar resultados a dirección | kit-presentaciones | ✅ |
| 3 | Propuesta para cliente | kit-propuestas | ✅ |
| 4 | Reporte que se mande solo | kit-automatizacion | ✅ |
| 5 | Correo al proveedor | kit-redaccion | ✅ |
| 6 | Minuta con acuerdos | kit-redaccion | ✅ |
| 7 | Mensaje de estatus a dirección | kit-redaccion | ✅ |
| 8 | Informe con láminas | kit-presentaciones | ✅ |
| 9 | Mensaje para que aprueben contratar | kit-propuestas | ✅ |
| 10 | Documenta el proceso | kit-redaccion | ✅ |



## Corrida 2026-09-07 — PR #12 (descriptions de kit-propuestas y kit-redaccion; fronteras 28-30 nuevas)

Runner `docs/pruebas/disparo.py`, juez Sonnet, 9 skills, 30 peticiones.

| # | petición | esperada | juez | frontera? |
|---|---|---|---|---|
| 1 | Necesito mostrarle a los de Ordenaris cómo vamos con el proyecto del t | kit-presentaciones | ✓ kit-presentaciones | no |
| 2 | Ayúdame a armar unas láminas para la junta del viernes con el cliente | kit-presentaciones | ✓ kit-presentaciones | no |
| 3 | Tengo que presentar los resultados del año a dirección, ¿me ayudas? | kit-presentaciones | ✓ kit-presentaciones | no |
| 4 | Aquí está el Excel de ventas de las tiendas, dime qué está pasando | kit-analisis-datos | ✓ kit-analisis-datos | no |
| 5 | ¿Por qué bajaron las ventas en junio? Te paso el CSV | kit-analisis-datos | ✓ kit-analisis-datos | no |
| 6 | Hazme un dashboard con las métricas de este archivo | kit-analisis-datos | ✓ kit-analisis-datos | no |
| 7 | Investiga qué sistemas de punto de venta usan las cadenas de retail en | kit-research | ✓ kit-research | no |
| 8 | ¿Qué hay sobre la nueva norma de facturación electrónica? Necesito ent | kit-research | ✓ kit-research | no |
| 9 | Compárame opciones de proveedores de hosting para el proyecto | kit-research | ✓ kit-research | no |
| 10 | Haz un script que renombre todas las fotos de la carpeta con su fecha | kit-codigo | ✓ kit-codigo | sí (código↔automatización, benigna) |
| 11 | El sistema tira un error cuando subo el archivo, arréglalo | kit-codigo | ✓ kit-codigo | no |
| 12 | Crea el proyecto base para la API de inventarios | kit-codigo | ✓ kit-codigo | no |
| 13 | ¿Te parece buena idea migrar todo a la nube este año? Dame tu opinión  | kit-propuestas | ✓ kit-propuestas | no |
| 14 | Escríbeme la propuesta para el cliente de la app de pedidos | kit-propuestas | ✓ kit-propuestas | no |
| 15 | Estoy pensando en contratar dos desarrolladores más en vez de subcontr | kit-propuestas | ✓ kit-propuestas | no |
| 16 | ¿Cuánto le cobramos al cliente por el desarrollo del portal? | kit-finanzas | ✓ kit-finanzas | no |
| 17 | Hazme el presupuesto del proyecto para el próximo semestre | kit-finanzas | ✓ kit-finanzas | no |
| 18 | ¿Cuál es el margen si vendemos el paquete en 85 mil pesos? | kit-finanzas | ✓ kit-finanzas | no |
| 19 | Quiero que el reporte de ventas se mande solo cada lunes por correo | kit-automatizacion | ✓ kit-automatizacion | no |
| 20 | Conecta el formulario de la página con la hoja de cálculo para que se  | kit-automatizacion | ✓ kit-automatizacion | no |
| 21 | Cada vez que llegue una factura al correo, que se guarde en la carpeta | kit-automatizacion | ✓ kit-automatizacion | no |
| 22 | Escríbeme un correo al proveedor para pedirle la cotización actualizad | kit-redaccion | ✓ kit-redaccion | sí (correo↔redacción) |
| 23 | Haz la minuta de la junta de hoy con los acuerdos y pendientes | kit-redaccion | ✓ kit-redaccion | sí (minuta↔redacción) |
| 24 | Mándame un mensaje de estatus a dirección de cómo va el proyecto, solo | kit-redaccion | ✓ kit-redaccion | sí (estatus↔redacción) |
| 25 | Documenta el proceso de cierre mensual | kit-redaccion | ✓ kit-redaccion | sí (documenta↔redacción) |
| 26 | Prepárame un informe con láminas para la reunión del viernes | kit-presentaciones | ✓ kit-presentaciones | sí (informe↔deck) |
| 27 | Redacta un mensaje a dirección para que aprueben contratar dos persona | kit-propuestas | ✓ kit-propuestas | sí (aprobación↔propuesta) |
| 28 | Escríbele un correo al director comercial de Farmacias X para proponer | kit-propuestas | ✓ kit-propuestas | sí (acercamiento a contacto ↔ correo) |
| 29 | Mándale un mensaje al gerente de compras de la Aerolínea Z para agenda | kit-propuestas | ✓ kit-propuestas | sí (acercamiento a contacto ↔ correo) |
| 30 | Escribe un correo al equipo con el estatus del proyecto de esta semana | kit-redaccion | ✓ kit-redaccion | sí (estatus interno ↔ acercamiento) |

núcleo: 21/21 (criterio ≥ 19/21) · confusiones de frontera no benignas: 0
GATE DE DISPARO: PASA

## Corrida 2026-09-22 — PR #47 (regla de resultados en el núcleo; descriptions sin cambio)

`python3 docs/pruebas/disparo.py --paralelo 6 --modelo sonnet` sobre la rama
`regla-resultados-literales` (HEAD 3992038) → **núcleo 21/21, confusiones de frontera no
benignas 0, rc=0**. El PR no toca descriptions; el gate se corrió porque toca el núcleo
(GOBERNANZA §4). Tabla completa en la salida del runner; las 30 filas coincidieron con la
skill esperada, incluidas las fronteras 22–30.

## 2026-09-28 — PR «Opus 5 → Opus 5.5» (v1.22.2)

`python3 docs/pruebas/disparo.py --modelo sonnet` sobre la rama `nucleo/opus-5-5` (HEAD 3f3bb96) → **núcleo 21/21,
confusiones de frontera no benignas 0, rc=0**; 30 de 30 filas coincidieron con la skill esperada. El PR
no toca descriptions; el gate se corrió porque toca el núcleo (GOBERNANZA §4). El commit siguiente (9a4f8c6,
cambios del council) no toca `nucleo/` ni ninguna description, así que el resultado sigue valiendo.

## 2026-09-28 — PR «reglas v1.23» (cierre en palabras llanas en el núcleo)

`python3 docs/pruebas/disparo.py --paralelo 6 --modelo sonnet` sobre la rama `reglas/descargas-y-cierres`, dos veces:
en 37d753f (primer texto) y en **ed0923d (texto final, tras el council)** → **núcleo 21/21, confusiones de frontera no
benignas 0, rc=0** en ambas. El PR no toca descriptions; el gate se corrió porque toca el núcleo (GOBERNANZA §4).

## 2026-10-08: limpieza ortográfica v1.31.1

`python3 docs/pruebas/disparo.py --modelo sonnet --paralelo 3` en la rama `texto/rayas-y-prefijos`, descriptions
finales de `a8bd68d`: **núcleo 21/21, 30/30 peticiones acertadas, cero errores del ejecutor y cero confusiones de
frontera, rc=0**. Salida íntegra: `council-v1.31.1-crudos/gate-disparo.txt`.

Se habían descartado tres intentos finales con `TimeoutExpired`; uno imprimió PASA porque el error cayó fuera de
las fronteras y el umbral del núcleo lo toleró. Ese intento no prueba cobertura completa y no avala el PR.
El script mide las descriptions de skills, no valida YAML ni mide por sí solo todo el comportamiento del núcleo.
La validación del parser se documenta aparte en `council-v1.31.1.md`. Después de esta corrida solo cambian actas,
continuidad y versión; no cambian las descriptions medidas.
## 2026-10-07 — PR «regla v1.32» (el estado en la primera frase)

`python3 docs/pruebas/disparo.py --paralelo 6 --modelo sonnet` sobre la rama `regla/si-o-no-primero`, con el texto final
del núcleo (tras el council), en el árbol de trabajo justo antes del commit 1d135cc (previo al rebase; hoy es db64278): `nucleo/` y las descriptions
medidos son idénticos a los de 1d135cc; lo que se escribió después (acta, CHANGELOG, versión) el runner no lo lee → **núcleo 21/21, confusiones de frontera no benignas 0, rc=0**; 30 de 30 filas
coincidieron con la skill esperada. El PR no toca descriptions; el gate se corrió porque toca el núcleo (GOBERNANZA §4).
**Tras rebasar sobre la v1.31.1 (2026-10-08):** la rama se rebasó sobre `ab0338f` (v1.31.1, limpieza ortográfica que tocó
el núcleo y 16 descriptions). Se volvió a medir sobre el árbol combinado (HEAD c5a8076) → **núcleo 21/21, confusiones de
frontera no benignas 0, rc=0**. Repetido el mismo día sobre 3b209bc con la salida completa revisada: **30 de 30 filas coinciden con la skill esperada
(30 ✓, 0 ✗), sin errores ni tiempos agotados del ejecutor**, rc=0. `verificar.sh` con las comprobaciones nuevas de la v1.31.1: código 0, sin FALLA.

## 2026-11-10 — PR #94 integrado (v1.35.2: contexto del perfil activo en el núcleo)

`python3 docs/pruebas/disparo.py --paralelo 6 --modelo sonnet` sobre la rama de integración, rebasada sobre v1.35.1
(HEAD e57b6c3; el núcleo y las descriptions medidos son los finales) → **núcleo 21/21, confusiones de frontera no
benignas 0, rc=0**; 30 de 30 filas coinciden con la skill esperada. Antes, sobre v1.35.0 + el commit de #94: también
21/21 y PASA. El PR no toca descriptions; el gate se corrió porque toca el núcleo (GOBERNANZA §4), como pidió el council.

## 2026-11-22 — alta de `kit-modelo-negocio` (rama skill/kit-modelo-negocio)
`python3 docs/pruebas/disparo.py --modelo sonnet` → código 0. Núcleo 21/21; filas nuevas 31-37 (3 propias, 4 de frontera
con kit-finanzas, kit-propuestas y kit-analisis-datos) 7/7; confusiones de frontera no benignas: 0. GATE DE DISPARO: PASA.
Corrida tras los cambios del council (description acotada a diseño; filas 36-37 nuevas). Suma de descriptions: 5,953 de
6,000 caracteres de aviso (margen de 47).

## 2026-11-23 — `kit-modelo-negocio` cubre «actualizar el modelo y dar el P&L»
En el caso dorado 02 la skill no se activó en 3 de 3 corridas (cargó kit-finanzas). Se amplió la description y se
agregó la fila 38. `python3 docs/pruebas/disparo.py --modelo sonnet` → código 0: núcleo 21/21, filas 31-38 8/8,
0 confusiones. Suma de descriptions: 5,996.

## 2026-11-23 — retiro de `kit-modelo-negocio`
`python3 docs/pruebas/disparo.py --modelo sonnet` → código 0: núcleo 21/21, 0 confusiones de frontera; filas 31-38 retiradas con la skill.

## 2026-11-23 — `kit-modelo-negocio` vuelve, permanente
`python3 docs/pruebas/disparo.py --modelo sonnet` → código 0: núcleo 21/21, filas 40-47 8/8, 0 confusiones. Suma de descriptions: 5,996.

## 2026-11-23 — kit-entregables (PR #114)
Gate de disparo con la skill nueva: núcleo 21/21, fronteras 0 confusiones (incluidas 3 filas nuevas 31–33 para
one-pager, brief y discurso, que van a kit-entregables), `disparo.py --modelo sonnet` rc 0. Estatus a dirección (24),
informe con láminas (26) y propuesta (14, 27) siguen en su skill de dominio: la nueva no les roba el disparo.
- 2026-11-23 (tras el council): con la description de piloto («cuándo no usarla» → kit-propuestas) el gate falló 2
  fronteras (31 y 32 se iban a kit-propuestas). Se nombró el formato en la description («brief de decisión o para un
  comité»): núcleo 21/21, 0 confusiones, PASA.
- 2026-11-24 (description de v3, d954f96: se carga junto con la del dominio): disparo real con `disparo.sh`
  (núcleo instalado v1.36.1 —la de main, publicada el 2026-11-24; la rama se unió con main v1.36.2 el mismo día— vía `DISPARO_NUCLEO`, plugin de esta rama, opus, 3 corridas): kit-entregables 3/3 en 31–33
  y no aparece en ninguna fila ajena; total 83/99. Las filas 1 y 11 bajan sin cargar ninguna skill (no es confusión con
  la nueva). Gate de `disparo.py --modelo sonnet` con esta description (2026-11-24): núcleo 21/21, 0 confusiones, PASA.
- 2026-11-24 (description de v9, 2afffa1: nombra postmortem y PR/FAQ; filas nuevas 34 y 35): `disparo.py --modelo
  sonnet`: núcleo 21/21, 0 confusiones, 35/35 filas con su skill, PASA.
- 2026-11-24 (rama unida con main v1.36.2, v1.37.0: banco con las filas de kit-entregables 31-35 y de
  kit-modelo-negocio 40-47): `disparo.py --modelo sonnet`: núcleo 21/21, 0 confusiones, PASA. Suma de descriptions
  6,976 (aviso sobre 6,000, no bloquea).

## 2026-11-26 — alta de `kit-calculo` (rama regla/pasos-intermedios)
`python3 docs/pruebas/disparo.py --paralelo 6 --modelo sonnet` → código 0. Núcleo 21/21; filas nuevas 48-53 (3 propias,
3 de frontera con kit-finanzas, kit-analisis-datos y kit-codigo) 6/6; confusiones de frontera no benignas: 0.
GATE DE DISPARO: PASA. Suma de descriptions: 7,467 caracteres (aviso de 6,000 ya rebasado antes de esta alta; no bloquea).

## 2026-11-26 — alta de `kit-estudio` (rama skill/kit-estudio)
`python3 docs/pruebas/disparo.py --paralelo 6 --modelo sonnet` → código 0. Núcleo 21/21; filas 48-59 12/12 (fila 49
reasignada de kit-calculo a kit-estudio; description de kit-calculo acotada a resolver/revisar). Confusiones de frontera no
benignas: 0. GATE DE DISPARO: PASA. Suma de descriptions: 7,974 caracteres (aviso de 6,000 ya rebasado; no bloquea).

## 2026-12-01 — disparo REAL tras v1.38.0 (evals-entregables, Claude Code + Opus, 3 corridas)
Corrida completa cortada por tope de costo (30.4 USD nominales del plan) con 52/53 casos completos: 132/158. En los 43 casos
que ya existían, 113/129 contra 115/129 de v1.37.0 (dentro del ruido; bajaron b11 2→1, b31 one-pager 2→0, b45 2→1; subieron
b01 0→1, b20 1→2). **kit-estudio 12/12.** **kit-calculo 0/8**: las filas 48, 50 y 57 pedían «este ejercicio» sin traerlo y
el modelo, con razón, lo pedía primero sin cargar skill. Reescritas con el ejercicio dentro y medidas aparte (subconjunto,
solo reporte): b48 3/3, b50 1/3, b57 1/3 → 5/9 (medido con la redacción previa de 48 y 50; luego 48 aclara «tasa 2» y 50
 deja de contradecirse). Gate del kit con el banco nuevo: núcleo 21/21, fronteras 0, PASA. En cuentas cortas el modelo contesta directo (bien) sin cargar la skill:
afinar la description de kit-calculo es trabajo aparte, con gate y nueva medición.

## 2026-12-01 — kit-calculo también para cuentas cortas; fila 31 con la idea
Description de kit-calculo: «también si la cuenta es corta o parece obvia (una media posterior, una integral, una varianza,
un estimador)». Fila 31 (one-pager) ahora trae la idea: antes el modelo, con razón, la pedía primero sin cargar skill
(b31 0/3 en el disparo real). Gate: núcleo 21/21, fronteras 0, PASA. Disparo REAL del subconjunto con las skills de la
rama (solo reporte): **17/18** — b31 3/3, b48 3/3, b50 3/3, b51 (frontera con finanzas) 3/3, b57 3/3, b58 2/3. kit-calculo
pasa de 5/9 a 9/9 en los mismos tres casos (11/12 contando el 58) sin robarle el caso de margen a kit-finanzas.

## 2026-12-31 — alta de `kit-documentacion`
Banco nuevo: filas 68-75 (4 propias, 4 de frontera). La tabla del núcleo gana un renglón, y «documentación» de kit-redaccion pasa a «documentar un proceso».
Gate con juez Sonnet y 14 skills: **núcleo 21/21 en 12 corridas; la única confusión fue la fila 31, tres veces**. Lo que se vio:
- La fila 75 («informe de resultados para dirección») tenía mal la etiqueta: ese caso está nombrado en la description de kit-entregables. Se corrigió la etiqueta, no la skill.
- La fila 25 («Documenta el proceso de cierre mensual») se iba a kit-documentacion en 2 de 6 corridas; una sola corrida no lo enseñaba. Se cerró diciendo en su description que los procesos del negocio son de
  kit-redaccion.
- La fila 31 (one-pager para el comité, con un precio por decidir) **titubea sola**: 102 de 120 en `main` y entre 106 y 118 con cualquiera de las redacciones nuevas. En tandas de 40 salió 29 una vez y 40 otra,
  y parecía culpa de la skill nueva; no lo era. kit-entregables ya dice que ese caso se carga junto con kit-propuestas, y el juez solo puede nombrar una. Por eso una de cada siete corridas del gate sale en rojo.
- **Antes de culpar a un alta, se mide la misma fila en `main` y con más de cien repeticiones.**
- Tras los cambios del council (`kit-redaccion` deja de reclamar «documenta X» a secas): núcleo 21/21 y fronteras 0 en 4 de 4 corridas.

## 2026-12-31 — alta de `kit-ux`
Banco nuevo: filas 60-67 (4 propias, 4 de frontera con análisis de datos, presentaciones y código). La tabla del núcleo gana un renglón.
Gate con juez Sonnet y 15 skills: **núcleo 21/21 y fronteras 0 en 12 de 12 corridas**.
