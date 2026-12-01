"""Revisa que cada igualdad numérica escrita cuadre (A = B = C), de forma determinista.

Lee texto plano, markdown o LaTeX. Solo evalúa tramos puramente numéricos (fracciones, + - * /, potencias,
paréntesis, multiplicación implícita); todo tramo con letras, %, ≈ o desigualdades se salta. Devuelve los pares
consecutivos que no dan lo mismo, con tolerancia de redondeo según los decimales escritos.
Uso: python3 revisar_igualdades.py [--dinero] < {"texto": "...", "dinero": false}  o  python3 revisar_igualdades.py [--dinero] archivo.tex
Copia de la canónica: pi-harness extensiones/auditar/aritmetica.py (spec 033, commit 998f9cf). Se corrige allá y se copia.
--dinero: los números con hasta 2 decimales son exactos (precio × cantidad al centavo).
"""
from __future__ import annotations

import json
import re
import sys
from fractions import Fraction

MAX_TEXTO = 2_000_000
MAX_MAL = 60
MAX_EXPONENTE = 64


def _sin_codigo(t: str) -> str:
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{(verbatim|lstlisting|minted)\}.*?\\end\{\1\}", " ", t, flags=re.S)
    t = re.sub(r"`[^`\n]*`", " ", t)
    t = re.sub(r"\\texttt\{[^{}]*\}", " ", t)
    return re.sub(r"(?m)(?<!\\)%.*$", "", t) if "\\begin{document}" in t or "\\documentclass" in t else t


def frases(texto: str) -> list[tuple[str, bool]]:
    """Trozos donde puede haber una cadena de igualdades: separa por renglón, ';', '\\\\', \\quad, ', ' e «y/e/o».
    Devuelve (trozo, continuación): continuación = no es el primer trozo con «=» de su renglón (council: «-3 = 2» solo
    en su renglón es una igualdad, no una operación encadenada sobre el resultado anterior)."""
    t = _sin_codigo(texto)
    t = t.replace("\\\\", "\n").replace("$$", "\n").replace("\\[", "\n").replace("\\]", "\n")
    t = re.sub(r"\\begin\{(align\*?|aligned|equation\*?)\}|\\end\{(align\*?|aligned|equation\*?)\}", "\n", t)
    t = re.sub(r"(?m)^\s*(?:[-*+]|\d+[.)])\s+", "", t)   # viñetas y listas numeradas de markdown: no son signo
    t = t.replace("&", " ")
    t = t.replace("$", " ")   # math inline y texto quedan en la misma frase: los tramos con letras se saltan solos
    out, previa = [], False   # previa: el renglón inmediato anterior traía una igualdad → «−500 = 69.47» abajo la continúa
    for renglon in t.split("\n"):
        if not renglon.strip():
            previa = False   # un párrafo en blanco corta la cadena de pasos (sello)
            continue
        partes = [p for p in re.split(r";|\\q?quad|\\Rightarrow|⇒|→|,\s|\s[–—]\s|\.\s|\s(?:y|e|o|and|or)\s", renglon) if "=" in p]
        out += [(p, i > 0 or previa) for i, p in enumerate(partes)]   # «1/3 = 0.333 y 2/3 = 0.667» (sello)
        previa = bool(partes)
    return out


_MILES = [False]   # modo dinero: «1,200» son miles (convención de montos en México); lo fija revisar()


