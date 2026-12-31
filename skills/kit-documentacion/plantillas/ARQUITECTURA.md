<!-- Plantilla: úsala solo si interactúan varias piezas. Sustituye el ejemplo de Pluvia y quita este comentario. -->
# Cómo llega una lectura al total

El importador valida el lote completo antes de pasarlo a la calculadora. Si una
fila falla, el equipo ve el error y nunca recibe un total parcial.

```mermaid
flowchart LR
    CSV[Archivo diario] --> L[Importador]
    L -->|Lote válido| C[Calculadora]
    L -->|Fila y motivo| E[Errores]
    C --> T[Informe en terminal]
```

## Cinco decisiones que explican el flujo

1. El archivo es CSV para que la escuela pueda exportarlo de una hoja de cálculo.
2. El importador exige una fecha por día: sumar dos veces la misma lectura inflaría el total.
3. La calculadora recibe décimas de milímetro enteras para evitar errores de redondeo.
4. La conversión de unidades ocurre al imprimir; cambiar de unidad no altera la suma.
5. Los errores van a la salida de diagnóstico, separada del informe, para que otro programa no los confunda con mediciones.
