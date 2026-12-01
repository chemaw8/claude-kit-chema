# Piloto del revisor de igualdades (alta de `kit-calculo`, 2026-11-26)

Evidencia de recurrencia pedida por el council del PR #124 (criterio de admisión de DECISIONES.md, 2026-08-29).

## Qué se midió
El revisor (`skills/kit-calculo/scripts/revisar_igualdades.py`, copia de pi-harness spec 033) sobre un acervo real de
**372 notas de estudio** (markdown y LaTeX) escritas por agentes en sesiones anteriores, de 9 materias de matemáticas,
estadística, actuaría y finanzas. Ninguna se escribió pensando en este revisor.

## Resultado
- 1,662 igualdades numéricas revisadas con aritmética exacta.
- **7 marcas en 5 documentos de 3 materias distintas; las 7 son erratas reales**, revisadas una por una a mano
  (p. ej. 2968.44/7 escrito como 423.92 —es 424.06—; 5.497³ como 166.2 —es 166.10—; 98.721519 × 8.8148 como 870.08
  —es 870.21—; productos intermedios de una inmunización de Redington con 2,485 de diferencia; una suma que mezclaba
  miles con pesos). Más la errata que originó el alta (233/64 por 107/32), con el resultado final correcto.
- Falsos positivos de la versión que entra: 0 en ese acervo, tras calibrar contra él (las versiones previas marcaban
  referencias a ecuaciones, viñetas, vectores y redondeos arrastrados: se corrigieron con pruebas).
- Todas las erratas se corrigieron en sus notas; el acervo queda en 0 marcas.

## Qué no prueba
- Que la *skill* (no el script) mejore el entregable frente a no tenerla: eso lo decide el criterio de retiro.
- Pasos con símbolos: el revisor los reporta en `saltadas` y no los verifica.
- El acervo es de un solo usuario; la calibración contra él puede no generalizar.
