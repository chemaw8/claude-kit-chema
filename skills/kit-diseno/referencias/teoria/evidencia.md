# En qué se apoya la teoría

Todo se consultó el **2027-01-01**.

## Respuesta corta
La teoría que de verdad cambia una decisión cabe en seis hallazgos:
1. Página sencilla **y** parecida a las de su tipo: juntas dan la mejor primera impresión.
2. OKLCH con L ≤ 0.54 pasa 4.5:1 sobre blanco en cualquier tono y croma de sRGB; en fondo casi negro, L ≥ 0.65.
3. WCAG 3 no ha elegido fórmula de contraste. Lo exigible sigue siendo WCAG 2.2.
4. Hick y «7±2» se usan al revés: no justifican menús cortos.
5. Aprobar cada paso de un agente no protege: se acepta cerca de 93 %. Permiso solo en lo irreversible.
6. Chromium sin ventana y con perfil nuevo no parte palabras en español: los PDF salen con huecos o texto desbordado.

## Qué tan firme es lo que más decide
| Afirmación | Apoyo | Confianza |
|---|---|---|
| Sencillez y prototipicidad | Tuch 2012 (leído), Miniukovich 2020 (resumen), experimento 2025 (leído en parte) | alta para gusto; nula para ventas |
| Cercanía depende de la razón entre distancias | Brooks 2015 (leído) sobre Kubovy y Wagemans | alta |
| Suma de pistas de agrupación | Kubovy 2008 a favor; 2024, con matiz (resúmenes) | media, en disputa |
| El patrón F es síntoma de texto sin formato | NN/g, autor original (leído) | media, fuente única |
| Renglón largo no frena la lectura en pantalla | Dyson 2021, revisión (leída); su estudio de 2001 favorece 55 | media, en disputa |
| Texto de lectura ≥ 18 | Rello 2016 (leído) | media, fuente única, monitor viejo |
| Complementarios no armonizan | Schloss y Palmer 2011 (leído); Ou y Luo 2006 (resumen y citado por ellos) | alta en parejas de color; no probado en interfaces |
| Estado de WCAG 3 | borrador publicado y borrador de editores (leídos) | alta al día de consulta; caduca |
| Umbrales OKLCH | cálculo propio, reproducible | alta en sRGB |
| Fondo claro se lee mejor | Piepenbrock 2013 (resumen), repaso de NN/g (leído) | alta con vista normal |
| Hick mal usado | CHI 2020 (resumen), Landauer 1985 (resumen) | media-alta; Larson 1998 matiza |
| 93 % de aprobaciones | preimpreso 2026 (leído) que cita a Anthropic | media: origen único, el proveedor |
| Validar al salir del campo | Wroblewski n = 22, Baymard, NN/g (leídos); estudio n = 30 en contra | media |
| Ejes cortados exageran también en líneas | Correll 2020 (leído) | media-alta |
| Duraciones de 100–400 ms | NN/g y Material (leídos) | costumbre, no experimento |
| LFPC 76 Bis, VIII y IX | texto de la ley (leído); en vigor desde el 2025-12-13 | alta; falta ver reglamento o criterios de Profeco |

## Lo que se contradice entre fuentes
- **Palomita verde en formularios:** Baymard la pide en todos los campos; Wroblewski vio confusión en los obvios.
- **Cuándo validar:** tres fuentes dicen «al salir del campo»; un estudio (n = 30) lo halló más lento que al instante o al final.
- **Lo bonito y lo usable:** Kurosu y Tractinsky a favor; Tuch (n = 80) y otro de 2014 (n = 88) en contra al usar de verdad.
- **Arcoíris en mapas de color:** Crameri dice nunca; dos trabajos de 2022 y 2023 le hallan usos.
- **Ancho de renglón:** el oficio pide 45–75; los datos en pantalla no castigan el largo.
- **Explicaciones de la IA:** 2021 dice que no reducen la confianza excesiva; 2023 dice desde el título que pueden.

## Mediciones propias
**1. Contraste por tono en OKLCH.** Un guion convierte OKLCH a sRGB con las matrices de Ottosson, baja el croma hasta que cabe en sRGB y calcula la razón de WCAG 2. Control: blanco contra negro = 21.00; `#777` contra blanco = 4.48.

| L | contra blanco, croma 0.11 (mín.–máx.) | contra blanco, croma máximo (mín.) |
|---|---|---|
| 0.50 | 5.65 – 6.41 | 5.58 |
| 0.54 | 4.77 – 5.39 | 4.68 |
| 0.55 | 4.56 – 5.17 | 4.498 (**falla**) |
| 0.56 | 4.38 – 4.95 | no calculado |
| 0.64 | no calculado | 3.10 |
| 0.65 | 3.05 – 3.43 | 2.97 |

Contra `#0f1216`: L 0.65 da 5.47 (croma 0.11) y 4.91 (máximo); L 0.75 da 8.01 y 7.47.
HSL con claridad 50 % contra blanco: amarillo 1.07, verde 1.37, rojo 4.00, azul 8.59.

**2. Daltonismo simulado.** Distancia en OKLab entre rojo (27°) y verde (150°), croma 0.13, con la matriz de Machado para deuteranopia total. Misma L 0.55: 0.228 → 0.014. Con L 0.45 y 0.75: 0.377 → 0.291. La matriz la escribí de memoria, no la cotejé contra el artículo: sirve para ver el efecto, no como cifra citable.

