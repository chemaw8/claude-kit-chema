"""Verifica una derivación paso a paso con álgebra simbólica (sympy): cada paso debe ser IGUAL al anterior.

Por qué existe: el revisor de igualdades (kit-calculo) solo evalúa tramos numéricos; en estadística y actuaría casi todo
paso es simbólico (núcleos, integrales, esperanzas) y quedaba sin verificar. Aquí cada paso de un desarrollo se escribe
como una expresión de sympy y el script comprueba, con simplificación simbólica, que cada paso es igual al anterior bajo
los supuestos declarados. Las evaluaciones en valores al azar solo sirven para REFUTAR (dar MAL); nunca dan OK.

Formato (JSON, por stdin o archivo):
{
  "simbolos": {"theta": "positive", "alpha": "positive", "n": "positive integer", "x": "real"},
  "derivaciones": [
    {"nombre": "Z de Bühlmann",
     "pasos": ["a/(a + v/n)", "n*a/(n*a + v)", "n/(n + v/a)"],
     "justificacion": ["", "multiplicar arriba y abajo por n", "dividir arriba y abajo entre a"]},
    {"nombre": "núcleo Gamma", "relacion": "proporcional", "variable": "theta",
     "pasos": ["theta**s*exp(-n*theta) * theta**(alpha-1)*exp(-beta*theta)/gamma(alpha)",
               "theta**(alpha+s-1)*exp(-(beta+n)*theta)"]}
  ]
}
- relacion "igual" (defecto): paso_k - paso_{k-1} == 0.
- relacion "proporcional": paso_k / paso_{k-1} no depende de `variable` (para posteriores «∝»).
- Integrales y sumas se escriben con Integral(...)/Sum(...) y se evalúan con doit().
- Solo hay OK si sympy lo PRUEBA simbólicamente; las evaluaciones al azar solo sirven para refutar (MAL). Límite conocido:
  sympify simplifica al leer (x/x → 1) y pierde la exclusión de ceros: declara los dominios con los supuestos.
Salida: JSON con cada paso OK / MAL / NO_DECIDIDO (sympy no pudo probarlo: se declara, no se da por bueno).
Uso: uv run --with sympy python verificar_pasos.py pasos.json
"""
from __future__ import annotations

import json
import random
import sys

try:
    import sympy as sp
except ImportError:  # pragma: no cover
    sys.stdout.write(json.dumps({"error": "falta sympy: corre con `uv run --with sympy python verificar_pasos.py ...`"}))
    sys.exit(2)

MAX_PASOS = 400


class _Nota(Exception):
    """Motivo explícito para NO_DECIDIDO."""
PRUEBAS_NUMERICAS = 12


def _simbolos(decl: dict) -> dict:
    out = {}
    for nombre, sup in (decl or {}).items():
        kw = {}
        for s in str(sup).split():
            if s in ("positive", "negative", "real", "integer", "nonnegative", "nonzero"):
                kw[s] = True
            elif s in ("positivo",):
                kw["positive"] = True
            elif s in ("entero",):
                kw["integer"] = True
        out[nombre] = sp.Symbol(nombre, **kw)
    return out


_CONSTANTES = {"pi", "oo", "E", "I", "zoo", "nan"}


def _parse(expr: str, loc: dict):
    """Un nombre NO seguido de «(» es una variable aunque coincida con algo de sympy (beta, gamma, N, S, Q…): si no se
    declaró en «simbolos», se crea como símbolo sin supuestos. Seguido de «(» es función (gamma(a), exp(x)). Excepción:
    pi, oo, E, I son constantes (sello 2026-11-26: `beta` se leía como la función Beta y el paso contaba como MAL)."""
    import re as _re
    ns = {k: getattr(sp, k) for k in dir(sp) if not k.startswith("_")}
    for nombre in set(_re.findall(r"[A-Za-z_][A-Za-z0-9_]*(?!\s*\()\b", expr)):
        if nombre in loc or nombre in _CONSTANTES:
            continue
        if _re.search(r"\b" + nombre + r"\b\s*\(", expr) is None:   # nunca se usa como función en este paso
            ns[nombre] = sp.Symbol(nombre)
    ns.update(loc)
    return sp.sympify(expr, locals=ns, evaluate=True)


def _muestra(sym: sp.Symbol) -> sp.Rational:
    """Valor al azar compatible con los supuestos: enteros no positivos incluyen 0 y negativos; reales cubren magnitudes
    de 1e-2 a ~3e4 (council PR #125: con valores < 14 se colaban igualdades falsas)."""
    if sym.is_integer:
        lo = 1 if sym.is_positive else (0 if sym.is_nonnegative else -50)
        hi = -1 if sym.is_negative else 50
        return sp.Integer(random.randint(min(lo, hi), max(lo, hi)))
    escala = sp.Integer(10) ** random.randint(-2, 3)   # hasta ~3e4: más grande vuelve eternas las exp() (piloto)
    v = sp.Rational(random.randint(11, 97), random.randint(7, 31)) * escala
    if sym.is_negative:
        return -v
    if sym.is_positive or sym.is_nonnegative:
        return v
    return v if random.random() < 0.5 else -v


