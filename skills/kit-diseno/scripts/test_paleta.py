#!/usr/bin/env python3
"""paleta.py: las cuentas contra valores conocidos, y que ninguna paleta salga con un par que no pasa."""
import os, contextlib, io, re, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ojo, paleta, test_ojo


def corre(*args):
    s, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(s), contextlib.redirect_stderr(e): c = paleta.main([str(a) for a in args])
    return c, s.getvalue(), e.getvalue()


class Cuentas(unittest.TestCase):
    def test_contraste_y_apca_contra_valores_conocidos(self):
        for t, f, w, lc in (("#000", "#fff", 21, 106.0), ("#767676", "#ffffff", 4.54, 71.6), ("#7b7b7b", "#121212", 4.43, 31.8), ("#b4b4b4", "#111111", 9.11, 61.3), ("#e0e0e0", "#121212", 14.19, 87.3)):
            self.assertAlmostEqual(paleta.contraste(t, f), w, 1); self.assertAlmostEqual(paleta.apca(t, f), lc, 0)

    def test_oklch_ida_y_vuelta(self):
        self.assertEqual(paleta.a_hex((.62796, .25768, 29.234)), "#ff0000"); self.assertEqual(paleta.a_hex((1, 0, 0)), "#ffffff"); l, a, b = paleta.oklab(paleta.de_hex("#ff0000")); self.assertAlmostEqual(l, .62796, 3); self.assertAlmostEqual(a, .22486, 3)

    def test_lo_que_no_cabe_en_srgb_pierde_croma_y_no_tono(self): l, c, h = paleta.en_gama(.7, .37, 150); self.assertEqual((l, h), (.7, 150)); self.assertLess(c, .25); self.assertTrue(all(-.001 <= v <= 1.001 for v in paleta.lineal(l, c, h)))
    def test_la_deuteranopia_junta_rojo_y_verde(self): a, b = "#b8632e", "#7c8020"; self.assertLess(paleta.distancia(a, b, "deuteranopía"), paleta.distancia(a, b, "normal") / 2)


class Paletas(unittest.TestCase):
    def test_todo_tono_pasa_en_claro_y_oscuro(self):
        for tono in range(0, 360, 15):
            for croma, neutro in ((.05, "calido"), (.14, "frio"), (.3, "puro")):
                for oscuro in (False, True):
                    with self.subTest(tono=tono, croma=croma, oscuro=oscuro): t = paleta.Tema(oscuro, tono, croma, neutro); self.assertEqual(t.fallas(), []); self.assertGreater(len(t.pares()), 50)

    def test_un_par_que_no_pasa_se_dice_y_no_se_entrega(self):
        t = paleta.Tema(False, 250, .14, "frio"); t.pon(("neutro", 11), .8, 0, 0); self.assertIn("texto neutro-11 sobre neutro-1", t.fallas()[0])
        t = paleta.Tema(False, 250, .14, "frio"); t.c["exito", 9] = t.c["error", 9]; self.assertIn("exito y error se confunden", " ".join(t.fallas()))
        with mock.patch.object(paleta.Tema, "fallas", lambda s: ["algo"]): c, s, e = corre("--tono", 250)
        self.assertEqual((c, s), (1, "")); self.assertIn("no se entrega", e)

    def test_el_css_trae_respaldo_y_los_dos_temas(self):
        c, s, e = corre("--tono", 250, "--prefijo", "caja"); self.assertEqual(c, 0); self.assertIn("todos pasan", e); self.assertEqual(s.count("{"), s.count("}")); self.assertNotIn("--ui-", s)
        for x in ("prefers-color-scheme: dark", ":root[data-tema=oscuro]", "@supports (color: oklch(0 0 0))", "color-scheme: dark"): self.assertIn(x, s)
        hexs, oks = (re.findall(r"--(caja-[\w-]+): " + v, s) for v in (r"(#\w{6});", r"oklch\(([\d. ]+)\);")); self.assertEqual([k for k, _ in hexs], [k for k, _ in oks]); self.assertEqual({k for k, _ in hexs} >= {f"caja-{f}-{i}" for f in ("neutro", "acento") for i in range(1, 13)}, True)
        for (k, h), (_, o) in zip(hexs, oks): self.assertTrue(all(abs(a - b) < .012 for a, b in zip(paleta.canales(h), paleta.canales(paleta.a_hex(tuple(map(float, o.split())))))), k)

    def test_lo_mal_pedido_sale_2(self):
        for a in (("--tono", 400), ("--tono", 20, "--croma", 2), ("--tono", 20, "--prefijo", "a b")): self.assertEqual(corre(*a)[0], 2)

    @unittest.skipUnless(ojo.navegador() or os.environ.get("CI"), "sin Chromium, Chrome, Brave ni Edge")
    def test_la_muestra_pasa_por_ojo_sin_fallas_ni_avisos(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t, "p.html"); self.assertEqual(corre("--tono", 30, "--neutro", "calido", "--ver", f)[0], 0); n = ojo.Navegador(ojo.navegador())
            try: r = ojo.Revision(f.as_uri(), n, Path(t, "s"), (375, 1200)).corre()
            finally: n.cierra()
            self.assertEqual(r.temas, ["claro", "oscuro"]); self.assertEqual([(h["regla"], h["que"], h["mide"]) for h in r.hallazgos.values()], [])


if __name__ == "__main__": test_ojo.termina()
