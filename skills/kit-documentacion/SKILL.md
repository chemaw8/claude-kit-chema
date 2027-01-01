---
name: kit-documentacion
license: MIT
description: 'Revisa si el README de un proyecto sigue siendo cierto: enlaces y archivos que ya no existen, y decisiones posteriores que no recoge. Úsala al pedir "¿la documentación está al día?", "revisa el README", "¿esto sigue siendo cierto?" o antes de entregar o heredar un proyecto. Cuándo no: escribir un README no necesita skill, basta pedirlo; texto suelto, minutas o un proceso del negocio → kit-redaccion; la ficha de un proyecto → /proyecto-init; cerrar la sesión → /cierre.'
---

# ¿El README sigue diciendo la verdad?

1. Corre `python3 -I scripts/documentar.py revisar <carpeta>` desde la carpeta de esta skill, con la ruta completa del proyecto.
   No usa modelos, no ejecuta nada y no cambia archivos.
2. **Lo que no existe** se corrige: busca a dónde se movió y abre el renglón antes de tocarlo. El programa solo marca lo inequívoco
   (un enlace, o un archivo que falta en una carpeta que sí está); que no marque nada no prueba que todo esté bien.
3. **Lo que se agregó después** a decisiones y pendientes tampoco prueba un error. Lee los títulos y quédate con los que cambian qué
   es, qué se abre, cómo se corre o con qué tener cuidado. Si son cientos de renglones, el README es de otra época: reescríbelo.
4. Corre las órdenes del README que sean locales y sin efectos fuera. Las demás se reportan «sin probar».
5. Entrega qué estaba mal, qué corregiste y qué no probaste.

**Para escribir uno, pídelo sin más:** una pantalla para quien llega sin contexto, con qué es y para quién, qué se abre primero, cómo se
corre y se comprueba, y con qué tener cuidado; y que se contraste con los archivos. Esta skill también escribía y se le quitó: en 20
proyectos no le ganó a «revisa y mejora este README» (`docs/pruebas/kit-documentacion-2027-01-01.md` en el repositorio del kit).
