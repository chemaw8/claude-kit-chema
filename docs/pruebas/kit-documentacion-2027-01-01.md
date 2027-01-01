# README para retomar un proyecto · 2027-01-01

**Sin resultado de adopción.** Se conserva A por omisión (escribir y contrastar). B está detrás de `--experimental`. No se concluye que empató o perdió.

## Selección y alto antes del envío

De los 40 README originales había 39 disponibles. Se ordenaron por nombre de proyecto y se sortearon 20 sin reemplazo con `random.Random(20270101).sample`. Los dos primeros son el piloto. En una revisión local, 18 de 20 README, incluidos los dos del piloto, contenían al menos un indicador (`@`, cliente, signo de moneda, facturación, margen, ventas, teléfono o domicilio); cuatro tenían signo de moneda seguido de una cifra. Son señales, no una clasificación de confidencialidad.

La copia anterior excluía archivos por nombre, no relaciones comerciales ni cifras dentro del texto. Sin copias autorizadas para compartir, no se mandó material a proveedores. No se sustituyeron proyectos por otros más fáciles ni se evaluó una versión recortada como si fuera la original. Piloto: 0/2; comparación: 0/20; costo de llamadas: 0 USD. **Costo y tiempo por proyecto no medidos.**

## Protocolo para reanudar

1. Preparar copias sin datos privados, con identificadores opacos, preservando la correspondencia del sorteo y el README inicial. Revisar el JSON de cada copia antes de autorizar. Si se anonimiza el README, identificarlo como otra cohorte. No aplicar cambios.
2. Para cada copia del piloto ejecutar `python3 -I documentar.py <copia> --comparar` y repetir con `--autorizar HUELLA` solo tras esa revisión. Leer `hechos.json`, las respuestas `*-lector-*.json` y las fuentes. Si más de 10 % de los hechos son falsos o inútiles, corregir la extracción y reiniciar el piloto antes de seguir. Además, revisión humana de 20 hechos sorteados y prueba de una tarea por una persona nueva en tres proyectos.
3. Completar los 20 con un máximo de seis procesos en paralelo. El programa usa `nice`, procesos sin herramientas y contextos nuevos. Desde la misma v1, comparar el arreglo por fallas de A con «revisa y mejora este README». Igual contraste, máximo ocho renglones adicionales sin pasar de 70 (45 en presentaciones). Si falla un brazo se conserva la base. B no se usa para corregir. Dos lecturas por versión; ni lector ni juez reciben etiquetas de versión. Excluir para todos los brazos las preguntas de B inválidas en cualquier lectura.
4. Resumir solo informes completos. Para cada proyecto restar los porcentajes de acierto del arreglo y la pasada genérica. Intervalo de 95 % aproximado para la media de diferencias pareadas con 19 grados de libertad. Contar contradicciones del lector y revisar además las observaciones del contraste. Ante un nuevo error grave, no adoptar.

```python
# informes: los 20 reporte.json ya cargados, en orden de sorteo.
from statistics import mean, stdev
assert len(informes) == 20 and all(r['comparacion'] for r in informes)
d = [r['puntajes']['v2'] - r['puntajes']['generica'] for r in informes]
radio = 2.093 * stdev(d) / len(d)**0.5
print('diferencia e intervalo', mean(d), mean(d) - radio, mean(d) + radio)
print('victorias', sum(x > 0 for x in d))
for v in ('v1', 'v2', 'generica'):
    print(v, 'contradicciones', sum(n == 'contradice' for r in informes
          for lectura in r['B'][v] for n in lectura.values()))
print('crecimiento %', 100 * mean(r['renglones']['v2'] / r['renglones']['v1'] - 1 for r in informes))
print('USD y minutos por proyecto', mean(r['usd'] for r in informes), mean(r['minutos'] for r in informes))
```

**Regla previa:** adoptar solo con ventaja media de al menos 7 puntos, victoria estricta en al menos 15 de 20, sin nuevas contradicciones y crecimiento máximo de 10 % sobre v1. Ninguno de los cuatro criterios se ha medido.

## Qué sí se probó

`python3 skills/kit-documentacion/scripts/test_documentar.py` comprueba con dobles de modelos la separación de exámenes y brazos, citas, límites, reanudación, selección y aplicación. No mide calidad de redacción, compatibilidad efectiva con los proveedores ni éxito de una persona. Las órdenes del proyecto se revisan de forma estática y se reportan sin probar; no se ejecuta código ajeno. El texto de PDF requiere `pdftotext` disponible; no hay OCR. La copia limita el contenido por archivo y en total: no sustituye una auditoría completa.