def _cero(d, simbolos: list) -> str:
    """'si' / 'no' / 'indeciso' para d == 0."""
    try:
        d2 = sp.simplify(sp.expand(d.doit() if hasattr(d, "doit") else d))
    except Exception:  # noqa: BLE001
        d2 = d
    if d2 == 0:
        return "si"
    if d2.is_zero is False and not d2.free_symbols:
        return "no"
    libres = list(d2.free_symbols)
    if not libres:   # constante: equals(0) es una prueba (True/False) o None; un valor «casi 0» no es OK (sello)
        try:
            eq = d2.equals(0)
        except Exception:  # noqa: BLE001
            eq = None
        if eq is True:
            return "si"
        if eq is False:
            return "no"
        try:
            return "no" if abs(complex(sp.N(d2, 50))) > 1e-40 else "indeciso"
        except Exception:  # noqa: BLE001
            return "indeciso"
    vistos, usados = 0, set()
    for _ in range(PRUEBAS_NUMERICAS * 3):
        sub = {s: _muestra(s) for s in libres}
        clave = tuple(sorted((str(k), str(v)) for k, v in sub.items()))
        if clave in usados:   # con símbolos enteros se repiten muestras: no cuentan dos veces (sello)
            continue
        usados.add(clave)
        try:
            val = complex(sp.N(d2.subs(sub), 50, maxn=400))   # 50 dígitos: una cancelación de términos ~3e4 no da falso MAL
        except Exception:  # noqa: BLE001
            continue
        if val != val or abs(val) == float("inf"):
            continue
        vistos += 1
        if abs(val) > 1e-20:
            return "no"
        if vistos >= PRUEBAS_NUMERICAS:
            break
    # Las muestras solo REFUTAN: coincidir en 12 puntos no prueba una igualdad (council PR #125: Max(0, x-14) = 0 pasaba).
    return "indeciso"


def revisar(entrada: dict) -> dict:
    loc = _simbolos(entrada.get("simbolos", {}))
    res, total, mal, indecisos = [], 0, 0, 0
    for der in entrada.get("derivaciones", []):
        pasos = der.get("pasos", [])
        if len(pasos) > MAX_PASOS:
            return {"error": f"«{der.get('nombre')}»: más de {MAX_PASOS} pasos"}
        rel = der.get("relacion", "igual")
        if rel not in ("igual", "proporcional"):   # una errata («proporcinal») no se verifica en silencio como «igual» (sello)
            res.append({"nombre": der.get("nombre"), "error": f"relacion «{rel}» desconocida: usa «igual» o «proporcional»"})
            mal += 1
            continue
        var = loc.get(der.get("variable", ""), None)
        just = der.get("justificacion", [])
        filas = []
        try:
            exprs = [_parse(p, loc) for p in pasos]
        except Exception as e:  # noqa: BLE001
            res.append({"nombre": der.get("nombre"), "error": f"no se pudo leer un paso: {str(e)[:200]}"})
            mal += 1
            continue
        for k in range(1, len(exprs)):
            total += 1
            a, b = exprs[k - 1], exprs[k]
            try:
                if rel == "proporcional":
                    if var is None or _cero(a, []) == "si" or _cero(b, []) == "si":
                        veredicto = "indeciso"   # sin variable o con un paso nulo, «∝» no dice nada (sello: OK falso con 0)
                    else:
                        # Sin force=True: forzar potencias puede «probar» √(t²)∝t con t real (falso OK, sello 2026-11-26).
                        q = sp.simplify(sp.powsimp(sp.expand_power_exp(b / a)))
                        if var not in a.free_symbols or var not in b.free_symbols:
                            veredicto, nota = "indeciso", "la variable de «∝» no aparece libre en los dos pasos"
                            raise _Nota(nota)
                        if var not in q.free_symbols:
                            # constante en var, pero además debe ser finita y no nula (a*x ∝ x falla si a puede ser 0)
                            veredicto = "si" if (q.is_zero is False and q.is_finite is True) else "indeciso"
                        else:   # el cociente debe ser constante en var: q(var) - q(var0) == 0
                            v0 = sp.Symbol(var.name + "_0", **var.assumptions0)
                            veredicto = _cero(q - q.subs(var, v0), [var, v0])
                            if veredicto == "si" and not (q.is_zero is False and q.is_finite is True):
                                veredicto = "indeciso"   # misma exigencia que la rama hermana: cociente finito y no nulo (sello)
                else:
                    veredicto = _cero(sp.expand(b) - sp.expand(a), list(loc.values()))
            except _Nota as e:
                veredicto, nota = "indeciso", str(e)
            except Exception as e:  # noqa: BLE001  sympy puede fallar en expand/subs/división: se declara, no se cae (sello)
                veredicto, nota = "indeciso", f"sympy no pudo comparar: {str(e)[:120]}"
            else:
                nota = ""
            if rel == "proporcional" and veredicto == "indeciso" and not nota:
                nota = "el cociente no se probó constante, finito y no nulo bajo los supuestos declarados"
            estado = {"si": "OK", "no": "MAL", "indeciso": "NO_DECIDIDO"}[veredicto]
            if veredicto == "no":
                mal += 1
            elif veredicto == "indeciso":
                indecisos += 1
            filas.append({"paso": k, "de": pasos[k - 1][:160], "a": pasos[k][:160], "estado": estado,
                          "justificacion": just[k] if k < len(just) else "", **({"nota": nota} if nota else {})})
        res.append({"nombre": der.get("nombre"), "relacion": rel, "pasos": filas})
    return {"derivaciones": res, "total_pasos": total, "total_mal": mal, "total_no_decididos": indecisos}


def main() -> int:
    random.seed(20261126)
    try:
        if len(sys.argv) > 1:
            with open(sys.argv[1], encoding="utf-8") as fh:
                entrada = json.load(fh)
        else:
            entrada = json.load(sys.stdin)
        if not isinstance(entrada, dict):
            raise ValueError("la entrada debe ser un objeto JSON con «derivaciones»")
        r = revisar(entrada)
    except (OSError, ValueError) as e:
        r = {"error": str(e)[:300]}
    json.dump(r, sys.stdout, ensure_ascii=False, indent=1)
    return 2 if "error" in r else (1 if r.get("total_mal") else 0)


if __name__ == "__main__":
    sys.exit(main())
