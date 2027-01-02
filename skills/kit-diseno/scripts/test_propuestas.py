#!/usr/bin/env python3
"""python3 test_propuestas.py — la página donde la persona escoge, de verdad en un navegador, y la memoria de lo que escogió."""
import contextlib, io, json, os, struct, sys, tempfile, time, unittest, zlib
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import ojo, propuestas


class Base(unittest.TestCase):
    def setUp(self): t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name); p = mock.patch.object(propuestas, "GUSTO", self.d / "x/gusto"); p.start(); self.addCleanup(p.stop)
    def dice(self, *a):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): propuestas.main([str(x) for x in a])
        return b.getvalue()
    def falla(self, *a):
        with self.assertRaises(SystemExit) as e: self.dice(*a)
        return str(e.exception.code)


def png(c, w=40, h=25):
    """Un PNG de verdad, de un solo color."""
    b = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d)); return b"\x89PNG\r\n\x1a\n" + b(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + b(b"IDAT", zlib.compress((b"\0" + bytes(c) * w) * h)) + b(b"IEND", b"")


@unittest.skipUnless(ojo.navegador() or os.environ.get("CI"), "sin navegador")
class Gusto(Base):
    def hojas(self, t): return [Path(x.strip()) for x in t.splitlines() if x.strip().endswith(".png")]
    def medida(self, f): return struct.unpack(">II", f.read_bytes()[16:24])

    def test_de_la_pagina_a_la_memoria_y_de_ahi_a_la_hoja(self):
        for n, c in (("a", "#123456"), ("b", "#fedcba"), ("c", "#00aa00")): (self.d / f"{n}.html").write_text(f"<body style='margin:0;background:{c}'>")
        e = self.d / "escoge.html"; self.dice("hacer", e, "Qué resurtir N=[1]", *(f"{i}={self.d / n}.html" for i, n in (("anaquel", "a"), ("cifra", "b"), ("señal", "c"))), "--ancho", 320, "--alto", 200)
        self.assertIn("Anotado: señal", self.dice("anotar", "pantalla", e, "--escogio", "3", "--nota", "más aire")); x = json.loads((propuestas.GUSTO / "elecciones.jsonl").read_text()); self.assertEqual((x["pieza"], x["titulo"], x["escogio"], x["dejo"], x["nota"]), ("pantalla", "Qué resurtir N=[1]", {"3": "señal"}, {"1": "anaquel", "2": "cifra"}, "más aire"))
        t = self.dice("gusto", "pantalla"); h = self.hojas(t); self.assertEqual(len(h), 1); self.assertEqual(self.medida(h[0])[0], propuestas.ANCHO); self.assertIn("dijo «más aire»", t); self.assertIn("1 elecciones, primero las de «pantalla»", t)
        self.assertEqual(self.dice("anotar", "pantalla", e, "--escogio", "1,2").strip(), "Anotado: anaquel, cifra."); self.assertIn("ninguna", self.dice("anotar", "pantalla", e, "--escogio", "ninguna"))
        for mal in ("4", "0", "-1", "la azul", "la 2, con la letra de la 1", ""): self.assertIn("del 1 al 3", self.falla("anotar", "pantalla", e, "--escogio", mal))
        self.assertIn("No encuentro", self.falla("anotar", "pantalla", self.d / "no.html", "--escogio", "1")); self.assertIn("no es una página de propuestas", self.falla("anotar", "pantalla", self.d / "a.html", "--escogio", "1"))

    def test_primero_lo_de_esa_pieza_en_hojas_que_se_alcanzan_a_ver(self):
        for k in range(6): propuestas.guarda("lamina" if k == 1 else "pantalla", f"n{k}", [("si", png((0, 90, 0)), 1)], [("no", png((90, 0, 0)), 2)], nota=f"nota {k}")
        t = self.dice("gusto", "lamina"); h = self.hojas(t); self.assertGreater(len(h), 1); self.assertTrue(all(self.medida(x)[1] <= propuestas.TOPE for x in h)); self.assertLess(t.index("nota 1"), t.index("nota 5")); self.assertLess(t.index("nota 5"), t.index("nota 0"))

    def test_una_de_celular_sale_completa_y_una_captura_vieja_no_pasa_por_nueva(self):
        propuestas.guarda("pantalla", "celular", [("a", png((0, 90, 0), 39, 84), 1)], [("b", png((90, 0, 0), 39, 84), 2), ("c", png((0, 0, 90), 39, 84), 3)]); w, h = self.medida(next(propuestas.GUSTO.glob("*.png"))); self.assertEqual(w, propuestas.ANCHO); self.assertTrue(700 <= h <= 800, h)
        v = self.d / "vieja.png"; v.write_bytes(png((1, 1, 1)))
        with mock.patch.object(propuestas.subprocess, "run"), self.assertRaises(SystemExit): propuestas.retrata(self.d / "x.html", 10, 10, v)
        self.assertFalse(v.exists())

    def test_sin_historia_lo_dice_y_lo_roto_no_tira_lo_demas(self):
        self.assertIn("Todavía no hay elecciones", self.dice("gusto", "pantalla")); propuestas.guarda("pantalla", "buena", [("si", png((1, 2, 3)), 1)], [("no", png((3, 2, 1)), 2)], nota="sí está")
        with (propuestas.GUSTO / "elecciones.jsonl").open("a") as f: f.write("{a medias\n[1]\n{}\n" + json.dumps({"fecha": "x", "pieza": "pantalla", "titulo": "t", "escogio": [], "dejo": [], "nota": "sin su imagen", "tira": "../../no-hay.png"}) + "\n")
        t = self.dice("gusto"); self.assertIn("sí está", t); self.assertNotIn("sin su imagen", t)


class Pagina(Base):
    def setUp(self):
        super().setUp(); self.ab = []
        for n, c in (("a", "#123456"), ("b", "#fedcba")): f = self.d / f"{n}.html"; f.write_text(f"<body style='margin:0;background:{c}'>{n}</body>"); self.ab.append(f)

    def test_pide_dos_que_existan(self):
        self.assertIn("al menos dos", self.falla("hacer", self.d / "e.html", "T", f"minimal={self.ab[0]}")); self.assertIn("no-hay.html", self.falla("hacer", self.d / "e.html", "T", f"minimal={self.ab[0]}", "premium=no-hay.html"))

    @unittest.skipUnless(ojo.navegador() or os.environ.get("CI"), "sin navegador")
    def test_se_escoge_sin_ver_cual_es_cual_y_llega_la_idea(self):
        s = self.d / "sub/escoge.html"; t = self.dice("hacer", s, "Tablero <de prueba>", f"anaquel={self.ab[0]}", f"señal={self.ab[1]}", "--ancho", 320, "--alto", 200); self.assertIn("1 anaquel, 2 señal", t); self.assertEqual(struct.unpack(">I", s.with_suffix(".png").read_bytes()[16:20])[0], propuestas.ANCHO)
        h = s.read_text(); self.assertNotIn("anaquel", h); self.assertIn("Tablero &lt;de prueba&gt;", h); self.assertEqual(h.count("data:image/png;base64,"), 2)
        n = ojo.Navegador(ojo.navegador()); self.addCleanup(n.cierra); js = lambda c: n.pide("Runtime.evaluate", expression=c, returnByValue=True)["result"].get("value")
        n.pide("Page.navigate", url=s.as_uri()); fin = time.time() + 10
        while js("document.querySelectorAll('figure').length") != 2 and time.time() < fin: time.sleep(.1)
        self.assertEqual(js("[...document.querySelectorAll('figure img')].map((i)=>i.naturalWidth+'x'+i.naturalHeight).join()"), "320x200,320x200"); self.assertTrue(js("document.querySelector('#manda').disabled"))
        js("window.mesa={enviar:(x)=>window.salio=x};document.querySelector('[data-e=\"2\"]').click();document.querySelector('#nota').value=' con la letra de la 1 '"); self.assertEqual(js("document.querySelector('#manda').textContent"), "Sigue con la 2")
        js("document.querySelector('#manda').click()"); self.assertEqual(js("window.salio"), {"sigue": "2", "idea": "señal", "cambia": "con la letra de la 1"}); self.assertIn("Mandado", js("document.querySelector('.pie').textContent"))


if __name__ == "__main__": unittest.main()
