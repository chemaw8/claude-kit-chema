<!-- Plantilla: contrasta cada opción con la ayuda real, sustituye el ejemplo de Pluvia y quita este comentario. -->
# Referencia de Pluvia

`python3 -m pluvia sumar ARCHIVO [--unidad mm|cm] [--desde FECHA]`

| Argumento | Valores | Si se omite | Efecto |
|---|---|---|---|
| `ARCHIVO` | CSV en UTF-8 con columnas `fecha,mm` | Error | Lee un registro diario por fila. |
| `--unidad` | `mm` o `cm` | `mm` | Convierte el total antes de imprimirlo. |
| `--desde` | Fecha `AAAA-MM-DD` | Primera fecha | Incluye la fecha indicada y las posteriores. |

Con la [muestra](../README.md#cómo-correr), `python3 -m pluvia sumar muestra.csv --desde 2026-04-02 --unidad cm`
imprime `0.5 cm`. El código de salida es 0 en caso de éxito, 1 si el archivo no
se puede leer y 2 si hay una opción inválida o una fecha duplicada.
