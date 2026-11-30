"""Revisa que cada igualdad numérica escrita cuadre (A = B = C), de forma determinista.

Lee texto plano, markdown o LaTeX. Solo evalúa tramos puramente numéricos (fracciones, + - * /, potencias,
paréntesis, multiplicación implícita); todo tramo con letras, %, ≈ o desigualdades se salta. Devuelve los pares
consecutivos que no dan lo mismo, con tolerancia de redondeo según los decimales escritos.
Uso: python3 revisar_igualdades.py < {"texto": "..."}  o  python3 revisar_igualdades.py archivo.tex  (copia de pi-harness extensiones/auditar/aritmetica.py, spec 033)
"""
import json
import re
import sys
from fractions import Fraction

MAX_TEXTO = 2_000_000
MAX_MAL = 60
# Con decimales escritos hay redondeos que se arrastran de paso en paso (medido en 372 notas de estudio: hasta 0.3 %).
# Sin decimales la igualdad debe ser exacta. Un paso decimal mal por menos de 0.5 % no se detecta (límite declarado).
REL_DECIMALES = Fraction(5, 1000)
MAX_EXPONENTE = 64


def _sin_codigo(t: str) -> str:
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{(verbatim|lstlisting|minted)\}.*?\\end\{\1\}", " ", t, flags=re.S)
    t = re.sub(r"`[^`\n]*`", " ", t)
    t = re.sub(r"\\texttt\{[^{}]*\}", " ", t)
    return re.sub(r"(?m)(?<!\\)%.*$", "", t) if "\\begin{document}" in t or "\\documentclass" in t else t


def frases(texto: str) -> list[str]:
    """Trozos donde puede haber una cadena de igualdades: separa por renglón, ';', '\\\\', \\quad y ', '."""
    t = _sin_codigo(texto)
    t = t.replace("\\\\", "\n").replace("$$", "\n").replace("\\[", "\n").replace("\\]", "\n")
    t = re.sub(r"\\begin\{(align\*?|aligned|equation\*?)\}|\\end\{(align\*?|aligned|equation\*?)\}", "\n", t)
    t = re.sub(r"(?m)^\s*(?:[-*+]|\d+[.)])\s+", "", t)   # viñetas y listas numeradas de markdown: no son signo
    t = t.replace("&", " ")
    t = t.replace("$", " ")   # math inline y texto quedan en la misma frase: los tramos con letras se saltan solos
    partes = re.split(r"\n|;|\\q?quad|\\Rightarrow|⇒|→|,\s|\s[–—]\s|\.\s|\s(?:y|e|o|and|or)\s", t)   # «1/3 = 0.333 y 2/3 = 0.667» (sello)
    return [p for p in partes if "=" in p]


def _comas(s: str) -> str | None:
    """Coma decimal (español: 0{,}5, 3,14, 0,125) o de miles (11,128.9; 2{,}758{,}780). Revisión del sello.
    Miles: grupos de exactamente 3 dígitos tras un entero que no es 0, o varios grupos seguidos. Decimal: lo demás."""
    s = s.replace("{,}", ",")
    def num(m):
        ent, grupos = m.group(1), m.group(2).split(",")[1:]
        if len(grupos) >= 2 and all(len(g) == 3 for g in grupos[:-1]) and len(grupos[-1].split(".")[0]) == 3:
            return ent + "".join(grupos)
        if len(grupos) == 1:
            g = grupos[0]
            if len(g.split(".")[0]) == 3 and ent != "0" and "." in g or (len(g) == 3 and ent != "0"):
                return ent + g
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


def valor(t: str, lado: str) -> tuple[str, Fraction] | None:
    """Valor del tramo completo o, si trae prosa, de su cola numérica (lado izquierdo) o su cabeza (lado derecho).
    La parte tomada no puede quedar pegada a un operador: «x - 3 = 5» no se lee como «-3 = 5»."""
    e = a_expr(t)
    if e is not None:
        v = evalua(e)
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
        v = None if e is None else evalua(e)
        if v is not None:
            return s, v
    return None


