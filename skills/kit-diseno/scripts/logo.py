#!/usr/bin/env python3
"""logo.py — el logotipo de verdad, no uno parecido: lo busca, baja el vigente y te enseña lo que bajó.

  logo.py whatsapp OXXO "BBVA México" [--en logos]     deja logos/whatsapp.svg, logos/oxxo.svg… y logos/hoja.png para revisarlos de un vistazo
  logo.py Liverpool --cual 3                            si el primero no era, toma otro de la lista
  logo.py github --oscuro                               la versión para fondo oscuro; con --nombre, la que trae el nombre escrito

Busca en svgl.app (servicios digitales), en Wikidata (casi cualquier empresa; deja fuera los que ya se retiraron) y en Wikimedia Commons.
Abre la hoja antes de usarlos: dos empresas pueden llamarse igual. Si no aparece, no lo dibujes: está en los archivos del proyecto o lo tiene la persona."""
import argparse, json, re, sys, tempfile, unicodedata, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import propuestas

QUIEN = {"User-Agent": "kit-chema-logo/1.0 (https://github.com/chemaw8/claude-kit-chema)"}      # Wikimedia pide decir quién pregunta
PROGRAMA = re.compile(rb"<\s*(script|foreignObject)\b|\son\w+\s*=|javascript:", re.I); TOPE = 2_000_000


def pide(url, **q):
    with urllib.request.urlopen(urllib.request.Request(url + ("?" + urllib.parse.urlencode(q) if q else ""), headers=QUIEN), timeout=20) as r: return r.read(TOPE + 1)


def liso(t): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()).strip("-")
def archivo(n): return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(n)


def svgl(q, oscuro, nombre):
    try: D = json.loads(pide("https://api.svgl.app", search=q))
    except urllib.error.HTTPError as e:
        if e.code == 404: return []      # así dice svgl que no lo tiene
        raise
    sale = []
    for x in sorted(D if isinstance(D, list) else [], key=lambda x: liso(x["title"]) != liso(q)):
        r = nombre and x.get("wordmark") or x["route"]; r = r.get("dark" if oscuro else "light") if isinstance(r, dict) else r
        if r and liso(q) in liso(x["title"]): sale.append((x["title"], "svgl", r, x.get("brandUrl") or ""))
    return sale


def wikidata(q, *_):
    W = "https://www.wikidata.org/w/api.php"; ids = [x["id"] for x in json.loads(pide(W, action="wbsearchentities", format="json", language="es", uselang="es", search=q, limit=7)).get("search", [])]
    if not ids: return []
    E = json.loads(pide(W, action="wbgetentities", format="json", ids="|".join(ids), props="claims|descriptions|labels", languages="es|en|mul"))["entities"]; sale = []
    def di(x, c): return next((x.get(c, {})[l]["value"] for l in ("es", "en", "mul") if l in x.get(c, {})), "")
    for i in ids:
        vivos = [x for x in E[i].get("claims", {}).get("P154", []) if x["mainsnak"].get("datavalue") and x["rank"] != "deprecated" and "P582" not in x.get("qualifiers", {})]      # P154 logotipo, P582 hasta cuándo se usó
        vivos.sort(key=lambda x: (x["rank"] != "preferred", not x["mainsnak"]["datavalue"]["value"].lower().endswith(".svg")))
        sale += [(f"{di(E[i], 'labels')}: {di(E[i], 'descriptions')} ({x['mainsnak']['datavalue']['value']})", "Wikidata", archivo(x["mainsnak"]["datavalue"]["value"]), "") for x in vivos[:2]]
    return sale


def commons(q, *_):
    P = json.loads(pide("https://commons.wikimedia.org/w/api.php", action="query", format="json", generator="search", gsrsearch=f"{q} logo filemime:svg", gsrnamespace=6, gsrlimit=4, prop="info")).get("query", {}).get("pages", {})
    return [(p["title"].partition(":")[2], "Commons", archivo(p["title"].partition(":")[2]), "") for p in sorted(P.values(), key=lambda p: p["index"])]


