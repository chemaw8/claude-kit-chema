#!/usr/bin/env python3
"""letra.py — letras de título con carácter, para probarlas con TU título y dejarlas dentro del HTML. Sin esto todo sale con la misma condensada, que es la que ya está instalada.

  python3 letra.py voces                                         qué hay y para qué tono
  python3 letra.py prueba "El título de verdad" [voz…] [--letras "Bevan;Bodoni Moda"] [-o prueba.png]
  python3 letra.py pon pagina.html "Abril Fatface" "Work Sans:400,700"     las mete en la página (@font-face en base64): se ve igual en cualquier máquina, sin red

Son familias de Google Fonts con licencia libre OFL: se pueden incrustar y cada archivo trae su aviso de derechos. Se bajan una vez a ~/.cache/kit-diseno. Sin red, `pon` dice cuál falta y no toca la página."""
import argparse, base64, hashlib, html, random, re, shutil, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request
from pathlib import Path

VOCES = {
    "cartel": ("Condensada, grita en poco ancho: deporte, lucha, marchas. Es la que sale siempre; úsala solo si el tema la pide.", "Anton;Bebas Neue;League Gothic;Six Caps;Saira Extra Condensed;Big Shoulders Display"),
    "madera": ("Tipos de madera, feria, mercado, abarrotes, rodeo.", "Alfa Slab One;Bowlby One;Rye;Bevan;Holtwood One SC;Chango"),
    "archivo": ("Máquina de escribir, expediente, imprenta antigua.", "Courier Prime:700;Cutive;Cutive Mono;IM Fell English"),
    "contraste": ("Gruesos y finos muy marcados: moda, teatro, periódico, etiqueta de botella.", "Abril Fatface;Bodoni Moda:800;Playfair Display:900;DM Serif Display;Rozha One;Gravitas One"),
    "libro": ("Clásica y serena: editorial, museo, inscripción en piedra.", "Cormorant Garamond:600;EB Garamond:600;Libre Caslon Display;Cinzel:700;Marcellus;Forum"),
    "calida": ("Con remates y con calor: cocina, campo, vivero, oficio.", "Fraunces:800;Gloock;Young Serif;Instrument Serif;Caprasimo;Vollkorn:800"),
    "geometrica": ("Compás y escuadra: Bauhaus, deco, cine.", "Josefin Sans:700;Jost:700;Poiret One;Limelight;Righteous;Federo"),
    "recta": ("Palo seco con punto de vista: suizo, tecnología, cultura.", "Archivo Black;Unbounded:700;Syne:800;Familjen Grotesk:700;Bricolage Grotesque:800;Dela Gothic One"),
    "redonda": ("Amable, de juego, infantil, de antojo.", "Fredoka:700;Baloo 2:800;Lilita One;Titan One;Bagel Fat One;Sour Gummy:800"),
    "tecnica": ("Instrumento, cabina, laboratorio, taller.", "Chakra Petch:700;Oxanium:800;B612:700;Martian Mono:800;Space Mono:700;Michroma"),
    "pantalla": ("Computadora vieja, tablero de puntos, videojuego.", "VT323;Press Start 2P;Silkscreen;Pixelify Sans:700;Sixtyfour;Doto:900"),
    "senal": ("Estarcido, carga, tránsito, letrero de calle.", "Stardos Stencil:700;Saira Stencil One;Black Ops One;Bungee;Overpass:900;Staatliches"),
    "mano": ("Escrita por alguien: nota, pizarrón, cuaderno.", "Caveat:700;Patrick Hand;Covered By Your Grace;Reenie Beanie;Gaegu:700;Kaushan Script"),
    "fiesta": ("Óptica, disco, México 68, años setenta.", "Monoton;Shrikhand;Rubik Mono One;Climate Crisis;Faster One;Sansita Swashed:800"),
    "gotica": ("Gótica, fantasía, metal, cantina.", "Pirata One;Grenze Gotisch:800;Almendra Display;Jacquard 24;Oi;Lobster"),
    "lectura": ("Para el texto, no para el título.", "Work Sans;Figtree;Public Sans;Atkinson Hyperlegible;Source Serif 4;Literata"),
}
# Las pocas de Google Fonts que van con Apache 2.0: se pueden usar, pero quien reparte el archivo debe acompañarlo del texto de la licencia. Por eso no salen en las voces.
APACHE = set("aclonica calligraffitti cherrycreamsoda chewy comingsoon craftygirls creepster crushed fontdinerswanky homemadeapple irishgrover justanotherhand kosugi kosugimaru kranky luckiestguy maidenorange montez mountainsofchristmas permanentmarker rancho redressed robotoslab rochester rocksalt satisfy schoolbell slackey smokum specialelite sunshiney syncopate ultra unkempt walterturncoat yellowtail".split())
CACHE = Path.home() / ".cache/kit-diseno/letras"; UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"}   # sin esto Google manda TTF completos


