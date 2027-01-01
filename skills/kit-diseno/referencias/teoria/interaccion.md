# Interacción

Fuentes consultadas el 2027-01-01. «Solo resumen» = leí el resumen, no el artículo.
Firmeza: **norma**, **ley**, **estudio**, **texto del autor**, **costumbre**, **opinión**.

## 1. Tiempos de respuesta: 0.1, 1 y 10 segundos
- **Dice:** hasta 0.1 s se siente inmediato; hasta 1 s no se corta el hilo; pasados 10 s la gente se va a otra cosa: pon avance con porcentaje y forma de cancelar. Meta web actual: 200 ms o menos de respuesta a la interacción en el percentil 75; más de 500 ms es malo.
- **Fuente y firmeza:** texto del autor con décadas de uso ([Nielsen](https://www.nngroup.com/articles/response-times-3-important-limits/)); umbral de Google ([INP](https://web.dev/articles/inp)).
- **No aplica:** arrastrar, dibujar o jugar: 0.1 s ya se siente lento; ahí se mide por cuadro.
- **Comprobar:** graba en Performance con CPU 4× más lenta. ¿Algo cambia en pantalla antes de 100 ms de cada toque, aunque sea el estado presionado?

## 2. Tamaño de lo que se toca
| Regla | Mínimo | Firmeza |
|---|---|---|
| [WCAG 2.5.8](https://www.w3.org/TR/WCAG22/) | 24×24 px CSS, o separación equivalente | norma AA |
| WCAG 2.5.5 | 44×44 px CSS | norma AAA |
| [Apple](https://developer.apple.com/design/human-interface-guidelines/buttons) | 44×44 pt (60×60 en visionOS) | guía de plataforma |
| [Android](https://support.google.com/accessibility/android/answer/7101858?hl=en) | 48×48 dp, 8 dp entre sí (≈ 9 mm) | guía de plataforma |
| [Parhi 2006](https://doi.org/10.1145/1152215.1152260), pulgar, una mano | 9.2 mm suelto, 7.6 mm en serie | estudio, solo resumen |
- **No aplica:** enlaces dentro de una frase están exentos de las dos de WCAG. Con ratón, 24–32 px es razonable en herramientas densas.
- **Comprobar:** el área, no el dibujo: un icono de 20 px puede medir 44 con relleno. Fragmento al final.

## 3. Fitts: cerca y grande; las orillas ayudan solo con puntero
- **Dice:** apuntar tarda más cuanto más lejos y más chico. Con ratón, lo pegado a la orilla es rapidísimo porque el puntero se detiene ahí; un solo píxel muerto en la orilla cuesta 20–30 %.
- **Fuente y firmeza:** ley, consenso ([NN/g](https://www.nngroup.com/articles/fitts-law/)); el 20–30 % es dicho de [Tognazzini](https://asktog.com/atc/principles-of-interaction-design/), sin estudio citado.
- **No aplica:** en táctil la orilla no frena el dedo; en la web la orilla es de la ventana, no de la pantalla. En un escritorio propio sí vale.
- **Comprobar:** en una barra a pantalla completa lleva el puntero a la esquina sin mirar y haz clic: ¿activa algo? Si hay `margin` en la orilla, pásalo a `padding` del botón.

## 4. Hick no dice «pon menos opciones»
- **Dice:** el tiempo de elegir crece con el **logaritmo** del número de opciones, así que una lista de 16 cuesta menos que dos pantallas seguidas de 4. Además casi nunca aplica a interfaces: ahí mandan buscar con la vista y decidir.
- **Fuente y firmeza:** revisión ([Liu y otros, CHI 2020, solo resumen](https://doi.org/10.1145/3313831.3376878)); menús táctiles: conviene ancho sobre profundo ([Landauer y Nachbar 1985, solo resumen](https://doi.org/10.1145/317456.317470)). Matiz: en la web ganó un punto medio, no lo más ancho ([Larson 1998, solo resumen](https://doi.org/10.1145/274644.274649)).
- **No aplica:** decisiones difíciles de comparar (planes, seguros): ahí menos opciones puede ayudar, por otra razón.
- **Comprobar:** ¿la lista tiene orden conocido, grupos con título y búsqueda si pasa de unas 15? Eso rinde más que recortarla.

## 5. Memoria: unos cuatro elementos, y solo si hay que recordarlos
- **Dice:** el límite real ronda **3 a 5 bloques**, no siete; y no limita menús, que están a la vista. Limita lo que pides recordar de una pantalla a otra.
- **Fuente y firmeza:** revisión ([Cowan 2001, solo resumen](https://doi.org/10.1017/s0140525x01003922)); mal uso en menús ([NN/g](https://www.nngroup.com/articles/short-term-memory-and-web-usability/)).
- **No aplica:** expertos que agrupan muchos datos en un bloque.
- **Comprobar:** recorre el flujo y anota cada dato que hay que llevar en la cabeza. Meta: cero. **Norma** nivel A: lo ya capturado en el proceso se rellena o se ofrece (WCAG 3.3.7).

## 6. Deshacer gana a «¿estás seguro?»
- **Dice:** confirma solo lo grave o irreversible; de tanto confirmar, la gente deja de leer. Si confirmas, di qué pasará y a qué («Borrar 3 facturas de marzo»), y en lo peligroso pide teclear algo.
- **Fuente y firmeza:** texto de expertos, coinciden ([Tognazzini](https://asktog.com/atc/principles-of-interaction-design/), [NN/g](https://www.nngroup.com/articles/confirmation-dialog/)); la costumbre a los avisos repetidos está estudiada en seguridad (citado en la regla 15).
- **No aplica:** envíos, pagos y publicaciones que no se pueden revertir.
- **Comprobar:** lista las acciones destructivas: cada una lleva deshacer, papelera o confirmación específica. Busca botones «Sí / No / Aceptar» y cámbialos por el verbo.

## 7. Formularios: quita campos antes de acomodarlos
- **Dice:** el pago en línea promedio pide 11.3 campos y la mayoría podría con 8. Aplicar 20 pautas juntas redujo tiempo, reintentos y fijaciones.
- **Fuente y firmeza:** conteo de mercado ([Baymard 2024](https://baymard.com/blog/checkout-flow-average-form-fields), vende el servicio); estudio, n = 65 ([Seckler 2014, solo resumen](https://doi.org/10.1145/2556288.2557265)).
- **No aplica:** trámites con campos obligados por ley; ahí divide en pasos.
- **Comprobar:** por campo: ¿quién usa el dato y qué pasa si falta? Sin respuesta, fuera. En México revisa nombre en un campo, dos apellidos opcionales, CURP/RFC solo si se factura o lo pide la ley (criterio mío).

## 8. Etiqueta arriba del campo, y que no desaparezca
- **Dice:** el salto de la vista etiqueta–campo fue de unos 500 ms con etiqueta a la izquierda, 170–240 ms alineada a la derecha y 50 ms arriba.
- **Fuente y firmeza:** estudio chico de 2006, sin decir cuántas personas y con pantallas sin diseño ([Penzo](https://www.uxmatters.com/mt/archives/2006/07/label-placement-in-forms.php)). Toma la dirección, no los números.
- **No aplica:** fichas de consulta o edición densa, donde comparar en vertical importa más.
- **Comprobar:** escribe en el campo: ¿todavía sabes qué pedía? Si no, usaron el texto de ejemplo como etiqueta.

## 9. Validar al salir del campo, nunca antes
- **Dice:** validar en línea dio 22 % más éxito y 42 % menos tiempo que avisar todo al final. Mostrar el error mientras se escribe fue peor.
- **Fuente y firmeza:** estudio, n = 22 ([Wroblewski 2009](https://alistapart.com/article/inline-validation-in-web-forms/)); contra el aviso prematuro coinciden [Baymard](https://baymard.com/blog/inline-form-validation) y [NN/g](https://www.nngroup.com/articles/errors-forms-design-guidelines/). **En disputa:** la palomita verde. Baymard la pide en todo; en Wroblewski confundió en campos obvios como el nombre. Otro estudio (n = 30) halló **más lento** validar al salir que al instante o al final ([2017, solo resumen](https://liu.diva-portal.org/smash/get/diva2:1114575/FULLTEXT01.pdf)).
- **No aplica:** contraseña nueva o límite de caracteres: ahí sí, mientras escribe.
- **Comprobar:** teclea dos letras de un correo: no debe salir rojo. Corrige un error: el rojo se quita al momento. Palomita solo donde haya duda.

## 10. Lista desplegable como último recurso
- **Dice:** con pocas opciones, muéstralas. Y una pregunta por pantalla en trámites para público amplio.
- **Fuente y firmeza:** guía pública que dice basarse en pruebas ([GOV.UK, select](https://design-system.service.gov.uk/components/select/) y [páginas de pregunta](https://design-system.service.gov.uk/patterns/question-pages/)).
- **No aplica:** herramientas internas de captura repetida: una sola pantalla densa con teclado suele ganar.
- **Comprobar:** ¿cuántos desplegables tienen menos de 6 opciones? Cámbialos por opciones visibles.

## 11. Duración del movimiento
- **Dice:** unos 100 ms para respuesta de un control; 200–300 ms para ventana o panel; 400 ms ya es mucho y 500 estorba. Salir, un poco más corto que entrar.
- **Fuente y firmeza:** opinión experta ([NN/g](https://www.nngroup.com/articles/animation-duration/)), compatible con los valores de [Material](https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md) (50 a 1000 ms; los cortos, de 50 a 200). **No hallé un experimento que fije estos números.** Material ya ofrece resortes en lugar de duraciones.
- **No aplica:** ilustración, portada, celebración, cinemática de juego.
- **Comprobar:** `document.getAnimations()` durante la acción; lista duraciones. Repite la acción diez veces: si a la quinta estorba, recorta o quita.

## 12. Curva: frenar al entrar; no escalonar por gusto
- **Dice:** arrancar y frenar suave ayudó a seguir objetos mejor que velocidad constante. Entrada: rápida y que frene (`cubic-bezier(0,0,0,1)` en Material). **Escalonar** la salida de varios elementos tuvo efecto nulo o negativo para seguirlos.
- **Fuente y firmeza:** estudios ([Dragicevic 2011](https://doi.org/10.1145/1978942.1979233) y [Chevalier 2014](https://doi.org/10.1109/tvcg.2014.2346424), solo resumen), con nubes de puntos, no menús; curva: guía de Material.
- **No aplica:** barras de avance y giros continuos: lineal.
- **Comprobar:** busca `animation-delay` en listas. Si retrasa el contenido útil más de 100–150 ms en total (criterio mío), quítalo.

## 13. Lo frecuente no se anima, y todo se puede apagar
- **Dice:** evita animar lo que se hace a cada rato y no obligues a esperar el final. Con «movimiento reducido», quita desplazamientos grandes, paralaje y zoom; puede provocar náusea o migraña.
- **Fuente y firmeza:** guía ([Apple](https://developer.apple.com/design/human-interface-guidelines/motion)); norma **AAA** ([WCAG 2.3.3](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)).
- **No aplica:** movimiento que es la información (video, simulación): da pausa.
- **Comprobar:** DevTools → `prefers-reduced-motion: reduce`. ¿Queda fundido corto o cambio directo, y **nada invisible** esperando una animación que no corre?

## 14. Espera: nada, silueta o porcentaje
- **Dice:** menos de 1 s, nada; de 1 a 10 s, silueta de página o giro en un módulo; más de 10 s, porcentaje y cancelar.
- **Fuente y firmeza:** opinión experta ([NN/g](https://www.nngroup.com/articles/skeleton-screens/)). Que la silueta «se sienta más rápida» está **en duda**: un estudio de 2018 no halló diferencia significativa contra el giro ([solo resumen](https://doi.org/10.1145/3232078.3232086)).
- **No aplica:** tareas largas de un agente: mejor pasos reales que porcentaje inventado.
- **Comprobar:** limita la red a 3G lenta. ¿La silueta coincide con lo que llega o todo brinca? Revisa también vacío, error, sin permiso, parcial y sin conexión: cada uno con texto y salida.

## 15. Agentes de IA: pide permiso poco y bien
- **Dice:** aprobar cada paso no protege: los usuarios aceptan cerca de 93 % de las solicitudes y un tercio de los profesionales dice volverse menos cuidadoso. Reserva el permiso para lo irreversible, costoso o que sale al exterior; muestra **qué hará y por qué**, no solo el comando; da deshacer.
- **Fuente y firmeza:** preimpreso 2026, auditó 13 agentes y cita el 93 % de Anthropic ([«One Prompt Does Not Fit All»](https://zenodo.org/records/25311337/files/approval_prompts_preprint_named.pdf)); Anthropic reconoce el cansancio ([modo automático, mar-2026](https://www.anthropic.com/engineering/claude-code-auto-mode)); riesgo por reversibilidad y dinero ([OpenAI](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)). Cuidado: dejarlo a un clasificador también falla (17 % de acciones indebidas se le pasaron en la prueba de Anthropic).
- **No aplica:** sectores donde la ley exige visto bueno humano por operación.
- **Comprobar:** cuenta permisos por tarea típica y cuántos eran graves. Si casi todos son de lectura, sobran.

## 16. Agentes: que se vea, se entienda y se pueda parar
- **Dice:** estado visible todo el tiempo, plan editable, botón de alto, historial de lo hecho. Con experiencia, la gente pasa de aprobar a vigilar: el modo sin aprobación sube de 20 % a más de 40 % de las sesiones y las interrupciones de 5 % a 9 % de los turnos.
- **Fuente y firmeza:** datos de uso de un solo producto ([Anthropic, feb-2026](https://www.anthropic.com/research/measuring-agent-autonomy)); principios que coinciden en [Microsoft 2025](https://microsoft.design/articles/ux-design-for-agents/) y [Anthropic 2025](https://www.anthropic.com/news/our-framework-for-developing-safe-and-trustworthy-agents); mecanismos en [Magentic-UI](https://arxiv.org/abs/2507.22358).
- **No aplica:** automatización fija y probada: basta registro y alerta si falla.
- **Comprobar:** a media tarea pregunta a alguien: «¿qué hace, qué sigue, cómo lo paras?». Tres respuestas en 10 s. Tras N fallos debe pasar a una persona.

## 17. Agentes: confianza calibrada, no confianza a secas
- **Dice:** agregar una explicación no basta para que la gente detecte errores; obligarla a pensar antes sí redujo la confianza excesiva, aunque gustó menos. Muestra fuentes y cómo verificar; el porcentaje de certeza, solo si cambia una decisión.
- **Fuente y firmeza:** estudio, n = 199 ([Buçinca 2021, solo resumen](https://doi.org/10.1145/3449287)); [Google PAIR](https://pair.withgoogle.com/chapter/explainability-trust/). **En disputa:** otro artículo de 2023 sostiene desde el título que las explicaciones sí pueden reducirla ([no leído](https://doi.org/10.1145/3579605)).
- **No aplica:** sugerencias triviales y reversibles (autocompletar).
- **Comprobar:** siembra un error en la respuesta y mira cuántas de cinco personas lo cachan. Di siempre que es IA.

## 18. Patrones oscuros: funcionan, y en México ya cuestan
- **Dice:** los leves duplicaron con creces la contratación de un servicio dudoso y los agresivos casi la cuadruplicaron, con enojo. En México, desde el **13-dic-2025** quien cobra de forma recurrente por medios electrónicos debe: avisar claro monto, periodicidad y fecha; obtener consentimiento expreso; avisar la renovación **cinco días naturales** antes; y permitir cancelar **de inmediato**.
- **Fuente y firmeza:** estudio con muestras representativas de EE. UU. ([Luguri y Strahilevitz 2021, solo resumen](https://doi.org/10.1093/jla/laaa006)); norma ([LFPC, art. 76 Bis, VIII y IX](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPC.pdf)). No es asesoría legal.
- **No aplica:** insistir con honestidad (recordatorio, beneficio claro) no es patrón oscuro.
- **Comprobar:** cuenta pasos de alta y de baja: la baja no debe ser más larga. ¿El «no» se ve igual que el «sí»? ¿Hay casillas premarcadas o costos que aparecen al final?

## 19. Las diez heurísticas de Nielsen son para revisar, no para demostrar
- **Dice:** el autor las llama «reglas amplias», no pautas específicas. Sirven para encontrar problemas rápido.
- **Fuente y firmeza:** texto del autor ([NN/g](https://www.nngroup.com/articles/ten-usability-heuristics/)). Norman (*The Design of Everyday Things*) no lo abrí.
- **No aplica:** para probar que una versión es mejor que otra: eso pide tareas con personas.
- **Comprobar:** por pantalla, tres preguntas: ¿dónde estoy y qué pasó?, ¿cómo salgo?, ¿cómo evito o arreglo el error?

## Fragmento: objetivos menores de 24 px sin separación suficiente (probado en Chromium 159)
```js
(()=>{const b=[...document.querySelectorAll('a,button,input,select,textarea,[role=button],[onclick]')]
.map(e=>({e,r:e.getBoundingClientRect()})).filter(x=>x.r.width&&x.r.height);
const c=r=>[r.x+r.width/2,r.y+r.height/2],chico=x=>x.r.width<24||x.r.height<24;
return JSON.stringify(b.filter(x=>chico(x)&&getComputedStyle(x.e).display!='inline').filter(x=>{const[p,q]=c(x.r);
return b.some(y=>{if(y===x)return 0;const dx=Math.max(y.r.left-p,0,p-y.r.right),dy=Math.max(y.r.top-q,0,q-y.r.bottom);
const[u,v]=c(y.r);return Math.hypot(dx,dy)<12||chico(y)&&Math.hypot(u-p,v-q)<24})})
.map(x=>[x.e.tagName,Math.round(x.r.width),Math.round(x.r.height),(x.e.innerText||x.e.name||'').slice(0,20)]))})()
```
Omite enlaces en línea (exentos). Una lista vacía no prueba cumplimiento: también cuenta lo que solo aparece al abrir menús.
