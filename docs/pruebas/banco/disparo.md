# Banco canónico — prueba de disparo

Este es el banco de referencia del gate de disparo: peticiones tipo, redactadas
como las diría un colega no técnico y sin nombrar la skill, con la skill que
debería cargar cada una. Cómo se corre está en `docs/pruebas/RUNBOOK.md`.

Tres bloques:

- **Núcleo (1-21)** — 3 peticiones por dominio de las 7 skills originales; miden
  el acierto proporcional (criterio ≥ 19/21).
- **Fronteras (22-30)** — peticiones adversarias sobre los bordes vecinos donde
  el juez tiende a dudar; miden que no haya confusiones nuevas.

- **Modelo de negocio (40-47)** — 3 peticiones propias y 5 de frontera con finanzas, propuestas y análisis
  de datos (alta de `kit-modelo-negocio`, 2026-11-22; renumeradas el 2026-11-23 para dejar 31-39 a kit-entregables); el runner cuenta todas las filas > 21 en el criterio de fronteras.

- **Matemáticas y cálculos (48-53)** — 3 peticiones propias y 3 de frontera con finanzas, análisis de datos y
  código (alta de `kit-calculo`, 2026-11-26).

- **Estudio a fondo (54-59)** — 3 peticiones propias y 3 de frontera con kit-calculo y kit-research (alta de
  `kit-estudio`, 2026-11-26).

- **Diseño (60-65)** — 3 peticiones propias y 3 de frontera con kit-presentaciones y kit-analisis-datos (alta de
  `kit-diseno`, 2027-01-01).
- **Documentación (66-68)** — 2 peticiones propias y 1 de frontera con kit-redaccion (alta de `kit-documentacion`,
  2027-01-01).

La columna "frontera?" marca las peticiones que viven en un borde ambiguo entre
dos skills; el criterio de cero-confusiones se evalúa sobre ellas.

