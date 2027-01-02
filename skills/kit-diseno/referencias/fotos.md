# Fotos: conseguirlas y que se vean de verdad

Una foto real convence más que cualquier dibujo de relleno. Primero las de la persona (su carpeta, su sitio, su catálogo). Si no hay,
se generan; si no se puede, escoge una idea que no la necesite.

## Qué no puede ser una foto generada

- **Nada que alguien vaya a creer o a comprar:** el producto que se vende, el local, el equipo, un cliente, un testimonio, un antes y después.
  En una propuesta sirve de muestra; si la pieza se va a publicar, dilo en la entrega y pide las de verdad.
- Sí sirve de ambiente, de fondo, de material o para ilustrar una situación.
- **Fotos de personas reales,** con su permiso, y pregunta antes de subirlas a un servicio de fuera, también para recortarlas.

## Cómo se pide

Describe una toma, no un tema. En este orden, en inglés si el generador lo entiende mejor:

1. **Quién o qué,** con edad, lugar y oficio: «a Mexican florist in his late forties, canvas apron». Gente de aquí, no de banco de imágenes.
2. **Qué está haciendo** en ese segundo, sin posar ni ver a la cámara.
3. **Luz y hora:** «late-morning sun, leafy shadow on the wall», «one warm bulb, blue dusk outside». La luz es lo que la hace cara.
4. **Cámara y ángulo:** «35mm, shallow depth of field», «documentary», «studio product photograph, soft side light». El ángulo enseña la
   forma: un tazón o una jarra, a la altura de la mesa («eye level, three-quarter view»); desde arriba se ven planos.
5. **Dónde va el texto:** «open dark space on the right third». Pídelo desde aquí; no lo tapes después con un velo.
6. **Siempre:** «no text, no signs, no labels, no logos».

Para una serie (productos de una tienda), repite igual el fondo, la luz y el encuadre, y cambia solo el objeto.

**Con Higgsfield** (en pi, con `codemode`): `tools.mcp__higgsfield__generate_image({ context: "para qué es, en una frase", params: { model:
"auto", use_case: "product", aspect_ratio: "4:5", prompt } })`. `use_case`: `product`, `people_lifestyle`, `portrait_fashion`, `places`. Para
una persona nueva que se vea real, `model: "soul_2"`. Espera con `jobs_wait`, baja la imagen y ponla junto a la página. `remove_background`
la recorta. Gasta créditos de la persona: si no te consta que puedes usarlos, pregunta; sin quien conteste, escoge una idea sin foto. Pide solo las que vayas a usar y di cuántas fueron.

## Antes de usarla, ábrela

Tírala y pídela otra vez si trae letras inventadas, manos o dientes raros, etiquetas, objetos que se atraviesan o una sombra que no
corresponde. Mírala al tamaño en que va a salir.

## Cómo se pone

- **Grande y decidida** si es la idea: a sangre o en un recorte claro. En una lista de trabajo, chica y siempre igual: ayuda a reconocer, no a presumir.
- **El color de la página sale de la foto:** un tono oscuro, uno claro y uno vivo, tomados de ella.
- **Nunca tapes una cara** ni el producto. El texto va en la zona tranquila, con el contraste medido ahí mismo.
- **Producto en venta:** su nombre, su precio y su botón van debajo de él, en el mismo orden en que se ven en la foto.
- **Producto recortado:** se apoya en una superficie, con una sombra suave hacia el mismo lado en todos, y a una escala creíble entre sí.
- **Proporción intacta:** `object-fit: cover` y un encuadre que no corte lo que importa. Nunca estirada.
- **Ligera:** del doble del tamaño en que se ve, en JPG o WebP. Con `alt` que diga qué pasa en ella.
