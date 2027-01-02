#!/usr/bin/env python3
"""python3 test_logo.py — que baje el logotipo vigente de la empresa correcta, que no acepte cualquier cosa y que nunca invente. Sin red: las respuestas son de mentira."""
import contextlib, io, json, os, sys, tempfile, unittest, urllib.error
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import logo, ojo

SVG = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10" fill="#0a0"/></svg>'


def entidad(nombre, que, *logos):
    """logos: (archivo, rango, ya se retiró)"""
    return {"labels": {"es": {"value": nombre}}, "descriptions": {"es": {"value": que}}, "claims": {"P154": [{"rank": r, "mainsnak": {"datavalue": {"value": f}}, "qualifiers": {"P582": [1]} if fin else {}} for f, r, fin in logos]}}


class Red:
    """svgl, Wikidata y Commons de mentira. `archivos` dice qué se baja por nombre; lo demás es un cuadrito."""
    def __init__(self, svgl=(), wd=None, commons=(), archivos=None, caido=()): self.svgl, self.wd, self.commons, self.archivos, self.caido, self.pidio = svgl, wd or {}, commons, archivos or {}, caido, []
    def __call__(self, url, **q):
        self.pidio.append((url, q)); n = url.rsplit("/", 1)[-1]
        if any(c in url for c in self.caido): raise urllib.error.URLError("sin red")
        if "api.svgl.app" in url:
            if not self.svgl: raise urllib.error.HTTPError(url, 404, "no", {}, None)
            return json.dumps(self.svgl).encode()
        if "wikidata" in url: return json.dumps({"search": [{"id": i} for i in self.wd]} if q["action"] == "wbsearchentities" else {"entities": self.wd}).encode()
        if "w/api.php" in url: return json.dumps({"query": {"pages": {str(k): {"title": f"File:{f}", "index": k} for k, f in enumerate(self.commons)}}}).encode()
        return self.archivos.get(urllib_nombre(n), SVG)


def urllib_nombre(n): return logo.urllib.parse.unquote(n)


