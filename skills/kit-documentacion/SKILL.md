---
name: kit-documentacion
license: MIT
description: 'Estándar Kit Chema para escribir o comprobar el README de un proyecto existente. Úsala al pedir «documenta este proyecto», «hazle un README», «que otro lo pueda retomar» o «¿la documentación está al día?». Cuándo no: texto suelto, minutas o documentación interna sin proyecto → kit-redaccion; el README mínimo al crear o cerrar ya lo cubren /proyecto-init y /cierre.'
---

# Un README para quien recibe el proyecto

Desde la carpeta de esta skill, usa rutas absolutas para el proyecto.

1. Si solo preguntan por vigencia, corre `python3 -I scripts/documentar.py revisar <carpeta>`.
   No cuesta ni usa modelos. Distingue referencias rotas de decisiones y pendientes
   que cambiaron: un cambio posterior no prueba que el README esté mal.
2. Para escribir, corre `python3 -I scripts/documentar.py <carpeta> --barato`.
   Revisa localmente la copia que indica. Los filtros no reconocen todos los nombres,
   cifras ni secretos. Solo con autorización para compartir todo su contenido con los
   proveedores, repite con `--autorizar HUELLA`. Si hay dudas, usa una copia anonimizada.
3. Lee el README y `reporte.json` en el estado local. Repetir la orden reanuda.
   Por defecto se escribe y contrasta (A). `--experimental` añade un examen para
   corregir y otro reservado para comparar (B); `--medir` incluye el documento anterior.
   No uses el segundo examen para corregir ni vendas una diferencia como mejora probada.
4. Di qué puede hacer ahora el lector, qué órdenes siguen sin probar y por qué.
   Pregunta solo lo que no se pudo comprobar, hasta tres dudas que cambien una acción.
   Si hay un bloqueo, resuélvelo antes de ofrecer el borrador.
5. Con aprobación, `python3 -I scripts/documentar.py aplicar <carpeta>` muestra el cambio
   y pide confirmación si había README. `--si` solo para automatización autorizada.
   No hace commit ni cambia las fichas de agentes.