def _comas(s: str) -> str | None:
    """Coma decimal (español: 0{,}5, 3,14, 0,125) o de miles (11,128.9; 2{,}758{,}780). Revisión del sello.
    Miles: varios grupos de 3 (2,758,780) o un grupo de 3 seguido de punto decimal (11,128.9). Un solo grupo de 3
    sin punto (1,125) es ambiguo: no se evalúa (sale en `saltadas`). Decimal: lo demás (3,14 · 0,125 · 0{,}5)."""
    s = s.replace("{,}", ",")
    def num(m):
        ent, grupos = m.group(1), m.group(2).split(",")[1:]
        if len(grupos) >= 2 and all(len(g) == 3 for g in grupos[:-1]) and len(grupos[-1].split(".")[0]) == 3:
            return ent + "".join(grupos)
        if len(grupos) == 1:
            g = grupos[0]
            if len(g.split(".")[0]) == 3 and ent != "0" and "." in g:
                return ent + g                         # 11,128.9: miles sin duda
            if len(g) == 3 and ent != "0":
                # 1,125: ¿miles o decimal? Ambigua → se salta y se reporta (council). En modo dinero no hay duda: miles (sello).
                return ent + g if _MILES[0] else None
            return None if "." in g else f"{ent}.{g}"
        return None
    out, pos = [], 0
    for m in re.finditer(r"(\d+)((?:,\d+(?:\.\d+)?)+)", s):
        r = num(m)
        if r is None:
            return None
        out.append(s[pos:m.start()] + r); pos = m.end()
    return "".join(out) + s[pos:]


