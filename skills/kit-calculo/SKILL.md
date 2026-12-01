---
name: kit-calculo
license: MIT
description: 'Estándar Kit Chema para resolver o revisar cálculos matemáticos con desarrollo paso a paso: un ejercicio, un examen resuelto, una derivación, probabilidad, estadística, cálculo actuarial y fórmulas. Úsala al pedir "resuélveme este ejercicio", "explica el desarrollo", "¿está bien esta cuenta?", también si la cuenta es corta o parece obvia (una media posterior, una integral, una varianza, un estimador). Obliga a recalcular con un programa cada resultado y cada igualdad escrita. Cuándo no: aprender un tema a fondo, guía o apuntes de estudio → kit-estudio; dinero del negocio → kit-finanzas; tablas de datos → kit-analisis-datos.'
---

# Matemáticas y cálculos: estándar Kit Chema

> Experimental desde 2026-11-26: criterio de retiro en `DECISIONES.md` (council del PR #124).

Playbook para todo entregable donde se escribe un desarrollo numérico o simbólico:
ejercicios resueltos, exámenes resueltos, derivaciones, demostraciones con
números, fórmulas actuariales o estadísticas (aprender un tema a fondo, con guía y práctica, es kit-estudio, que usa
los mismos rieles). La regla que sostiene lo demás: el
lector lee **cada paso**, así que cada paso se comprueba, no solo el resultado.

## Bien hecho significa

- Cada resultado salió de un programa que corriste en esta sesión (Python con
  `fractions` o `sympy`, R), no de cabeza. Un modelo de lenguaje escribe cuentas
  que parecen bien y no lo están.
- Cada igualdad escrita cuadra. Un script que confirma el resultado final no ve
  un paso intermedio mal transcrito. Pasó: un desarrollo decía
  (5/8)(4) + (3/8)(2.25) = 233/64 (lo correcto es 107/32) con el resultado final
  bien, porque solo se verificaba el final.
- Nunca un salto de igualdad sin el paso intermedio cuando el lector está
  aprendiendo: escribe la sustitución, la integral reconocida, la aritmética.
- Las cifras del enunciado se copian del enunciado y se citan; si el enunciado
  trae una errata (momentos que no corresponden a la densidad), se dice y se
  resuelve con la lectura que sí cuadra, mostrando la alternativa.
- Lo que no se pudo verificar se dice explícitamente (pasos algebraicos con
  símbolos que ningún programa revisó).

## Flujo

1. **Resolver** a mano o en borrador, con la notación del curso o del encargo.
2. **Verificar resultados** con un script propio: una comprobación por cifra que
   entra al entregable (`assert` contra el valor escrito), guardado junto al
   trabajo para poder volver a correrlo.
3. **Verificar cada igualdad** del texto final:
   `python3 <carpeta de esta skill>/scripts/revisar_igualdades.py <archivo .md/.tex/.txt>`
   (sin dependencias; con `instalar.sh` la carpeta es `~/.claude/skills/kit-calculo/`). Recalcula con fracciones exactas cada cadena `A = B = C`
   de los tramos numéricos, también en LaTeX (`\frac`, `\cdot`, potencias), y da
   `total_mal` con cada igualdad que no cuadra. Tolera el redondeo de lo escrito
   (aritmética de intervalos); `--dinero` hace exactos los montos de hasta 2
   decimales. Mira también `revisadas` y `saltadas`: lo que tiene letras,
   subíndices o una coma ambigua («1,125»: ¿miles o decimal?; con `--dinero` son miles) no se evalúa, y
   `total_mal` = 0 no lo cubre. Escribe los miles sin ambigüedad (1,125.00 o
   1125) para que entren a la revisión. En pi, `verificar_cifras` lo hace y el arnés lo corre solo.
4. **Revisar el render**: compila el LaTeX o abre el PDF y mira las páginas; una
   fórmula que no se renderiza o se corta es un error del entregable.
5. **Corregir y repetir** 2–4 hasta cero marcas. Si una marca es correcta (cambio
   de unidad declarado, operación encadenada), reescribe para que no sea una
   igualdad falsa: «son 2,758.78 miles, es decir 2,758,780».

## Errores que cuestan

- Verificar solo el resultado y transcribir mal un paso.
- Citar en una nota de corrección la igualdad vieja escrita como igualdad: el
  revisor la marca de nuevo. Escribe «antes decía 870.08; el correcto es 870.21».
- Mezclar escalas en una cadena (miles con unidades).
- Redondear un valor intermedio y seguir con él sin decirlo: el error se arrastra.
- Confundir parametrizaciones (Gamma por tasa o por escala) entre enunciado,
  fórmula y código de verificación.

## Antes de entregar

- [ ] Script de resultados corrido, todas las comprobaciones en verde.
- [ ] `revisar_igualdades.py` sobre el archivo final: `total_mal` = 0, y las
      `saltadas` que son cuentas numéricas, revisadas a mano o reescritas.
- [ ] Render revisado página por página.
- [ ] Lo no verificado, declarado.