def baja(url):
    f = CACHE / hashlib.sha256(url.encode()).hexdigest()[:24]
    if not f.exists():
        d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read(); CACHE.mkdir(parents=True, exist_ok=True); t = f.with_suffix(".tmp"); t.write_bytes(d); t.replace(f)
    return f.read_bytes()


def caras(pedida):
    """«Work Sans:400,700» → sus @font-face con la letra adentro. Solo el bloque latino: trae acentos, ñ, ¿ y ¡."""
    nombre, _, pesos = pedida.partition(":"); nombre = nombre.strip(); ps = sorted({int(x) for x in re.findall(r"\d+", pesos)})
    sin_red = lambda e: SystemExit(f"Sin red no puedo bajar «{nombre}» ({e}). Usa una instalada: fc-list : family")
    try: css = baja("https://fonts.googleapis.com/css2?family=" + urllib.parse.quote_plus(nombre) + (":wght@" + ";".join(map(str, ps)) if ps else "")).decode()
    except urllib.error.HTTPError: raise SystemExit(f"Google Fonts no tiene «{pedida}» (¿el nombre?, ¿ese peso?). Familias: python3 letra.py voces")
    except (urllib.error.URLError, OSError) as e: raise sin_red(e)
    por = {}
    for b in re.findall(r"/\* latin \*/\s*@font-face \{(.*?)\}", css, re.S):
        u = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", b)[1]; por.setdefault(u, []).append(int(re.search(r"font-weight: (\d+)", b)[1]))
    if not por: raise SystemExit(f"«{nombre}» no trae alfabeto latino.")
    try: archivos = {u: base64.b64encode(baja(u)).decode() for u in por}
    except (urllib.error.URLError, OSError) as e: raise sin_red(e)
    return "\n".join(f"@font-face{{font-family:'{nombre}';font-style:normal;font-display:block;font-weight:{min(w)}{f' {max(w)}' if len(w) > 1 else ''};src:url(data:font/woff2;base64,{archivos[u]}) format('woff2')}}" for u, w in por.items())


