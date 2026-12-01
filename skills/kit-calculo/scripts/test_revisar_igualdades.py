"""Pruebas de revisar_igualdades.py. Caso raíz: errata real 233/64 en un desarrollo (2026-11-26)."""
import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revisar_igualdades as A  # noqa: E402


def mal(t):
    return [m["igualdad"] for m in A.revisar(t)["mal"]]


class Detecta(unittest.TestCase):
    def test_errata_raiz_latex(self):
        t = r"$\E[\mu(\beta)^2]=\frac58(4)+\frac38(2.25)=\frac{233}{64}$, \ $a=\frac{233}{64}-\left(\frac{29}{16}\right)^2=\frac{15}{256}$"
        r = mal(t)
        self.assertEqual(len(r), 2)            # el paso mal y la resta que tampoco cuadra con 233/64
        self.assertIn("233", r[0])

    def test_corregida_no_marca(self):
        t = r"$\E[\mu^2]=\frac58(4)+\frac38(2.25)=\frac52+\frac{27}{32}=\frac{107}{32}$, $a=\frac{107}{32}-\left(\frac{29}{16}\right)^2=\frac{856-841}{256}=\frac{15}{256}$"
        r = A.revisar(t)
        self.assertEqual(r["mal"], [])
        self.assertEqual(r["revisadas"], 4)

    def test_texto_plano(self):
        self.assertEqual(len(mal("La suma da 3/8 + 1/8 = 0.6 y luego seguimos.")), 1)
        self.assertEqual(mal("La suma da 3/8 + 1/8 = 0.5 y luego seguimos."), [])

    def test_multiplicacion_implicita_y_cdot(self):
        r = A.revisar(r"$0.5(130)+0.5(100)=115$ y $2\cdot 3^{2}=18$")
        self.assertEqual((r["revisadas"], r["mal"]), (2, []))
        self.assertEqual(len(mal(r"$2\cdot 3^{2}=12$")), 1)

    def test_miles_con_coma_y_espacio(self):
        for ok in ("Total: 1696.2 + 7143.6 + 2289.1 = 11,128.9", r"$\frac{5/2}{157/39600}=\frac{99\,000}{157}$"):
            r = A.revisar(ok)
            self.assertEqual((r["revisadas"], r["mal"]), (1, []), ok)   # que de verdad se evalúe, no que se salte (sello)