def evalua(expr: str) -> Fraction | None:
    """Evalúa con un recorrido del AST: solo números, + - * / y potencias con exponente entero chico y base acotada.
    Revisión del sello: 2^64^64 o 10^{9*9*...} no pueden colgar el proceso."""
    import ast
    try:
        arbol = ast.parse(expr, mode="eval")
    except (SyntaxError, ValueError):
        return None

    def acotado(v):
        if max(abs(v.numerator).bit_length(), v.denominator.bit_length()) > 4000:
            raise ValueError("resultado fuera de tope")
        return v

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return Fraction(str(n.value))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = ev(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow):
                if b.denominator != 1 or abs(b) > MAX_EXPONENTE or max(abs(a.numerator), a.denominator) > 10 ** 12:
                    raise ValueError("potencia fuera de tope")
                return acotado(a ** int(b))
            for c in (a, b):   # suma, resta, producto y división multiplican numeradores y denominadores: tope previo (sello)
                if c.numerator.bit_length() + c.denominator.bit_length() > 2000:
                    raise ValueError("operando fuera de tope")
            if isinstance(n.op, ast.Add): return acotado(a + b)
            if isinstance(n.op, ast.Sub): return acotado(a - b)
            if isinstance(n.op, ast.Mult): return acotado(a * b)
            if isinstance(n.op, ast.Div): return acotado(a / b)
        raise ValueError("nodo no permitido")

    try:
        v = ev(arbol)
    except (ZeroDivisionError, ValueError, TypeError, OverflowError, RecursionError):
        return None
    # bit_length, no str(): desde Python 3.11 str() de un entero de más de 4300 dígitos lanza ValueError (sello)
    return None if max(abs(v.numerator).bit_length(), v.denominator.bit_length()) > 1000 else v   # < 1024: cabe en float (sello)


def _decimales(t: str) -> int | None:
    """Decimales escritos, con punto o coma decimal (3,14 · 0{,}333). La coma de miles NO cuenta (1,200,000): se normaliza
    con la misma regla que la evaluación (_comas) antes de contar (sello)."""
    n = _comas(t) or t
    d = [len(x) for x in re.findall(r"\d\.(\d+)", n)]
    return max(d) if d else None


def cuadra(t1: str, v1: Fraction, t2: str, v2: Fraction) -> bool:
    if v1 == v2:
        return True
    d = [x for x in (_decimales(t1), _decimales(t2)) if x is not None]
    if not d:
        return False
    tol = Fraction(6, 10) * Fraction(1, 10 ** min(d))   # redondeo del lado menos preciso (+ margen)
    rel = abs(v1 - v2) / max(abs(v1), abs(v2), Fraction(1, 10 ** 9))
    return abs(v1 - v2) <= tol or rel <= REL_DECIMALES


def _flotante(v: Fraction) -> float | str:
    try:
        return round(float(v), 6)
    except OverflowError:
        return f"~1e{len(str(abs(v.numerator))) - len(str(v.denominator))}"


def revisar(texto: str) -> dict:
    if len(texto) > MAX_TEXTO:
        return {"error": f"texto de {len(texto)} caracteres: más de {MAX_TEXTO}"}
    revisadas, mal = 0, []
    for f in frases(texto):
        tramos = re.split(r"(?<![<>!=:])=(?!=)", f)
        # «×1.05 = 542.35; −500 = 333.93»: operación encadenada sobre el resultado anterior, no una igualdad
        if tramos and re.fullmatch(r"\s*(?:[-−+*×÷/]|\\times|\\cdot)\s*\d[\d.,]*\s*", tramos[0]):
            tramos = tramos[1:]
        for i, (a, b) in enumerate(zip(tramos, tramos[1:])):
            va = valor(a, "izq") if i == 0 else (lambda e: None if e is None or evalua(e) is None else (a.strip(), evalua(e)))(a_expr(a))
            vb = valor(b, "der") if i == len(tramos) - 2 else (lambda e: None if e is None or evalua(e) is None else (b.strip(), evalua(e)))(a_expr(b))
            if va is None or vb is None:
                continue
            (t1, v1), (t2, v2) = va, vb
            revisadas += 1
            if not cuadra(t1, v1, t2, v2):
                mal.append({"igualdad": f"{t1} = {t2}"[:200], "izquierda": _flotante(v1), "derecha": _flotante(v2),
                            "contexto": f.strip()[:240]})
    return {"revisadas": revisadas, "mal": mal[:MAX_MAL], "total_mal": len(mal)}


def main() -> int:
    try:
        if len(sys.argv) > 1:
            with open(sys.argv[1], encoding="utf-8") as fh:
                r = revisar(fh.read())
        else:
            r = revisar(str(json.load(sys.stdin).get("texto") or ""))
    except (OSError, ValueError) as e:
        r = {"error": str(e)[:300]}
    json.dump(r, sys.stdout, ensure_ascii=False)
    return 2 if "error" in r else 0


if __name__ == "__main__":
    sys.exit(main())