_FRAC = re.compile(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")


def a_expr(s: str) -> str | None:
    s = s.strip().rstrip(".,:").strip()
    if not s or re.search(r"[%≈<>≤≥]|\\(approx|le|ge|leq|geq|sim|neq|pm)\b", s):
        return None
    if "_" in s or s.startswith("{"):   # subíndices: x_{(20)}, a_1 = 3 (no es aritmética)
        return None
    if re.fullmatch(r"\(\d+\)(\s*\+\s*\(\d+\))*", s):   # referencias a ecuaciones: (2)+(5)+(8)
        return None
    s = re.sub(r"\\(left|right|big|Big|bigg|Bigg)\b", "", s)
    s = re.sub(r"\\(,|;|!|\s)", " ", s).replace("~", " ")
    s = s.replace("\\cdot", "*").replace("\\times", "*").replace("·", "*").replace("×", "*").replace("÷", "/")
    s = s.replace("−", "-").replace("–", "-")
    if re.search(r"[(\[]\s*-?\d+(?:\.\d+)?\s*,\s*-?\d+(?:\.\d+)?(?:\s*,\s*-?\d+(?:\.\d+)?)*\s*[)\]]", s):
        return None   # vectores y pares: (1,2)·(2,1), [0,5]
    s = _comas(s)
    if s is None:
        return None
    s = re.sub(r"\\textbf\{([^{}]*)\}|\\mathbf\{([^{}]*)\}", lambda m: m.group(1) or m.group(2), s)
    for _ in range(8):
        n = _FRAC.sub(r"((\1)/(\2))", s)
        n = re.sub(r"\\[dt]?frac\s*(\d)\s*(\d)", r"((\1)/(\2))", n)
        n = re.sub(r"\\[dt]?frac\s*(\d)\s*\{([^{}]*)\}", r"((\1)/(\2))", n)
        n = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*(\d)", r"((\1)/(\2))", n)
        if n == s:
            break
        s = n
    s = re.sub(r"\^\s*\{([^{}]*)\}", r"**(\1)", s)
    s = re.sub(r"\^\s*(\d)", r"**\1", s)
    s = s.replace("{", "(").replace("}", ")").replace("[", "(").replace("]", ")")
    s = re.sub(r"(?<=\d) (?=\d{3}\b)", "", s)                 # 99 000
    s = s.strip()
    if not s or re.search(r"[^0-9+\-*/(). ]", s) or not re.search(r"\d", s):
        return None
    if re.search(r"\d\s+\d", s) or re.search(r"\d-\d+-\d", s):   # números sueltos o fechas 2026-11-26
        return None
    s = re.sub(r"\)\s*\(", ")*(", s)
    s = re.sub(r"(\d)\s*\(", r"\1*(", s)
    s = re.sub(r"\)\s*(\d)", r")*\1", s)
    return s


_PROSA = re.compile(r"(?:[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{2,}|[yoeauYOEAU])[:,]?")   # palabra de 2+ letras o conector (y, o, a); una letra suelta es variable
_OP = re.compile(r"^(?:[-−+*×÷/^=]|\\(?:cdot|times|div))$|[-−+*×÷/^(]$")


def valor(t: str, lado: str, exactos: int = 0) -> tuple[str, tuple[Fraction, Fraction, Fraction]] | None:
    """Valor del tramo completo o, si trae prosa, de su cola numérica (lado izquierdo) o su cabeza (lado derecho).
    La parte tomada no puede quedar pegada a un operador: «x - 3 = 5» no se lee como «-3 = 5»."""
    e = a_expr(t)
    if e is not None:
        v = intervalo(e, exactos)
        return None if v is None else (t.strip(), v)
    w = t.split()
    rangos = [range(1, len(w))] if lado == "izq" else [range(len(w) - 1, 0, -1)]
    for k in rangos[0]:
        parte, vecino = (w[k:], w[k - 1]) if lado == "izq" else (w[:k], w[k])
        if not _PROSA.fullmatch(vecino) or re.match(r"^[-−+*×÷/^]", parte[0]) or re.search(r"[-−+*×÷/^(]$", parte[-1]):
            continue   # solo se separa de PROSA llana: junto a símbolos o LaTeX es un pedazo de fórmula (x̄ ± 1.96·0.3)
        s = " ".join(parte)
        if lado == "izq" and not re.search(r"\d\s*(?:[-−+*×÷/^(]|\\(?:frac|cdot|times))|\\frac", s):
            continue   # sacado de la prosa, el lado izquierdo debe ser una cuenta: «Paso 2 = 4 archivos» es etiqueta (sello)
        e = a_expr(s)
        v = None if e is None else intervalo(e, exactos)
        if v is not None:
            return s, v
    return None


def evalua(expr: str) -> Fraction | None:
    """Valor exacto (centro) de la expresión, o None si no se puede o se sale de los topes."""
    r = intervalo(expr)
    return None if r is None else r[0]


def intervalo(expr: str, exactos: int = 0) -> tuple[Fraction, Fraction, Fraction] | None:
    """(centro, mínimo, máximo) con aritmética de intervalos: un número escrito con k > `exactos` decimales vale
    ±½·10^-k (pudo venir redondeado); con k <= `exactos` es exacto (0 = solo enteros; 2 = modo dinero). Solo números, + - * / y potencias con exponente entero chico.
    Recorre el AST (nada de eval): 2^64^64 o 10^{9*9*...} no pueden colgar el proceso (sello)."""
    import ast
    try:
        arbol = ast.parse(expr, mode="eval")
    except (SyntaxError, ValueError):
        return None
    def acotado(v):
        if max(abs(v.numerator).bit_length(), v.denominator.bit_length()) > 4000:
            raise ValueError("resultado fuera de tope")
        return v
    def ext(vals):
        return min(vals), max(vals)
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            txt = ast.get_source_segment(expr, n) or str(n.value)
            v = Fraction(txt)
            k = len(txt.split(".")[1]) if "." in txt else 0
            # Modo pasos (defecto): todo decimal pudo venir redondeado (95.45, 0.2398) y vale ±½·10^-k. Modo dinero: hasta
            # 2 decimales es precio/monto exacto, así cantidad × precio no hereda margen (12.34 × 1000 = 12,345 se marca).
            h = Fraction(1, 2 * 10 ** k) if k > exactos else Fraction(0)
            return v, v - h, v + h
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            c, lo, hi = ev(n.operand)
            return (-c, -hi, -lo) if isinstance(n.op, ast.USub) else (c, lo, hi)
        if isinstance(n, ast.BinOp):
            (ca, la, ha), (cb, lb, hb) = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow):
                if cb.denominator != 1 or lb != hb or abs(cb) > MAX_EXPONENTE or max(abs(ca.numerator), ca.denominator) > 10 ** 12:
                    raise ValueError("potencia fuera de tope")
                e = int(cb)
                if e < 0 and la <= 0 <= ha:
                    raise ZeroDivisionError
                cand = [la ** e, ha ** e] + ([Fraction(0)] if e > 0 and e % 2 == 0 and la <= 0 <= ha else [])
                lo, hi = ext(cand)
                return acotado(ca ** e), acotado(lo), acotado(hi)
            for x in (la, ha, lb, hb):   # suma, resta, producto y división multiplican numeradores y denominadores (sello)
                if abs(x.numerator).bit_length() + x.denominator.bit_length() > 2000:
                    raise ValueError("operando fuera de tope")
            if isinstance(n.op, ast.Add):
                return acotado(ca + cb), la + lb, ha + hb
            if isinstance(n.op, ast.Sub):
                return acotado(ca - cb), la - hb, ha - lb
            if isinstance(n.op, ast.Mult):
                lo, hi = ext([la * lb, la * hb, ha * lb, ha * hb])
                return acotado(ca * cb), acotado(lo), acotado(hi)
            if isinstance(n.op, ast.Div):
                if lb <= 0 <= hb:
                    if cb == 0:
                        raise ZeroDivisionError
                    return acotado(ca / cb), ca / cb, ca / cb   # divisor que podría ser 0 por redondeo: sin margen
                lo, hi = ext([la / lb, la / hb, ha / lb, ha / hb])
                return acotado(ca / cb), acotado(lo), acotado(hi)
        raise ValueError("nodo no permitido")
    try:
        c, lo, hi = ev(arbol)
    except (ZeroDivisionError, ValueError, TypeError, OverflowError, RecursionError):
        return None
    # bit_length, no str(): desde Python 3.11 str() de un entero de más de 4300 dígitos lanza ValueError (sello)
    if max(abs(c.numerator).bit_length(), c.denominator.bit_length()) > 1000:   # < 1024: cabe en float (sello)
        return None
    return c, lo, hi