def busca(q, oscuro=False, nombre=False):
    sale, mal = [], []
    for f in (svgl, wikidata, commons):
        if f is commons and sale: break      # Commons trae parecidos: solo si lo demás no tuvo nada
        try: sale += f(q, oscuro, nombre)
        except (OSError, ValueError, KeyError, TypeError) as e: mal.append(f"{f.__name__} no contestó ({str(e)[:60]})")
    return sale, mal


def limpia(b):
    """El archivo listo para usarse en <img>, o por qué no sirve."""
    if len(b) > TOPE: return None, "pesa más de 2 MB"
    if b[:8] == b"\x89PNG\r\n\x1a\n": return b, ".png"
    if b[:3] == b"\xff\xd8\xff": return b, ".jpg"
    if b"<svg" not in b[:4000]: return None, "no es una imagen"
    if PROGRAMA.search(b): return None, "trae un programa adentro"
    m = re.search(rb"<svg\b[^>]*>", b); t = m[0] if m else b""
    if b"viewBox" not in t and (w := re.search(rb'\swidth="([\d.]+)(?:px)?"', t)) and (h := re.search(rb'\sheight="([\d.]+)(?:px)?"', t)): b = b.replace(t, t[:4] + b' viewBox="0 0 ' + w[1] + b" " + h[1] + b'"' + t[4:], 1)      # sin esto no crece parejo
    return b, ".svg"


def hoja(F, sale):
    """Cada uno sobre claro y sobre oscuro, grande y a 24 px: ahí se ve si es el que era y si se pierde en el fondo."""
    with tempfile.TemporaryDirectory(prefix="logo-") as t:
        p = Path(t, "hoja.html"); p.write_text("<!doctype html><meta charset=utf-8><style>body{margin:0;font:15px system-ui;display:grid;grid-template-columns:200px 1fr 1fr}div{height:120px;display:flex;align-items:center;gap:32px;padding:0 24px;border-bottom:1px solid #ccc}.o{background:#14161a}img{height:64px;max-width:240px;object-fit:contain}img+img{height:24px;max-width:96px}</style>" + "".join(f"<div>{n}</div>" + "".join(f'<div class={c}><img src="{f.resolve().as_uri()}"><img src="{f.resolve().as_uri()}"></div>' for c in "co") for n, f in F), encoding="utf-8"); propuestas.retrata(p, 1000, 121 * len(F), Path(sale).resolve())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("marcas", nargs="+"); p.add_argument("--en", default="logos"); p.add_argument("--cual", type=int); p.add_argument("--oscuro", action="store_true"); p.add_argument("--nombre", action="store_true"); a = p.parse_args(argv)
    d = Path(a.en); hechos, faltan = [], []
    for q in a.marcas:
        C, mal = busca(q, a.oscuro, a.nombre); puesto = None
        for n in [a.cual] if 0 < (a.cual or 0) <= len(C) else [] if a.cual else range(1, len(C) + 1):      # sin --cual, el primero que sirva
            que, de, url, marca = C[n - 1]
            try: b, ext = limpia(pide(url))
            except OSError as e: b, ext = None, f"no bajó ({str(e)[:60]})"
            if b is None: mal.append(f"{que}: {ext}"); continue
            d.mkdir(parents=True, exist_ok=True); f = d / f"{liso(q) or 'logo'}{ext}"; f.write_bytes(b); puesto = n; hechos.append((liso(q), f)); print(f"{f}   {que} · {de}" + (f" · reglas de la marca: {marca}" if marca else "") + ("" if ext == ".svg" else " · no es vectorial: no lo agrandes")); break
        for n, (que, de, *_) in enumerate(C, 1):
            if puesto and n != puesto: print(f"     --cual {n}: {que} · {de}")
        for m in mal: print(f"     {m}")
        if not puesto: faltan.append(q); print(f"{q}: no lo encontré. No lo dibujes: búscalo en los archivos del proyecto o pídeselo a la persona.")
    if hechos: hoja(hechos, d / "hoja.png"); print(f"Ábrela antes de usarlos: {d / 'hoja.png'}. Van con <img>, sin estirarlos ni cambiarles el color.")
    return 1 if faltan else 0


if __name__ == "__main__": sys.exit(main())