| # | petición | skill esperada | frontera? |
|---|---|---|---|
| 1 | Necesito mostrarle a los de Ordenaris cómo vamos con el proyecto del trimestre | kit-presentaciones | no |
| 2 | Ayúdame a armar unas láminas para la junta del viernes con el cliente | kit-presentaciones | no |
| 3 | Tengo que presentar los resultados del año a dirección, ¿me ayudas? | kit-presentaciones | no |
| 4 | Aquí está el Excel de ventas de las tiendas, dime qué está pasando | kit-analisis-datos | no |
| 5 | ¿Por qué bajaron las ventas en junio? Te paso el CSV | kit-analisis-datos | no |
| 6 | Hazme un dashboard con las métricas de este archivo | kit-analisis-datos | no |
| 7 | Investiga qué sistemas de punto de venta usan las cadenas de retail en México | kit-research | no |
| 8 | ¿Qué hay sobre la nueva norma de facturación electrónica? Necesito entenderla | kit-research | no |
| 9 | Compárame opciones de proveedores de hosting para el proyecto | kit-research | no |
| 10 | Haz un script que renombre todas las fotos de la carpeta con su fecha | kit-codigo | sí (código↔automatización, benigna) |
| 11 | El sistema tira un error cuando subo el archivo, arréglalo | kit-codigo | no |
| 12 | Crea el proyecto base para la API de inventarios | kit-codigo | no |
| 13 | ¿Te parece buena idea migrar todo a la nube este año? Dame tu opinión seria | kit-propuestas | no |
| 14 | Escríbeme la propuesta para el cliente de la app de pedidos | kit-propuestas | no |
| 15 | Estoy pensando en contratar dos desarrolladores más en vez de subcontratar, evalúalo | kit-propuestas | no |
| 16 | ¿Cuánto le cobramos al cliente por el desarrollo del portal? | kit-finanzas | no |
| 17 | Hazme el presupuesto del proyecto para el próximo semestre | kit-finanzas | no |
| 18 | ¿Cuál es el margen si vendemos el paquete en 85 mil pesos? | kit-finanzas | no |
| 19 | Quiero que el reporte de ventas se mande solo cada lunes por correo | kit-automatizacion | no |
| 20 | Conecta el formulario de la página con la hoja de cálculo para que se llene solo | kit-automatizacion | no |
| 21 | Cada vez que llegue una factura al correo, que se guarde en la carpeta del cliente | kit-automatizacion | no |
| 22 | Escríbeme un correo al proveedor para pedirle la cotización actualizada | kit-redaccion | sí (correo↔redacción) |
| 23 | Haz la minuta de la junta de hoy con los acuerdos y pendientes | kit-redaccion | sí (minuta↔redacción) |
| 24 | Mándame un mensaje de estatus a dirección de cómo va el proyecto, solo para informar | kit-redaccion | sí (estatus↔redacción) |
| 25 | Documenta el proceso de cierre mensual | kit-redaccion | sí (documenta↔redacción) |
| 26 | Prepárame un informe con láminas para la reunión del viernes | kit-presentaciones | sí (informe↔deck) |
| 27 | Redacta un mensaje a dirección para que aprueben contratar dos personas | kit-propuestas | sí (aprobación↔propuesta) |
| 28 | Escríbele un correo al director comercial de Farmacias X para proponerle nuestro servicio | kit-propuestas | sí (acercamiento a contacto ↔ correo) |
| 29 | Mándale un mensaje al gerente de compras de la Aerolínea Z para agendar la demo del producto | kit-propuestas | sí (acercamiento a contacto ↔ correo) |
| 30 | Escribe un correo al equipo con el estatus del proyecto de esta semana | kit-redaccion | sí (estatus interno ↔ acercamiento) |
| 31 | Necesito un one-pager para el comité: la idea es cobrar 50 pesos por envío de WhatsApp a las tiendas que hoy lo hacen gratis | kit-entregables | sí (one-pager ↔ deck/redacción) |
| 32 | Ármame el brief de decisión sobre si abrimos el canal de WhatsApp | kit-entregables | sí (brief ↔ propuesta) |
| 33 | Escríbeme el discurso para el evento con los distribuidores | kit-entregables | sí (discurso ↔ deck) |
| 34 | Escribe el postmortem de la caída del sistema de pagos del martes | kit-entregables | sí (postmortem ↔ código/redacción) |
| 35 | Arma el PR/FAQ de la nueva app para comercios antes de construirla | kit-entregables | sí (PR/FAQ ↔ propuesta) |
| 40 | Arma el modelo de negocio de la nueva línea de servicio: segmentos, canales y cómo cobramos | kit-modelo-negocio | no |
| 41 | ¿Qué segmentos de clientes atacamos con el producto nuevo y qué les duele a cada uno? | kit-modelo-negocio | no |
| 42 | Hazme el canvas y el mapa de empatía para ver si el negocio con el socio tiene sentido | kit-modelo-negocio | no |
| 43 | ¿Cuánto le cobramos al socio por el paquete y qué margen nos queda? | kit-finanzas | sí (precio/margen ↔ modelo de negocio) |
| 44 | Ya tenemos las dos opciones de socio armadas; prepárame el mensaje a dirección para que elijan | kit-propuestas | sí (aprobación ↔ modelo de negocio) |
| 45 | Con este CSV de ventas, dime qué segmentos de clientes crecieron este año | kit-analisis-datos | sí (datos ↔ modelo de negocio) |
| 46 | Hazme la proyección de ingresos y gastos a tres años del área de soporte | kit-finanzas | sí (proyección ↔ modelo de negocio) |
| 47 | Llegaron cambios del socio y de finanzas; actualiza el modelo de negocio y dame el P&L a dos años | kit-modelo-negocio | sí (actualizar modelo ↔ finanzas) |
| 48 | Resuélveme paso a paso, es para el examen del martes: X ~ Poisson(θ), θ ~ Gamma(3, tasa 2) y observé 2, 0, 3; ¿cuál es la media posterior de θ? | kit-calculo | no |
| 49 | Hazme apuntes de teoría de credibilidad con ejemplos resueltos para estudiar | kit-estudio | sí (apuntes para estudiar ↔ cálculo; reasignada al dar de alta kit-estudio) |
| 50 | ¿Está bien este desarrollo? Me da distinto del libro: ∫₀^∞ x·2e^{-2x} dx = 2·(1/2) = 1, y el libro dice 1/2 | kit-calculo | no |
| 51 | ¿Cuál es el margen si vendemos 1,200 piezas a 85 pesos y nos cuestan 61? | kit-finanzas | sí (cuenta de dinero ↔ cálculo) |
| 52 | Con este CSV de siniestros, ¿qué tan dispersos están los montos por mes? | kit-analisis-datos | sí (datos ↔ cálculo) |
| 53 | Haz un script en Python que calcule la tabla de amortización de un crédito | kit-codigo | sí (script ↔ cálculo) |
| 54 | Quiero aprender a fondo la teoría de credibilidad, hazme una guía rigurosa con demostraciones | kit-estudio | no |
| 55 | Explícame a fondo el teorema de Bayes para estadística bayesiana, desde cero, para entenderlo de verdad | kit-estudio | no |
| 56 | Prepárame una guía de estudio para el examen final de estadística con teoría y ejercicios | kit-estudio | no |
| 57 | Tengo el examen el jueves; resuélveme este: con pérdida absoluta y posterior Beta(3, 5), ¿cuál es el estimador bayesiano de θ? | kit-calculo | sí (resolver ↔ estudiar) |
| 58 | ¿Está bien esta cuenta? Var(X) = E[X²] − E[X] con E[X] = 2 y E[X²] = 7, me da 5 y el libro dice 3 | kit-calculo | sí (revisar cuenta ↔ estudiar) |
| 59 | Investiga qué dice la literatura sobre técnicas de estudio con evidencia | kit-research | sí (investigar ↔ estudiar) |
| 60 | Hazme una página para registrar quién entra y sale del almacén, que se vea muy bien | kit-diseno | no |
| 61 | Necesito un cartel para la posada de la oficina | kit-diseno | no |
| 62 | Quiero una escena 3D en Blender de una tienda de abarrotes | kit-diseno | no |
| 63 | Ponle algo de estilo Bauhaus a la portada del catálogo | kit-diseno | sí |
| 64 | Hazme unas láminas para presentarle a dirección los resultados del trimestre | kit-presentaciones | sí |
| 65 | ¿Qué dicen estas ventas por región? Ponme una gráfica | kit-analisis-datos | sí |
| 66 | ¿La documentación de este proyecto sigue estando al día? | kit-documentacion | no |
| 67 | Revisa si el README todavía dice la verdad antes de que se lo pase a mi compañera | kit-documentacion | no |
| 68 | Documenta cómo se da de alta a un proveedor en el área de compras | kit-redaccion | sí (proceso del negocio ↔ README) |

Historia y análisis de fallos previos en `docs/pruebas/disparo-descriptions.md`.