def _resultado(tramo: str, v: tuple[Fraction, Fraction, Fraction], dinero: bool = False) -> tuple[Fraction, Fraction, Fraction]:
    """Un tramo que es UN número escrito es un resultado redondeado: se le da el margen de su último decimal.
    Modo pasos: ±1 con 2+ decimales (cubre truncar: 2/3 = 0.666); con 1 decimal basta su propio ±½.
    Modo dinero: ±½ en su último decimal y nada más (1,334.56 escrito 1,334.57 se marca; 100/7 = 14.3 pasa).
    Sin decimales: exacto, salvo montos de 100 o más (±0.5)."""
    e = a_expr(tramo)
    if e is None or not re.fullmatch(r"-?\d+(?:\.\d+)?", e.strip()):
        return v
    k = len(e.split(".")[1]) if "." in e else 0
    if k == 0:
        w = Fraction(1, 2) if abs(v[0]) >= 100 else Fraction(0)
    elif dinero:
        w = Fraction(1, 2 * 10 ** k) if k <= 2 else Fraction(0)   # con 3+ decimales ya trae su ±½ como literal
    else:
        w = Fraction(1, 10 ** k) if k >= 2 else Fraction(0)
    return v[0], v[1] - w, v[2] + w


def cuadra(i1: tuple[Fraction, Fraction, Fraction], i2: tuple[Fraction, Fraction, Fraction]) -> bool:
    """Cuadra si los dos intervalos se tocan: la diferencia cabe en el redondeo de lo escrito."""
    return i1[1] <= i2[2] and i2[1] <= i1[2]


def _flotante(v: Fraction) -> float | str:
    try:
        return round(float(v), 6)
    except OverflowError:
        return f"~1e{len(str(abs(v.numerator))) - len(str(v.denominator))}"


def _completo(t: str, exactos: int = 0):
    """Tramo intermedio de una cadena: debe ser numérico completo (sin recortar prosa)."""
    e = a_expr(t)
    v = None if e is None else intervalo(e, exactos)
    return None if v is None else (t.strip(), v)


