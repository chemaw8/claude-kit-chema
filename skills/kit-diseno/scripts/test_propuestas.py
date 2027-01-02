#!/usr/bin/env python3
"""python3 test_propuestas.py — la página donde la persona escoge, de verdad en un navegador, y la memoria de lo que escogió."""
import contextlib, io, json, os, sys, tempfile, time, unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import ojo, propuestas


class Base(unittest.TestCase):
    def setUp(self): t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name); p = mock.patch.object(propuestas, "GUSTO", self.d / "x/gusto.jsonl"); p.start(); self.addCleanup(p.stop)
    def dice(self, *a):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): propuestas.main([str(x) for x in a])
        return b.getvalue()
    def falla(self, *a):
        with self.assertRaises(SystemExit) as e: self.dice(*a)
        return str(e.exception.code)


class Gusto(Base):
    def test_sin_historia_lo_dice_y_propone_como_empezar(self): self.assertIn("Todavía no hay elecciones", self.dice("gusto", "pantalla"))

    def test_ordena_por_lo_que_escoge_de_lo_que_vio_primero_en_esa_pieza(self):
        self.dice("anotar", "pantalla", "--escogio", "suizo", "--entre", "minimal,suizo,premium"); self.dice("anotar", "pantalla", "--escogio", "suizo", "--entre", "suizo, calida", "--nota", "más aire")
        t = self.dice("anotar", "lamina", "--escogio", "minimal", "--entre", "minimal,premium"); self.assertIn("En «lamina»: minimal 1 de 1 · premium 0 de 1", t); self.assertIn("En todo: suizo 2 de 2 · minimal 1 de 2", t)
        self.assertIn("dijo: más aire", self.dice("gusto", "pantalla")); self.assertIn("En todo: suizo 2 de 2", self.dice("gusto"))

    def test_ninguna_tambien_cuenta_y_lo_que_no_vio_no(self):
        self.assertIn("minimal 0 de 1", self.dice("anotar", "tienda", "--escogio", "ninguna", "--entre", "minimal,premium")); self.assertIn("no está entre", self.falla("anotar", "tienda", "--escogio", "suizo", "--entre", "minimal,premium"))

    def test_un_renglon_roto_no_tira_lo_demas(self):
        self.dice("anotar", "pantalla", "--escogio", "suizo", "--entre", "suizo,minimal")
        with propuestas.GUSTO.open("a") as f: f.write("{a medias\n[1]\n{}\n")
        self.assertIn("suizo 1 de 1", self.dice("gusto"))


class Pagina(Base):
    def setUp(self):
        super().setUp(); self.ab = []
        for n, c in (("a", "#123456"), ("b", "#fedcba")): f = self.d / f"{n}.html"; f.write_text(f"<body style='margin:0;background:{c}'>{n}</body>"); self.ab.append(f)

    def test_pide_dos_que_existan(self):
        self.assertIn("al menos dos", self.falla("hacer", self.d / "e.html", "T", f"minimal={self.ab[0]}")); self.assertIn("no-hay.html", self.falla("hacer", self.d / "e.html", "T", f"minimal={self.ab[0]}", "premium=no-hay.html"))

    @unittest.skipUnless(ojo.navegador() or os.environ.get("CI"), "sin navegador")
    def test_se_escoge_sin_ver_cual_es_cual_y_llega_la_direccion(self):
        s = self.d / "sub/escoge.html"; t = self.dice("hacer", s, "Tablero <de prueba>", f"minimal={self.ab[0]}", f"premium={self.ab[1]}", "--ancho", 320, "--alto", 200); self.assertIn("1 minimal, 2 premium", t)
        h = s.read_text(); self.assertNotIn("premium", h); self.assertIn("Tablero &lt;de prueba&gt;", h); self.assertEqual(h.count("data:image/png;base64,"), 2)
        n = ojo.Navegador(ojo.navegador()); self.addCleanup(n.cierra); js = lambda c: n.pide("Runtime.evaluate", expression=c, returnByValue=True)["result"].get("value")
        n.pide("Page.navigate", url=s.as_uri()); fin = time.time() + 10
        while js("document.querySelectorAll('figure').length") != 2 and time.time() < fin: time.sleep(.1)
        self.assertEqual(js("[...document.querySelectorAll('figure img')].map((i)=>i.naturalWidth+'x'+i.naturalHeight).join()"), "320x200,320x200"); self.assertTrue(js("document.querySelector('#manda').disabled"))
        js("window.mesa={enviar:(x)=>window.salio=x};document.querySelector('[data-e=\"2\"]').click();document.querySelector('#nota').value=' con la letra de la 1 '"); self.assertEqual(js("document.querySelector('#manda').textContent"), "Sigue con la 2")
        js("document.querySelector('#manda').click()"); self.assertEqual(js("window.salio"), {"sigue": "2", "direccion": "premium", "cambia": "con la letra de la 1"}); self.assertIn("Mandado", js("document.querySelector('.pie').textContent"))


if __name__ == "__main__": unittest.main()