class NoMarca(unittest.TestCase):
    def test_redondeo_legitimo(self):
        r = A.revisar("1/3 = 0.333 y 2/3 = 0.6667 y 135/563 = 0.2398")
        self.assertEqual((r["revisadas"], r["mal"]), (3, []))

    def test_redondeo_arrastrado_menor_a_medio_por_ciento(self):
        r = A.revisar("-0.5 + 2 + 1.071 - 1.633 = 0.939")
        self.assertEqual((r["revisadas"], r["mal"]), (1, []))

    def test_sin_decimales_debe_ser_exacto(self):
        self.assertEqual(len(mal("214/64 = 3")), 1)

    def test_fechas_codigo_letras_y_aproximados(self):
        t = "Estado al 2026-11-26 = v1\n```python\nx = 3 - 1 = 7\n```\n`a = 2 = 3`\nk = v/a = 4\n0.2779 ≈ 0.3"
        self.assertEqual(A.revisar(t)["mal"], [])

    def test_vinetas_y_referencias(self):
        self.assertEqual(mal("- 75 = 65 + 10\n(2)+(5)+(8) = 12.5+72.2+31.5"), [])

    def test_operacion_encadenada(self):
        self.assertEqual(mal(r"$\times1.05=833.93040$; $-500=333.93040$; $\div0.5=667.8608$"), [])

    def test_subindices(self):
        self.assertEqual(mal(r"Con ellas hay 30 datos y $x_{(20)}=11.5$ y $a_1 = 3$"), [])

    def test_prosa_junto_a_formula_no_se_recorta(self):
        self.assertEqual(mal(r"$\bar x \pm 1.960 \times 0.3 = 7.4 \pm 0.588$"), [])

    def test_etiquetas_no_son_igualdades(self):
        self.assertEqual(mal("Paso 2 = 4 archivos y Opción 1 = 3 horas"), [])

    def test_dinero_cuadra_al_centavo(self):
        d = lambda s: A.revisar(s, dinero=True)["total_mal"]
        self.assertEqual(d("1,234.56 + 100.00 = 1,340.00"), 1)
        self.assertEqual(d("1,234.56 + 100.00 = 1,334.57"), 1)     # un centavo
        self.assertEqual(d("12.34 * 1000 = 12,340.01"), 1)
        self.assertEqual(d("1,234.56 + 100.00 = 1,334.56"), 0)
        self.assertEqual(d("100/7 = 14.3"), 0)                     # redondeo legítimo a 1 decimal
        self.assertEqual(d("100/7 = 14.29"), 0)
        self.assertEqual(len(mal("1,234.56 + 100.00 = 1,340.00")), 1)   # también en modo pasos

    def test_truncado_pasa(self):
        for ok in ("2/3 = 0.666", "1/7 = 0.142", "2/3 = 0.667"):
            self.assertEqual(mal(ok), [], ok)

    def test_cantidad_por_precio_al_centavo_en_modo_dinero(self):
        self.assertEqual(A.revisar("12.34 * 1000 = 12345", dinero=True)["total_mal"], 1)
        self.assertEqual(A.revisar("12.34 * 1000 = 12,340.00", dinero=True)["mal"], [])
        self.assertEqual(A.revisar("12.34 * 1000 = 12345")["mal"], [])   # en modo pasos 12.34 pudo ser redondeo (límite)

    def test_pasos_redondeados_en_modo_pasos(self):
        self.assertEqual(mal("0.50(20)+0.90(30.69-20) = 10+9.62"), [])
        self.assertEqual(A.revisar("0.50(20)+0.90(30.69-20) = 10+9.62", dinero=True)["total_mal"], 1)   # por eso hay dos modos

    def test_cadena_false_no_activa_dinero(self):
        import json, subprocess, os
        aqui = os.path.dirname(os.path.abspath(__file__))
        sal = subprocess.run([sys.executable, os.path.join(aqui, A.__name__ + ".py")], input=json.dumps({"texto": "12.34 * 1000 = 12345", "dinero": "false"}),
                             capture_output=True, text=True)
        self.assertEqual(json.loads(sal.stdout)["total_mal"], 0)

    def test_desigualdades(self):
        self.assertEqual(mal("0.0018 <= 5.99 y 2 != 3 y x == 4"), [])


class CambioDeEscala(unittest.TestCase):
    def test_miles_mezclados_se_avisan(self):
        self.assertEqual(len(mal(r"857.34 + 1361.17 + 540.27 = 2{,}758{,}780")), 1)


