# kit-diseno · prueba a ciegas del 2027-01-01

**En corto:** sin un estilo nombrado, la página con la skill se escoge mucho más que sin ella. Con un estilo nombrado (Bauhaus, Memphis…) el modelo solo lo hace igual, y con la skill la página sirve menos: por eso ahí la
skill ya no dirige, solo se consulta. En «cuál sirve más» nunca ganó.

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

- **La pregunta a los jueces se parece a lo que la skill pide** («una pieza grande», «color en áreas»): las dos salieron de los mismos ocho votos de una persona. El 15 a 2 mide en parte que se siguió la receta. Manda el voto de esa persona en diez pares del examen; si escoge esta en cinco o menos, no se adopta. **Está pendiente:** mientras no vote, esto se queda como propuesta en borrador.
- Una página por encargo y brazo; nadie trabajó con ellas.
- Cuesta más: 2.30 USD y 425 s por página (mediana), contra 1.28 USD y 306 s con `frontend-design`.
- El 3D no entró al examen. Los 13 guiones de Blender corrieron completos en 5.2.6 en tres revisiones distintas.
- **Disparo** (que la skill se cargue cuando toca): el gate del repositorio pasa, 21 de 21 en el núcleo y cero confusiones de frontera, con seis peticiones nuevas de diseño (`docs/pruebas/banco/disparo.md`, 60 a 65). Lo contesta un juez; el disparo real se mide después de instalar.

## Council

GPT, Claude y Kimi: **aprobada con cambios, los tres.** Comprobaron en la fuente las citas de siete fichas y cuatro documentos sin hallar ninguna inventada, y recalcularon 246 contrastes y 217 conversiones de color sin errores. Lo que pidieron y se hizo: estas cifras completas con lo que va en contra, licencias de las letras (salieron las tres con Apache), frontera con `frontend-design`, el `doctype` que se movía al meter una letra, la evidencia de la teoría, el conteo del plugin y las menciones personales.
