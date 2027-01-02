# kit-diseno · prueba a ciegas del 2027-01-01

**En corto:** la primera versión ganó con jueces de máquina (15 a 2) y empató con la persona que la pidió (5 de 10): no se adoptó. La segunda, un catálogo de siete direcciones, tampoco le aportó. La versión actual saca la idea del
tema, usa logotipos y fotos reales, propone tres y recuerda en imagen lo que la persona escogió. **Esta sí ganó: 9 de 12 pares a ciegas, lo que pedía la regla.**

| Vuelta | Qué se probó | Qué escogió la persona | Consecuencia |
|---|---|---|---|
| 1 | La skill con 35 fichas de estilo, 20 encargos | 5 de 10 (la regla pedía 6) | No se adopta. Los jueces de máquina dejan de decidir qué gusta |
| 2 | Siete direcciones listas (minimalista, editorial, premium…) junto a las dos rivales, cinco piezas | De sus 10 favoritas, 5 fueron de las rivales; por azar, 2.5 | Fuera el catálogo. Queda lo que tenían en común: la idea sale del tema |
| 3 | La versión actual, 12 encargos nuevos | **9 de 12** (la regla pedía 9): 5 de 6 contra frontend-design y 4 de 6 contra no usar skill | Se adopta |

Todas las reglas se escribieron antes de ver los votos.

## Lo que se aprendió de la vuelta 2

- **Su razón en las cinco piezas fue la misma:** clara, se entiende rápido. Casi todas las que escogió sacan la idea del asunto: un anaquel con los productos, la cortina del local cerrado, los globos de chat que se llenan.
- **La que menos le gustó, tres de cinco veces,** fue la ilustración plana en bloques de varios colores.
- **Pidió logotipos reales.** De ahí salió `logo.py`.
- **Ver sus elecciones pasadas sí ayuda a atinarle:** 73 de 108 votos en pares que los modelos no habían visto, contra 26 de 60 sin ejemplos. Lo que se entiende en tres segundos y nueve rasgos medidos en la imagen no predicen nada (`skills/kit-diseno/referencias/teoria/evidencia.md`).

## El examen de la versión actual

- **Encargos:** doce, escritos por otro modelo con el reparto de lo que la persona más pide: tres pantallas de trabajo, tres tableros, tres láminas, dos páginas y una tienda. Se leyeron cuando la skill ya estaba congelada.
- **Condiciones iguales para todos:** mismo modelo, mismo esfuerzo, internet y el mismo generador de fotos.
- **Por qué la escogió:** «tiene más carácter» en siete de las nueve y «la idea» en cinco.
- **Las tres que perdió:** una se entendía menos que la otra, una usó un objeto que no venía al caso (una carretera en una lámina de costos) y una retrató el producto desde arriba. En una que ganó, no supo qué era el objeto dibujado.
- **Lo que cambió después:** seis reglas que salen de esas notas (secciones 3 a 5 y `fotos.md`). Se rehicieron las cuatro piezas y las cuatro cambiaron como pidió, una hasta la segunda vuelta. **Estas reglas no pasaron por un voto.**
- **Costo:** 1.47 USD y 319 s por pieza (mediana), contra 0.57 y 223 con frontend-design y 0.52 y 177 sin skill: hace tres propuestas y termina una.
- **No mide:** el celular, los estados, ni a otra persona. Tampoco cuánto aporta cada parte por separado.

# La primera versión, con jueces de máquina

Mismo modelo para todo (Claude Opus 5.6), una página por encargo. Juzgan GPT‑6.3 Astra, Kimi k3.1 Pro y Claude Opus 5.6, cada par en los dos órdenes y sin nombres: seis lecturas por par, gana la mayoría. Encargos escritos por otro modelo que quien afinó no leyó. Reglas escritas antes de correr.

## Primer examen: 20 encargos (8 herramientas, 4 lecturas, 4 carteles, 4 con estilo nombrado)

| Criterio | contra `frontend-design` | contra no usar skill |
|---|---|---|
| Cuál escogerías | **15 a 2** | **16 a 1** |
| Personalidad | 18 a 1 | 18 a 1 |
| Oficio | 12 a 3 | 17 a 3 |
| Estilo claro y sostenido | 16 a 2 | 16 a 4 |
| **Cuál sirve más** | 8 a 9 | **6 a 12** (p = 0.33) |

- **Fallas medibles por página** (`ojo.py`, 14 páginas por brazo): con alguna falla, 1 con esta skill, 6 con `frontend-design`, 10 sin skill.
- **Los cuatro con estilo nombrado salieron al revés:** en fidelidad al estilo perdió 1 a 2 contra `frontend-design` y 0 a 4 contra no usar skill.

## Segunda vuelta: 10 encargos nuevos, todos con estilo nombrado

Las fichas explican la idea original y llaman «disfraz» a lo que la gente reconoce. Se agregó «Se reconoce por»: tres señas por estilo, a plena fuerza.

| Criterio, contra no usar skill | Versión del primer examen | Con las señas |
|---|---|---|
| Fidelidad al estilo | 2 a 8 | 5 a 5 |
| Cuál escogerías | 6 a 4 | 5 a 4 |
| Cuál sirve más | 5 a 5 | **3 a 7** (p = 0.045) |

La regla pedía ganar más de las que perdiera: **no lo logró**. Por eso la versión final dice que con un estilo nombrado se haga como el modelo ya sabe y la ficha quede para comprobar y explicar. Esa versión final, y el paso «¿le sirve a quien la pidió?», **no se volvieron a medir**.

## Lo que esto no dice

- **La pregunta a los jueces se parece a lo que la skill pide** («una pieza grande», «color en áreas»): las dos salieron de los mismos ocho votos de una persona. El 15 a 2 mide en parte que se siguió la receta. Manda el voto de esa persona en diez pares del examen. **Votó: 5 de 10, y no se adoptó.** En esos pares los jueces coincidieron con ella en 3, la contradijeron en 4 y empataron en 3.
- Una página por encargo y brazo; nadie trabajó con ellas.
- Cuesta más: 2.30 USD y 425 s por página (mediana), contra 1.28 USD y 306 s con `frontend-design`.
- El 3D no entró al examen. Los 13 guiones de Blender corrieron completos en 5.2.6 en tres revisiones distintas.
- **Disparo** (que la skill se cargue cuando toca): el gate del repositorio pasa, 21 de 21 en el núcleo y cero confusiones de frontera, con seis peticiones nuevas de diseño (`docs/pruebas/banco/disparo.md`, 60 a 65). Lo contesta un juez; el disparo real se mide después de instalar.

## Council

GPT, Claude y Kimi: **aprobada con cambios, los tres.** Comprobaron en la fuente las citas de siete fichas y cuatro documentos sin hallar ninguna inventada, y recalcularon 246 contrastes y 217 conversiones de color sin errores. Lo que pidieron y se hizo: estas cifras completas con lo que va en contra, licencias de las letras (salieron las tres con Apache), frontera con `frontend-design`, el `doctype` que se movía al meter una letra, la evidencia de la teoría, el conteo del plugin y las menciones personales.

**La versión actual tuvo su propio council** (GPT, Kimi y Claude; aprobada con cambios, los tres). Hallaron que la memoria perdía el número de cada propuesta, que cortaba las de celular, que una foto generada podía pasar por un producto real, que las tres ideas eran tres moldes y que faltaba un camino para un arreglo chico y para cuando nadie contesta. Todo eso se corrigió antes del examen.