class Limites(unittest.TestCase):
    def test_potencias_gigantes_no_se_evaluan(self):
        import time
        t0 = time.time()
        self.assertEqual(mal(r"$10^{10^{10}}=1$ y $2^{100000}=3$ y $2^{10}=1024$"), [])
        self.assertLess(time.time() - t0, 1)
        self.assertEqual(len(mal(r"$2^{10}=1000$")), 1)

    def test_potencias_encadenadas_o_con_cuenta(self):
        import time
        t0 = time.time()
        self.assertEqual(mal("2^64^64=1 y $10^{9*9*9*9*9*9*9*9*9*9}=1$"), [])
        self.assertLess(time.time() - t0, 1)

    def test_coma_decimal_en_espanol(self):
        for ok in (r"$\frac12=0{,}5$", "1/8 = 0,125", "22/7 = 3,14", "1/3 = 0,333", r"$\frac13=0{,}333$"):
            r = A.revisar(ok)
            self.assertEqual((r["revisadas"], r["mal"]), (1, []), ok)
        self.assertEqual(len(mal(r"$\frac12=0{,}6$")), 1)
        r = A.revisar("1,200.00 + 800 = 2,000.00 y 2{,}758{,}780 + 20 = 2{,}758{,}800")
        self.assertEqual((r["revisadas"], r["mal"]), (2, []))

    def test_coma_ambigua_se_salta_y_se_reporta(self):   # council: 9/8 = 1,125 es correcto con coma decimal
        r = A.revisar("9/8 = 1,125")
        self.assertEqual((r["mal"], r["total_saltadas"]), ([], 1))
        r = A.revisar("1,200 + 800 = 2,000")
        self.assertEqual((r["mal"], r["total_saltadas"]), ([], 1))

    def test_vectores(self):
        self.assertEqual(mal(r"$b_{13} = (1,2)\cdot(2,1) = 2 + 2 = 4$"), [])

    def test_producto_de_potencias_enormes_no_tumba(self):
        r = A.revisar("$" + "(10^{12})^{64}" * 8 + "=1$\nLuego 1/8 = 0.6")
        self.assertEqual(r["total_mal"], 1)   # se salta la gigante y sigue revisando lo demás

    def test_division_y_suma_encadenadas_no_cuelgan(self):
        import time
        t0 = time.time()
        A.revisar("$" + "(10^{12})^{64}/" * 2000 + "1=1$")
        A.revisar("$" + "+".join(f"1/{p}" for p in range(2, 3000)) + "=1$")
        self.assertLess(time.time() - t0, 3)

    def test_comas_de_miles_no_aflojan_la_tolerancia(self):
        self.assertEqual(len(mal("1,200,000.00 + 800,000.00 = 2,005,000.00")), 1)
        self.assertEqual(len(mal("1200000 + 800000 = 2005000")), 1)

    def test_valor_grande_que_no_cabe_en_float_no_tumba(self):
        A.revisar(r"$(10^{12})^{30}=1$")
        A.revisar(r"$(10^{12})^{25}=1$")

    def test_lo_saltado_se_reporta(self):   # council: total_mal = 0 no es «verificado»
        r = A.revisar(r"$\sqrt{4}=2$ y luego $3/8 + 1/8 = 0.5$")
        self.assertEqual((r["revisadas"], r["total_mal"], r["total_saltadas"]), (1, 0, 1))
        self.assertIn("2", r["saltadas"][0]["igualdad"])

    def test_signo_solo_en_su_renglon_es_igualdad(self):   # council: «-3 = 2» no es operación encadenada
        self.assertEqual(len(mal("-3 = 2")), 1)
        self.assertEqual(mal(r"$\times1.05=833.93040$; $-500=333.93040$"), [])

    def test_operacion_encadenada_en_el_renglon_de_abajo(self):   # sello
        self.assertEqual(mal("542.35 × 1.05 = 569.47\n−500 = 69.47"), [])
        self.assertEqual(len(mal("Primero esto.\n\n-3 = 2")), 1)
        self.assertEqual(len(mal("1 + 1 = 2\n\n-3 = 2")), 1)   # párrafo en blanco corta la continuación (sello)

    def test_en_dinero_la_coma_de_tres_son_miles(self):   # sello: 1,200 + 800 = 2,100 debe marcarse con montos
        self.assertEqual(A.revisar("1,200 + 800 = 2,100", dinero=True)["total_mal"], 1)
        self.assertEqual(A.revisar("1,200 + 800 = 2,000", dinero=True)["total_mal"], 0)

    def test_dos_montos_escritos_son_exactos_en_dinero(self):   # council: 10.00 = 10.01
        self.assertEqual(A.revisar("10.00 = 10.01", dinero=True)["total_mal"], 1)
        self.assertEqual(A.revisar("100/7 = 14.29", dinero=True)["total_mal"], 0)
        self.assertEqual(A.revisar("33.333 = 33.33", dinero=True)["total_mal"], 0)   # redondeo a centavos (sello)

    def test_texto_enorme(self):
        self.assertIn("error", A.revisar("1=1\n" * (A.MAX_TEXTO // 4 + 10)))


if __name__ == "__main__":
    unittest.main()
