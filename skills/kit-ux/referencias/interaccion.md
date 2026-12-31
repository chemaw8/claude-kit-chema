# Interacción: estados, tiempos, teclado, textos

**N** norma WCAG 2.2 (A o AA) · **E** estudio · **C** costumbre de sistemas serios.

## Los estados de cada pantalla

Se diseñan junto con la pantalla llena, no después. Cada uno dice **qué pasa y qué se puede hacer**.

| Estado | Qué enseña | Ejemplo |
|---|---|---|
| Vacío, primera vez | qué va a haber aquí y el primer paso | «Aún no hay pedidos. Crear el primero» |
| Vacío por filtro | que sí hay, pero no con eso | «Nada con “zapato rojo”. Quitar el filtro de color» |
| Cargando | la forma de lo que viene; nada si tarda menos de 0.3–0.5 s | esqueleto del mismo tamaño, sin botones falsos (**C**: evita brincos; en el único estudio con cifras la gente sintió más rápido el indicador giratorio) |
| Parcial | lo que sí llegó, y qué falta | «Faltan devoluciones. Reintentar» — nunca un total incompleto como si fuera final |
| Error | qué no se pudo, qué se conservó, la salida | «No se guardó. Tu borrador sigue aquí. Reintentar» |
| Sin conexión | de cuándo es lo que ves y qué está pendiente | «Sin conexión. Copia de las 14:20. 2 cambios por enviar» |
| Sin permiso | quién sí puede y cómo pedirlo | sin enseñar el dato restringido |
| Éxito | el resultado, y deshacer si se puede | «Pedido 4821 guardado · Deshacer» |

Al actualizarse, lo que ya se veía se queda: no parpadea a vacío. Nunca un «0» cuando en realidad no se pudo leer.

## Tiempos

- 0.1 s se siente inmediato; 1 s mantiene el hilo; 10 s pierde la atención. Acuse de recibo al instante; indicador junto a lo que se tocó si pasa de 1 s; avance real y poder cancelar si pasa de 10. Un porcentaje inventado es peor que ninguno. (C)
- Optimista (enseñar el resultado antes de que confirme el servidor) solo si sabes regresar: al fallar, vuelve, conserva lo escrito y dilo. Doble clic = un solo efecto. (C)

## Blancos y puntero

- Mínimo 24×24 px, o separación para que un círculo de 24 px no toque al vecino. En táctil, 44. La zona de clic puede ser mayor que el dibujo. (N, C)
- Nada existe solo al pasar el ratón: también con toque y con teclado. (N)
- Lo que se arrastra tiene otra forma de hacerse. La acción ocurre al soltar, y salirse la cancela. (N)

## Teclado y foco

- Todo se alcanza con Tab, en el orden en que se lee, y se sale de todo. Nada con `tabindex` positivo. (N)
- El foco se ve (2 px, 3:1) y no queda bajo un encabezado fijo. `:focus-visible`, no `:focus`. (N, C)
- Listas y menús: una parada de Tab; flechas adentro; Inicio y Fin; escribir salta. (C)
- Diálogo: el foco entra, da vueltas adentro, Escape cierra y regresa a donde estaba. `<dialog>` ya hace casi todo. (C)
- Tras borrar o resolver un renglón, el foco pasa al siguiente. No al principio de la página.
- Atajos de una letra: solo si la zona tiene el foco, y se pueden ver (junto al botón y con `?`). `Ctrl/⌘ K` para buscar y actuar si hay más de unas diez acciones. (N, C)

## Formularios

- Una columna. Etiqueta arriba y siempre visible: el texto de ejemplo dentro del campo no es etiqueta. Juntos en un renglón solo lo que es una cosa (ciudad y código postal). (E, C)
- Pide lo menos. Llena lo que se pueda deducir. Escribe el formato junto a la etiqueta («12 o 13 caracteres»), y acepta espacios, guiones y minúsculas: limpiar es trabajo del programa.
- El error aparece al salir del campo o al enviar, nunca mientras se escribe la primera vez; y se quita en cuanto se corrige. Junto al campo, con qué falta. Al enviar con errores: foco en el primero, y nada se borra. (N, C)
- `type`, `inputmode` y `autocomplete` correctos: el celular saca el teclado que toca y llena solo. (N)
- El botón no se apaga en silencio: déjalo activo y di qué falta.
- Largo o con mala señal: se guarda solo, y se dice cuándo.

## Hacer, deshacer, confirmar

| La acción | Cómo |
|---|---|
| Frecuente y reversible | un clic, y «Deshacer» a la vista 5 a 10 s; además una forma de recuperarlo después |
| Muchos a la vez | marcar, barra con cuántos y qué se les hace, un solo deshacer |
| Sin regreso, o cuesta dinero | confirmar diciendo qué, cuánto y qué se pierde; el botón repite el verbo: «Borrar 12 facturas» |

Confirmar todo enseña a no leer. Un aviso flotante lleva una acción como máximo, y si exige respuesta no se va solo. (C)

## Movimiento

- 70–120 ms para responder a un botón; 150–240 para abrir o mover algo cercano; 300–400 lo grande. Entra desacelerando, sale más rápido. (C)
- Solo `transform` y `opacity`. Nunca hay que esperar a una animación para seguir trabajando. En lo que se usa cien veces al día, casi nada se mueve.
- `prefers-reduced-motion`: sin desplazamientos ni acercamientos; el estado final aparece y ya. (N/AAA, C)

## Textos

- Botón: verbo y objeto. «Mandar propuesta», no «Aceptar». El que confirma repite el verbo del que abrió.
- Error: qué pasó y cómo se arregla, sin culpa ni código técnico arriba. «Escribe el correo completo, como ana@correo.mx».
- Fechas como se dicen: «hoy, 9:40», «ayer», «hace 32 min»; la exacta, al pasar el ratón. Duraciones: «lleva 2 h 10 min».
- La misma cosa se llama igual en todas partes. Corta la mitad de lo que escribiste y vuelve a leerlo.

## Lo que el programa no ve

Un programa ve cerca de la mitad de las fallas de accesibilidad (57 % con axe, según Deque, que lo vende). `ojo.py` tiene menos reglas que axe y su cobertura no se ha medido: supón que ve menos. Haz una vez el recorrido completo solo con teclado, amplía al 200 %, y pregúntate si el orden tiene sentido leído en voz alta.

**Fuentes** (2026-12-31): WCAG 2.2; WAI-ARIA Authoring Practices; Nielsen Norman Group, límites de respuesta; web.dev, INP; GOV.UK Design System, validación y errores; Baymard, formularios de compra; Carbon, movimiento y avisos; Material, blancos táctiles; Viget, esqueletos (74 contra 59 % a
favor del indicador giratorio); Deque, cobertura automática.