**3. Largo del español.** Declaración Universal de Derechos Humanos, versiones [es](https://raw.githubusercontent.com/eric-muller/udhr/main/data/udhr/udhr_spa.xml) y [en](https://raw.githubusercontent.com/eric-muller/udhr/main/data/udhr/udhr_eng.xml).

| | palabras | letras por palabra | ≥ 10 letras | caracteres |
|---|---|---|---|---|
| español | 1,883 | 5.16 | 13.4 % | 11,887 |
| inglés | 1,723 | 5.03 | 8.9 % | 10,637 |

Razón de caracteres: 1.118. Es un solo texto, jurídico.

**4. Partición de palabras.** Caja de 110 px, `hyphens: auto`, cinco palabras largas.

| Navegador | `es-MX` | `es` | sin `lang` |
|---|---|---|---|
| Firefox 162.0.2, perfil nuevo | parte | parte | no parte |
| Chromium 159, sin ventana, perfil nuevo | **no parte** | **no parte** | no parte |
| Chromium 159, con `hyphen-data` copiado | parte | parte | no parte |

Limitación: una sola máquina (Arch Linux). Un perfil nuevo podría bajar el diccionario más tarde; no medí cuánto tarda.

**5. Fragmentos de JavaScript.** Los tres corrieron en Chromium 159 con una página de prueba; detectaron un renglón de 107 caracteres y dos objetivos de 18×18 px encimados. No los probé en sitios reales ni con marcos o Shadow DOM.

## Lo que no pude abrir
- **Libros de origen:** Müller-Brockmann, Albers, Itten, Bertin, Norman, Tufte y Munzner (de ella sí, sus diapositivas). Donde aparecen, digo qué fuente secundaria usé o no les atribuyo cifras.
- **Artículos de los que solo leí el resumen:** van marcados «solo resumen» en cada documento. El resumen no deja revisar método ni tamaño del efecto.
- **Solo por cita de otros:** Treisman y Gelade 1980, Kurosu 1995 (muestra, vía NN/g), Porter sobre tres clics (vía NN/g), origen del 93 % (vía preimpreso; la entrada de Anthropic que abrí habla del cansancio, pero no hallé ahí la cifra en el texto extraído).
- **Dyson y Haselgrove 2001:** el artículo dio 403; uso el extracto del buscador, marcado así.

## Lo que busqué y no encontré
- Una escala que ordene todas las leyes de Gestalt por fuerza.
- Un experimento que fije duraciones de animación de interfaz.
- Un estudio que compare razones de escala tipográfica.
- Datos sólidos sobre color y marcas en México, o que confirme México en la muestra de Jonauskaite.
- Un estudio de partición o justificado en español.
- Prueba del patrón Z y de la regla 60-30-10.

## Límites
- El buscador se cayó a la mitad: «no encontré» vale menos que con uno sano, sobre todo en color y cultura, retículas y pares de letra.
- Muchas pautas de interacción vienen de NN/g y Baymard, que venden cursos e informes: sus datos son útiles, pero no son arbitrados.
- Los umbrales marcados «criterio mío» o «umbral mío» no salen de ninguna fuente.
- Al revisar las 139 ligas, ninguna dio 404. Varias editoriales responden 403 a programas: ábrelas en navegador.

## Qué revisar primero cuando esto envejezca
1. Borrador de WCAG 3 (fórmula de contraste).
2. Datos sobre supervisión de agentes: cambian cada pocos meses.
3. Artículo 76 Bis de la LFPC y criterios de Profeco.
4. Partición de palabras en Chromium sin ventana.

## Predecir qué le va a gustar a alguien (prueba propia, 2027-01-01)

Una sola persona, 18 pares votados a ciegas y cinco piezas con ocho versiones cada una. Tres modelos de tres empresas, cada par en los dos órdenes.

| Qué veía el modelo | Aciertos |
|---|---|
| Solo el par y el encargo (los diez pares de la segunda votación) | 26 de 60 |
| También sus otras elecciones, en imagen y con sus razones (los 18 pares, dejando fuera el que se predice) | **73 de 108**; por mayoría 11 pares bien, 3 mal y 4 empatados (p = 0.03) |
| Nueve rasgos medidos en la imagen: luz, área oscura, blanco, color, densidad… | ninguno predice; el mejor, 13 de 18 |
| Qué se entiende en tres segundos y de lejos, según un lector sin contexto | 10 pares a favor, 7 en contra, 1 empate |

- **Con diseños nuevos no sirvió para decidir por la persona.** Antes de un examen de doce pares, los tres modelos vieron sus elecciones y dijeron que ganaría la pieza hecha con esta skill en once, y empate en uno. Ganó nueve; de las tres que perdió no avisaron de ninguna.
- **Para qué sí:** para empezar cerca de su gusto. Con esa memoria a la vista se hicieron las piezas del examen, aunque no se midió cuánto aporta ella sola.
- **Límites:** es una persona, los totales de los dos primeros renglones no son los mismos pares, y las elecciones se hicieron sobre piezas de este mismo proyecto.
