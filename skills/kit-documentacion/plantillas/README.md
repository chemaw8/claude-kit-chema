<!-- Plantilla: sustituye el ejemplo de Pluvia con una corrida real y quita este comentario. -->
# Pluvia

Pluvia suma la lluvia diaria de un huerto escolar. El equipo de riego puede
comparar el total con su meta semanal sin subir los registros a internet.

## Cómo correr

Desde la raíz del proyecto, con Python 3.11 o posterior, crea dos lecturas de
prueba, valídalas y suma los milímetros. La primera orden no imprime nada.

```sh
printf 'fecha,mm\n2026-04-01,2\n2026-04-02,5\n' > muestra.csv
python3 -m pluvia validar muestra.csv
python3 -m pluvia sumar muestra.csv --unidad mm
```
```text
2 días válidos
7 mm
```

## Cómo probar

Ejecuta `python3 -m unittest discover -s tests`. Debe correr la suite completa,
incluida la prueba de días duplicados, sin fallos ni errores y con código 0.

## Dónde está lo demás

[Opciones de la terminal](docs/REFERENCIA.md) · [Recorrido de una lectura](docs/ARQUITECTURA.md) ·
[Prueba del cálculo](docs/ANALISIS.md)