def _es_literal(tramo: str) -> bool:
    e = a_expr(tramo)
    return e is not None and re.fullmatch(r"-?\d+(?:\.\d{1,2})?", e.strip()) is not None   # monto: hasta 2 decimales (sello)


def revisar(texto: str, dinero: bool = False) -> dict:
    """dinero=True: números con hasta 2 decimales son exactos (precios, montos); para entregables de finanzas.
    Devuelve también `saltadas`: igualdades con números que NO se pudieron evaluar (letras, coma ambigua, subíndices).
    «total_mal = 0» con muchas saltadas no es «verificado» (council 2026-11-26)."""
    exactos = 2 if dinero else 0
    _MILES[0] = dinero
    if len(texto) > MAX_TEXTO:
        return {"error": f"texto de {len(texto)} caracteres: más de {MAX_TEXTO}"}
    revisadas, total_mal, total_salt, mal, salt = 0, 0, 0, [], []
    for f, continuacion in frases(texto):
        tramos = re.split(r"(?<![<>!=:])=(?!=)", f)
        # Operación encadenada sobre el resultado anterior: «×1.05 = 542.35» siempre; «−500 = 333.93» solo si sigue a otra
        # cuenta en el mismo renglón. No es una igualdad.
        if tramos and (re.fullmatch(r"\s*(?:[*×÷/]|\\times|\\cdot|\\div)\s*\d[\d.,]*\s*", tramos[0])
                       or (continuacion and re.fullmatch(r"\s*[-−+]\s*\d[\d.,]*\s*", tramos[0]))):
            tramos = tramos[1:]
        for i, (a, b) in enumerate(zip(tramos, tramos[1:])):
            va = valor(a, "izq", exactos) if i == 0 else _completo(a, exactos)
            vb = valor(b, "der", exactos) if i == len(tramos) - 2 else _completo(b, exactos)
            if va is None or vb is None:
                if re.search(r"\d", a) and re.search(r"\d", b) and re.search(r"\d\s*$|\d[)}]*\s*$", a.strip()) is not None:
                    total_salt += 1
                    if len(salt) < MAX_MAL:
                        salt.append({"igualdad": f"{a.strip()[-80:]} = {b.strip()[:80]}", "contexto": f.strip()[:240]})
                continue
            (t1, v1), (t2, v2) = va, vb
            if not (dinero and _es_literal(t1) and _es_literal(t2)):   # dos montos escritos: exactos (10.00 = 10.01 se marca)
                v1, v2 = _resultado(t1, v1, dinero), _resultado(t2, v2, dinero)
            revisadas += 1
            if not cuadra(v1, v2):
                total_mal += 1
                if len(mal) < MAX_MAL:
                    mal.append({"igualdad": f"{t1} = {t2}"[:200], "izquierda": _flotante(v1[0]), "derecha": _flotante(v2[0]),
                                "contexto": f.strip()[:240]})
    return {"revisadas": revisadas, "mal": mal, "total_mal": total_mal, "saltadas": salt, "total_saltadas": total_salt}


def main() -> int:
    try:
        args = [a for a in sys.argv[1:] if a != "--dinero"]
        if args:
            with open(args[0], encoding="utf-8") as fh:
                r = revisar(fh.read(MAX_TEXTO + 1), dinero="--dinero" in sys.argv)   # tope antes de cargar todo (council)
        else:
            crudo = sys.stdin.read(4 * MAX_TEXTO + 1)
            if len(crudo) > 4 * MAX_TEXTO:
                raise ValueError(f"entrada de más de {4 * MAX_TEXTO} caracteres")
            e = json.loads(crudo)
            if not isinstance(e, dict):
                raise ValueError("la entrada debe ser un objeto JSON con «texto»")
            r = revisar(str(e.get("texto") or ""), dinero=e.get("dinero") is True or "--dinero" in sys.argv)
    except (OSError, ValueError) as e:
        r = {"error": str(e)[:300]}
    json.dump(r, sys.stdout, ensure_ascii=False)
    return 2 if "error" in r else 0


if __name__ == "__main__":
    sys.exit(main())
