"""Pruebas de verificar_pasos.py con desarrollos reales de estadística bayesiana y credibilidad.
Corre con: uv run --with sympy python test_verificar_pasos.py   (sin sympy se salta, no falla)."""
import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import sympy  # noqa: F401
    import verificar_pasos as V
except ImportError:
    V = None


def estados(r):
    return [p["estado"].split(" ")[0] for d in r["derivaciones"] for p in d.get("pasos", [])]


@unittest.skipIf(V is None, "sin sympy (verificar.sh lo corre con uv si está)")
class Derivaciones(unittest.TestCase):
    def setUp(self):
        import random
        random.seed(20261126)   # muestras reproducibles (sello)

    def test_z_de_buhlmann(self):
        r = V.revisar({"simbolos": {"a": "positive", "v": "positive", "n": "positive"},
                       "derivaciones": [{"nombre": "Z", "pasos": ["a/(a + v/n)", "n*a/(n*a + v)", "n/(n + v/a)"]}]})
        self.assertEqual(estados(r), ["OK", "OK"])

    def test_errata_raiz_detectada_simbolicamente(self):
        # E[mu^2] = 5/8*(6/3)^2 + 3/8*(6/4)^2 ; escrito 233/64 (mal), correcto 107/32
        r = V.revisar({"derivaciones": [{"nombre": "E[mu^2]", "pasos": ["Rational(5,8)*(6/Integer(3))**2 + Rational(3,8)*(6/Integer(4))**2", "Rational(233,64)"]}]})
        self.assertEqual(r["total_mal"], 1)
        r = V.revisar({"derivaciones": [{"nombre": "E[mu^2]", "pasos": ["Rational(5,8)*(6/Integer(3))**2 + Rational(3,8)*(6/Integer(4))**2", "Rational(5,2)+Rational(27,32)", "Rational(107,32)"]}]})
        self.assertEqual(r["total_mal"], 0)

    def test_posterior_proporcional_poisson_gamma(self):
        r = V.revisar({"simbolos": {"theta": "positive", "alpha": "positive", "beta": "positive", "s": "positive", "n": "positive"},
                       "derivaciones": [{"nombre": "posterior", "relacion": "proporcional", "variable": "theta",
                                         "pasos": ["theta**s*exp(-n*theta)/factorial(s) * beta**alpha*theta**(alpha-1)*exp(-beta*theta)/gamma(alpha)",
                                                   "theta**(alpha+s-1)*exp(-(beta+n)*theta)"]}]})
        self.assertEqual(estados(r), ["OK"])

    def test_posterior_proporcional_mal(self):
        r = V.revisar({"simbolos": {"theta": "positive", "alpha": "positive", "beta": "positive", "s": "positive", "n": "positive"},
                       "derivaciones": [{"nombre": "posterior mal", "relacion": "proporcional", "variable": "theta",
                                         "pasos": ["theta**s*exp(-n*theta) * theta**(alpha-1)*exp(-beta*theta)",
                                                   "theta**(alpha+s)*exp(-(beta+n)*theta)"]}]})   # exponente de más
        self.assertEqual(r["total_mal"], 1)

    def test_integral_gamma(self):
        r = V.revisar({"simbolos": {"x": "positive", "a": "positive", "b": "positive"},
                       "derivaciones": [{"nombre": "media Gamma", "pasos": [
                           "Integral(x * b**a*x**(a-1)*exp(-b*x)/gamma(a), (x, 0, oo))", "a/b"]}]})
        self.assertEqual(estados(r), ["OK"])   # sympy cierra la integral; una versión que no pudiera daría NO_DECIDIDO, nunca OK falso
        self.assertEqual(r["total_mal"], 0)

    def test_varianza_total(self):
        # Var(X) = E[v(θ)] + Var(μ(θ)) con X|θ ~ Gamma(β_j, escala θ), θ ~ Exp(media λ)
        r = V.revisar({"simbolos": {"b": "positive", "lam": "positive"},
                       "derivaciones": [{"nombre": "Var X_j", "pasos": ["b*2*lam**2 + b**2*(2*lam**2 - lam**2)", "2*b*lam**2 + b**2*lam**2"]}]})
        self.assertEqual(estados(r), ["OK"])

    def test_paso_mal_simbolico(self):
        r = V.revisar({"simbolos": {"a": "positive", "v": "positive", "n": "positive"},
                       "derivaciones": [{"nombre": "Z mal", "pasos": ["a/(a + v/n)", "n/(n + a/v)"]}]})
        self.assertEqual(r["total_mal"], 1)

    def test_proporcional_no_da_ok_falso_con_valor_absoluto(self):   # sello: powsimp(force) «probaba» √(t²) ∝ t
        r = V.revisar({"simbolos": {"t": "real", "x": "real"},
                       "derivaciones": [{"nombre": "abs", "relacion": "proporcional", "variable": "t", "pasos": ["sqrt(t**2)*exp(x)", "t"]}]})
        self.assertEqual(r["total_mal"], 1)
        r = V.revisar({"simbolos": {"t": "positive", "x": "real"},
                       "derivaciones": [{"nombre": "abs+", "relacion": "proporcional", "variable": "t", "pasos": ["sqrt(t**2)*exp(x)", "t"]}]})
        self.assertEqual(estados(r), ["OK"])   # con t > 0 sí es proporcional

    def test_proporcional_con_paso_nulo_no_es_ok(self):   # sello
        r = V.revisar({"simbolos": {"t": "positive"},
                       "derivaciones": [{"nombre": "cero", "relacion": "proporcional", "variable": "t", "pasos": ["0*t", "t**2"]}]})
        self.assertEqual(estados(r), ["NO_DECIDIDO"])

    def test_council_falsos_ok(self):   # PR #125: ninguno de estos puede salir OK
        casos = [
            ({"x": "real"}, "igual", None, ["Max(0, x - 14)", "0"]),
            ({"x": "real"}, "igual", None, ["x", "x + x/10**15"]),
            ({"n": "integer"}, "igual", None, ["Abs(n)", "n"]),
            ({"t": "positive", "y": "real"}, "proporcional", "t", ["exp(y)", "(1 + t/10**15)*exp(y)"]),
            ({"t": "positive", "theta": "positive"}, "proporcional", "theta", ["t**2", "t**3"]),
            ({"x": "positive", "a": "real"}, "proporcional", "x", ["a*x", "x"]),
        ]
        for sim, rel, var, pasos in casos:
            d = {"nombre": str(pasos), "relacion": rel, "pasos": pasos}
            if var:
                d["variable"] = var
            r = V.revisar({"simbolos": sim, "derivaciones": [d]})
            self.assertNotEqual(r["derivaciones"][0]["pasos"][0]["estado"], "OK", pasos)

    def test_nombres_que_chocan_con_sympy_son_variables(self):   # sello: beta, gamma, N, S
        r = V.revisar({"simbolos": {"theta": "positive", "alpha": "positive", "beta": "positive", "s": "nonnegative", "n": "positive"},
                       "derivaciones": [{"nombre": "núcleo", "relacion": "proporcional", "variable": "theta",
                                         "pasos": ["theta**s*exp(-n*theta) * theta**(alpha-1)*exp(-beta*theta)/gamma(alpha)",
                                                   "theta**(alpha+s-1)*exp(-(beta+n)*theta)"]}]})
        self.assertEqual(estados(r), ["OK"])
        r = V.revisar({"derivaciones": [{"nombre": "sin declarar", "pasos": ["N*S + gamma", "S*N + gamma"]}]})
        self.assertEqual(estados(r), ["OK"])   # N, S, gamma sin «(» son variables, no funciones

    def test_constantes_casi_iguales_no_son_ok(self):   # sello: |d| < 1e-20 contaba como igualdad
        r = V.revisar({"derivaciones": [{"nombre": "casi", "pasos": ["Rational(1,3)", "Rational(1,3) + Rational(1, 10**25)"]}]})
        self.assertEqual(r["total_mal"], 1)
        r = V.revisar({"derivaciones": [{"nombre": "pi", "pasos": ["4*atan(1)", "pi"]}]})
        self.assertEqual(estados(r), ["OK"])

    def test_relacion_desconocida_es_error(self):
        r = V.revisar({"simbolos": {"t": "positive"}, "derivaciones": [{"nombre": "x", "relacion": "proporcinal", "variable": "t", "pasos": ["2*t", "t"]}]})
        self.assertEqual(r["total_mal"], 1)
        self.assertIn("desconocida", r["derivaciones"][0]["error"])

    def test_paso_ilegible_cuenta_como_mal(self):
        r = V.revisar({"derivaciones": [{"nombre": "x", "pasos": ["a +* b", "c"]}]})
        self.assertEqual(r["total_mal"], 1)


if __name__ == "__main__":
    unittest.main()