def prueba(titulo, voces, letras, salida):
    azar = random.Random(titulo)
    if malas := [v for v in voces if v not in VOCES]: raise SystemExit(f"No hay voz «{malas[0]}». Las que hay: {', '.join(VOCES)}")
    fs = [x.strip() for x in letras.split(";") if x.strip()] if letras else [f for v in voces for f in VOCES[v][1].split(";")] if voces else [f for v in VOCES if v != "lectura" for f in azar.sample(VOCES[v][1].split(";"), 2)]   # sin decir voz, dos de cada una; cuáles, según el título: si siempre son las mismas, todas las páginas acaban iguales
    nav = next((n for n in ("chromium", "google-chrome-stable", "google-chrome", "brave", "brave-browser") if shutil.which(n)), None) or sys.exit("Hace falta Chromium, Chrome o Brave para ver la prueba.")
    filas = "".join(f"<div><p style=\"font-family:'{f.partition(':')[0]}';font-weight:{f.partition(':')[2] or 400}\">{html.escape(titulo)}</p><small>{f}</small></div>" for f in fs)
    Path(salida).unlink(missing_ok=True); d = Path(tempfile.mkdtemp(prefix="letra-")); alto = 150 * -(-len(fs) // 3) + 40
    try:
        (d / "p.html").write_text(f"<!doctype html><meta charset=utf-8><style>{''.join(caras(f) for f in fs)}body{{margin:20px;width:1400px;display:grid;grid-template-columns:repeat(3,1fr);gap:18px 28px;background:#fff}}div{{height:130px;overflow:hidden;border-top:1px solid #bbb}}p{{margin:8px 0 4px;font-size:40px;line-height:1.05}}small{{font:12px sans-serif;color:#555}}</style>{filas}", encoding="utf-8")
        subprocess.run([nav, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size=1440,{alto}", f"--user-data-dir={d / 'perfil'}", f"--screenshot={Path(salida).resolve()}", (d / "p.html").as_uri()], capture_output=True, timeout=90)
    finally: shutil.rmtree(d, ignore_errors=True)
    print(f"{salida}: {len(fs)} letras. Ábrela y escoge mirando: la que se entiende de lejos y suena al tema." if Path(salida).exists() else "El navegador no sacó la imagen.")


def pon(pagina, letras):
    p = Path(pagina); s = p.read_text(encoding="utf-8"); css = "\n".join(caras(x) for x in letras); ns = [x.partition(":")[0].strip() for x in letras]
    apache = [n for n in ns if n.lower().replace(" ", "") in APACHE]; libres = [n for n in ns if n not in apache]
    dicho = "; ".join(filter(None, [libres and f"{', '.join(libres)}: SIL Open Font License 1.1 (https://openfontlicense.org)", apache and f"{', '.join(apache)}: Apache 2.0 (https://www.apache.org/licenses/LICENSE-2.0)"]))
    bloque = f'<style id="letras">\n/* Letras incrustadas. {dicho}. El aviso de derechos va dentro de cada una. */\n{css}\n</style>'
    s, n = re.subn(r'<style id="letras">.*?</style>', lambda _: bloque, s, count=1, flags=re.S)
    if not n:   # después de <meta charset>: el navegador solo lo busca en los primeros 1024 bytes, y una letra pesa más que eso
        m = re.search(r"</head>", s, re.I); i = m.start() if m else max((x.end() for x in re.finditer(r"</title>|<meta[^>]*charset[^>]*>", s, re.I)), default=None)
        if i is None: m = re.search(r"<(?:head|html)\b[^>]*>", s, re.I) or re.search(r"<!doctype[^>]*>", s, re.I); i = m.end() if m else 0; bloque = '<meta charset="utf-8">\n' + bloque   # el doctype va primero: sin eso el navegador cambia a su modo viejo
        s = (s[:i] + "\n" if i else "") + bloque + "\n" + s[i:]
    p.write_text(s, encoding="utf-8"); print(f"{pagina}: {', '.join(ns)} adentro ({len(css) // 1024} KB). En el CSS: font-family: '{ns[0]}', …" + (f"\nOjo: {', '.join(apache)} va con Apache 2.0; si repartes la página, acompáñala del texto de la licencia." if apache else ""))


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest="c", required=True); s.add_parser("voces"); q = s.add_parser("prueba"); q.add_argument("titulo"); q.add_argument("voz", nargs="*"); q.add_argument("--letras"); q.add_argument("-o", default="letras.png")
    w = s.add_parser("pon"); w.add_argument("pagina"); w.add_argument("letras", nargs="+"); x = a.parse_args()
    if x.c == "voces": print("\n".join(f"{v:<11} {d}\n{'':<11} {f.replace(';', ' · ')}" for v, (d, f) in VOCES.items()))
    elif x.c == "prueba": prueba(x.titulo, x.voz, x.letras, x.o)
    else: pon(x.pagina, x.letras)
