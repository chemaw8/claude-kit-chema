import contextlib, io, os, sys, tempfile, unittest, urllib.error
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent)); import letra

CSS = b"""/* cyrillic */
@font-face { font-family: 'X'; font-weight: 400; src: url(https://fonts.gstatic.com/s/otra) format('woff2'); }
/* latin */
@font-face { font-family: 'X'; font-weight: 400; src: url(https://fonts.gstatic.com/s/una) format('woff2'); }
/* latin */
@font-face { font-family: 'X'; font-weight: 700; src: url(https://fonts.gstatic.com/s/una) format('woff2'); }"""


class Letra(unittest.TestCase):
    def setUp(self): self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.p = Path(self.t.name) / "a.html"

    def pon(self, html, *letras, baja=lambda u: CSS if "css2" in u else b"LETRA"):
        self.p.write_text(html)
        with mock.patch.object(letra, "baja", baja), contextlib.redirect_stdout(io.StringIO()): letra.pon(str(self.p), letras)
        return self.p.read_text()

    def test_una_letra_variable_va_una_vez_y_solo_el_alfabeto_latino(self):
        s = self.pon("<html><head><meta charset=utf-8><title>t</title></head><body>", "X:400,700"); self.assertEqual(s.count("@font-face"), 1); self.assertIn("font-weight:400 700", s); self.assertNotIn("otra", s); self.assertLess(s.index("</title>"), s.index('id="letras"')); self.assertLess(s.index('id="letras"'), s.index("</head>"))

    def test_repetir_cambia_las_letras_y_no_las_junta(self):
        s = self.pon(self.pon("<title>t</title><p>x", "X"), "X"); self.assertEqual(s.count('id="letras"'), 1)

    def test_el_juego_de_caracteres_queda_antes_que_la_letra(self):
        for h in ("<p>año", "<!doctype html><html lang=es><body><p>año", "<!doctype html><p>año", "<meta charset=utf-8><title>t</title><p>año", "<title>t</title><meta charset='utf-8'><p>año"):
            s = self.pon(h, "X"); self.assertLess(s.index("charset"), s.index("<style"), h); self.assertLess(s.index("</style>"), s.index("<p>año")); self.assertTrue(s.startswith("<!doctype html>") if "doctype" in h else True)

    def test_si_no_la_hay_o_no_hay_red_lo_dice_y_no_toca_la_pagina(self):
        for e, dice in ((urllib.error.HTTPError("u", 400, "x", {}, io.BytesIO()), "no tiene"), (urllib.error.URLError("sin red"), "fc-list")):
            def baja(u, e=e): raise e
            self.addCleanup(e.close) if isinstance(e, urllib.error.HTTPError) else None
            with self.assertRaises(SystemExit) as c: self.pon("<title>t</title>", "X", baja=baja)
            self.assertIn(dice, str(c.exception)); self.assertEqual(self.p.read_text(), "<title>t</title>")

    def test_dos_titulos_no_ven_las_mismas_letras(self):
        vistas = []
        with mock.patch.object(letra, "caras", lambda f: vistas[-1].append(f) or ""), mock.patch.object(letra.subprocess, "run"), mock.patch.object(letra.shutil, "which", lambda _: "/bin/true"), contextlib.redirect_stdout(io.StringIO()):
            for t in ("Riego", "Riego", "Cotizaciones"): vistas.append([]); letra.prueba(t, [], None, str(self.p))
        self.assertEqual(vistas[0], vistas[1]); self.assertLess(len(set(vistas[0]) & set(vistas[2])), 22); self.assertEqual(len(vistas[0]), 30)

    def test_dice_la_licencia_y_ninguna_voz_trae_de_las_que_piden_mas(self):
        s = self.pon("<title>t</title>", "Bevan", "Ultra"); self.assertIn("Bevan: SIL Open Font License", s); self.assertIn("Ultra: Apache 2.0", s)
        self.assertEqual([f for _, fs in letra.VOCES.values() for f in fs.split(";") if f.partition(":")[0].lower().replace(" ", "") in letra.APACHE], [])

    def test_si_la_red_se_cae_a_la_mitad_no_toca_la_pagina(self):
        def baja(u):
            if "css2" in u: return CSS
            raise urllib.error.URLError("se cayó")
        with self.assertRaises(SystemExit) as c: self.pon("<title>t</title>", "X", baja=baja)
        self.assertIn("fc-list", str(c.exception)); self.assertEqual(self.p.read_text(), "<title>t</title>")

    def test_voz_que_no_existe(self):
        with self.assertRaises(SystemExit) as c: letra.prueba("t", ["zz"], None, "x.png")
        self.assertIn("madera", str(c.exception))


if __name__ == "__main__": unittest.main()