class Logo(unittest.TestCase):
    def setUp(self): t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name) / "logos"
    def corre(self, red, *a, hoja=False):
        b = io.StringIO(); pares = [mock.patch.object(logo, "pide", red)] + ([] if hoja else [mock.patch.object(logo, "hoja")])
        with contextlib.ExitStack() as s, contextlib.redirect_stdout(b): [s.enter_context(p) for p in pares]; rc = logo.main([*a, "--en", str(self.d)])
        return rc, b.getvalue()

    def test_toma_el_vigente_y_no_el_que_ya_se_retiro(self):
        red = Red(wd={"Q1": entidad("Visa", "tarjetas", ("viejo.svg", "normal", True), ("otro.svg", "normal", False), ("hoy.svg", "preferred", False), ("malo.svg", "deprecated", False))}); rc, t = self.corre(red, "Visa")
        self.assertEqual(rc, 0); self.assertTrue(red.pidio[-1][0].endswith("hoy.svg")); self.assertIn("(hoy.svg)", t); self.assertNotIn("viejo", t); self.assertNotIn("malo", t); self.assertEqual((self.d / "visa.svg").read_bytes(), SVG)

    def test_dos_que_se_llaman_igual_se_ven_y_se_escoge(self):
        W = {"Q1": entidad("Liverpool", "club de fútbol", ("club.svg", "normal", False)), "Q2": entidad("Liverpool", "tienda departamental", ("tienda.svg", "normal", False))}; rc, t = self.corre(Red(wd=W), "Liverpool"); self.assertIn("club de fútbol", t); self.assertIn("--cual 2: Liverpool: tienda departamental", t)
        red = Red(wd=W); self.corre(red, "Liverpool", "--cual", "2"); self.assertTrue(red.pidio[-1][0].endswith("tienda.svg")); self.assertEqual(self.corre(Red(wd=W), "Liverpool", "--cual", "9")[0], 1)

    def test_svgl_primero_con_su_version_para_oscuro_y_con_nombre(self):
        S = [{"title": "GitHub Copilot", "route": "https://x/copilot.svg"}, {"title": "GitHub", "route": {"light": "https://x/claro.svg", "dark": "https://x/oscuro.svg"}, "wordmark": {"light": "https://x/letras.svg", "dark": "https://x/letras-o.svg"}, "brandUrl": "https://marca"}]
        for extra, va in (((), "claro.svg"), (("--oscuro",), "oscuro.svg"), (("--nombre",), "letras.svg"), (("--nombre", "--oscuro"), "letras-o.svg")): red = Red(svgl=S); rc, t = self.corre(red, "github", *extra); self.assertTrue(red.pidio[-1][0].endswith(va), (extra, red.pidio[-1])); self.assertIn("https://marca", t)

    def test_lo_que_no_sirve_se_salta_y_se_dice(self):
        for malo, dice in ((SVG.replace(b"<rect", b"<script>x()</script><rect"), "programa"), (SVG.replace(b"<rect", b'<rect onload="x()"'), "programa"), (b"<html>no hay</html>", "no es una imagen"), (b"<!doctype html><body>" + SVG + b"</body>", "no es una imagen"), (SVG[:60], "no es una imagen"), (b"\x89PNG\r\n\x1a\n", "no es una imagen"), (b"x" * (logo.TOPE + 1), "2 MB")):
            rc, t = self.corre(Red(wd={"Q1": entidad("A", "a", ("malo.svg", "preferred", False)), "Q2": entidad("A", "b", ("bueno.svg", "normal", False))}, archivos={"malo.svg": malo}), "A"); self.assertEqual(rc, 0, dice); self.assertIn(dice, t); self.assertEqual((self.d / "a.svg").read_bytes(), SVG)

    def test_el_que_se_llama_igual_gana_aunque_venga_de_la_otra_fuente(self): red = Red(svgl=[{"title": "GitHub Copilot", "route": "https://x/copilot.svg"}], wd={"Q1": entidad("GitHub", "repositorios", ("github.svg", "normal", False))}); rc, t = self.corre(red, "github"); self.assertTrue(red.pidio[-1][0].endswith("github.svg")); self.assertIn("--cual 2: GitHub Copilot", t)
    def test_si_ninguno_sirve_prueba_en_commons(self): rc, t = self.corre(Red(wd={"Q1": entidad("A", "a", ("malo.svg", "normal", False))}, archivos={"malo.svg": b"nada"}, commons=["A bueno.svg"]), "A"); self.assertEqual(rc, 0); self.assertIn("A bueno.svg", t); self.assertIn("no es una imagen", t)
    def test_dos_nombres_que_dan_el_mismo_archivo_no_se_pisan(self): self.corre(Red(wd={"Q1": entidad("C", "lenguaje", ("c.svg", "normal", False))}), "C++", "C#"); self.assertEqual(sorted(f.name for f in self.d.iterdir()), ["c-2.svg", "c.svg"]); self.corre(Red(wd={"Q1": entidad("C", "lenguaje", ("c.svg", "normal", False))}), "C", "--oscuro"); self.assertTrue((self.d / "c-oscuro.svg").exists())
    def test_cual_pide_un_numero_de_la_lista(self):
        for mal in (("A", "--cual", "0"), ("A", "--cual", "-1"), ("A", "B", "--cual", "2")):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()): self.corre(Red(), *mal)
    def test_los_que_exporta_illustrator_entran(self): b = b'<?xml version="1.0"?>\n<!-- Generator: Adobe -->\n<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/x.dtd" [\n<!ENTITY ns "http://a>b">\n]>\n' + SVG + b"\n"; self.assertEqual(logo.limpia(b), (b, ".svg"))

    def test_si_no_esta_no_inventa(self):
        rc, t = self.corre(Red(), "Mi Empresa"); self.assertEqual(rc, 1); self.assertIn("no lo encontré. No lo dibujes", t); self.assertFalse(self.d.exists())

    def test_un_servicio_caido_no_tira_lo_demas(self): rc, t = self.corre(Red(caido=("svgl",), wd={"Q1": entidad("OXXO", "tiendas", ("oxxo.svg", "normal", False))}), "OXXO"); self.assertEqual(rc, 0); self.assertIn("svgl no contestó", t)
    def test_commons_solo_si_lo_demas_no_lo_tuvo(self): self.assertIn("SAT.svg", self.corre(Red(commons=["SAT.svg"]), "SAT")[1]); self.assertNotIn("SAT.svg", self.corre(Red(commons=["SAT.svg"], wd={"Q1": entidad("SAT", "hacienda", ("bueno.svg", "normal", False))}), "SAT")[1])
    def test_sin_viewbox_se_le_pone_para_que_crezca_parejo(self): b, e = logo.limpia(b'<svg width="30px" height="12.5" xmlns="x"><g/></svg>'); self.assertIn(b'viewBox="0 0 30 12.5"', b); self.assertEqual(logo.limpia(SVG)[0], SVG)
    def test_sin_navegador_baja_el_logotipo_y_lo_dice(self):
        with mock.patch.object(logo.propuestas.ojo, "navegador", lambda: None): rc, t = self.corre(Red(wd={"Q1": entidad("OXXO", "tiendas", ("oxxo.svg", "normal", False))}), "OXXO", hoja=True)
        self.assertEqual(rc, 0); self.assertIn("No hay navegador", t); self.assertTrue((self.d / "oxxo.svg").exists())

    def test_el_nombre_del_archivo_no_sale_de_la_carpeta(self): self.corre(Red(wd={"Q1": entidad("x", "y", ("a.svg", "normal", False))}), "../../Mercádo Pago/É"); self.assertEqual([f.name for f in self.d.iterdir()], ["mercado-pago-e.svg"])

    @unittest.skipUnless(ojo.navegador() or os.environ.get("CI"), "sin navegador")
    def test_la_hoja_se_dibuja(self): self.corre(Red(wd={"Q1": entidad("OXXO", "tiendas", ("oxxo.svg", "normal", False))}), "OXXO", hoja=True); self.assertEqual((self.d / "hoja.png").read_bytes()[:4], b"\x89PNG")


if __name__ == "__main__": unittest.main()
