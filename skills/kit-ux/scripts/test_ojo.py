#!/usr/bin/env python3
"""Cada comprobación de ojo.py contra dos páginas mínimas: una mala, que debe marcar, y una buena, que no. Sin navegador se saltan."""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, threading, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ojo

BASE = '<!doctype html><html lang="es-MX"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Prueba</title><style>body{{font:16px/1.5 sans-serif;margin:16px;background:#fff;color:#111}}:focus-visible{{outline:3px solid #00f}}{css}</style></head><body><h1>Prueba</h1>{cuerpo}</body></html>'
P = "Este es un párrafo de prueba con palabras suficientes para llenar varios renglones y poder medir su letra, su ancho y su interlineado sin trampas de ningún tipo. "
filas = lambda n, *c: "<table><thead><tr><th>Mes<th>Monto</tr></thead><tbody>" + "".join(f"<tr><td>Mes {i}<td {c[0] if c else ''}>{(i + 1) ** 3 * 7}</tr>" for i in range(n)) + "</tbody></table>"
PIXEL = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"

# regla: (clase, css mala, cuerpo malo, css buena, cuerpo bueno[, opciones])
CASOS = {
    "V-24 texto pálido": ("FALLA", "p{color:#999}", "<p>Texto gris", "p{color:#666}", "<p>Texto gris"),
    "V-24 transparencias que se suman": ("FALLA", "div{background:rgba(0,0,0,.5);opacity:.6}p{color:#fff}", "<div><p>Texto claro</div>", "div{background:rgba(0,0,0,.9)}p{color:rgba(255,255,255,.9)}", "<div><p>Texto claro</div>"),
    "V-24 el fondo es de otro elemento": ("FALLA", ".f{position:absolute;inset:0;background:#222}p{position:relative;color:#333}", "<div style='position:relative'><div class=f></div><p>Encima</div>", ".f{position:absolute;inset:0;background:#222}p{position:relative;color:#fff}", "<div style='position:relative'><div class=f></div><p>Encima</div>"),
    "V-24 grande pide 3": ("FALLA", "p{font-size:20px;color:#888}", "<p>Grande sin negrita", "p{font-size:24px;color:#888}", "<p>Grande"),
    "V-24 ejemplo del campo": ("FALLA", "::placeholder{color:#bbb}", "<label>Folio <input placeholder='A-1'></label>", "::placeholder{color:#666}", "<label>Folio <input placeholder='A-1'></label>"),
    "V-24 sobre imagen": ("mirar", f"div{{background:url({PIXEL})}}", "<div><p>Sobre una foto</div>", "div{background:linear-gradient(#fff,#eee)}", "<div><p>Sobre un degradado donde siempre alcanza</div>"),
    "V-24 solo en oscuro": ("FALLA", "@media(prefers-color-scheme:dark){body{background:#111;color:#eee}p{color:#444}}", "<p>Se pierde de noche", "@media(prefers-color-scheme:dark){body{background:#111;color:#eee}}", "<p>Se lee de noche"),
    "V-24 oscuro solo desde 768": ("FALLA", "@media(prefers-color-scheme:dark) and (min-width:768px){body{background:#111;color:#eee}p{color:#444}}", "<p>Se pierde de noche", "@media(prefers-color-scheme:dark) and (min-width:768px){body{background:#111;color:#eee}}", "<p>Se lee de noche", {"anchos": (375, 800)}),
    "V-24 apagado no cuenta": (None, "", "", "button:disabled{color:#bbb;background:#eee}", "<button disabled>Apagado</button>"),
    "W-1.4.10": ("FALLA", ".a{width:900px;background:#eee}", "<div class=a>Ancho fijo</div>", ".a{max-width:900px;background:#eee}.s{overflow-x:auto}.s div{width:2000px}", "<div class=a>Ancho</div><div class=s tabindex=0><div>Se desplaza por dentro</div></div>"),
    "W-1.4.10 solo a 320": ("FALLA", ".a{width:310px;background:#eee}", "<div class=a>No cabe con márgenes</div>", ".a{width:280px;background:#eee}", "<div class=a>Cabe</div>", {"anchos": (400,)}),
    "V-46": ("FALLA", "button{width:18px;height:18px;padding:0;border:0;font-size:12px;background:#ddd;color:#000}", "<button>a</button><button>b</button>", "button{width:18px;height:18px;padding:0;border:0;font-size:12px;background:#ddd;color:#000;margin:4px}", "<button>a</button><button>b</button><p>Un <a href='#a'>enlace</a> y <a href='#b'>otro</a> en su párrafo.</p>"),
    "V-46 área agrandada por fuera": (None, "", "", "button{position:relative;width:18px;height:18px;padding:0;border:0;font-size:12px;background:#ddd;color:#000;margin:0 8px 0 0}button::after{content:'';position:absolute;inset:-4px}", "<button>a</button><button>b</button>"),
    "V-46 para el dedo": ("aviso", "button{display:block;width:200px;height:32px;margin:0 0 4px}", "<button>Uno</button><button>Dos</button>", "button{display:block;width:200px;height:32px;margin:0 0 14px}label{display:block;padding:12px 0}input{width:16px;height:16px;margin:0}", "<button>Uno</button><button>Dos</button><label><input type=checkbox> Con su etiqueta</label><label><input type=checkbox> El blanco es grande</label><p>Un <a href='#a'>enlace</a> y <a href='#b'>otro</a> en su párrafo.</p>", {"anchos": (375,)}),
    "V-46 el dedo no cuenta en pantalla grande": (None, "", "", "button{display:block;width:200px;height:32px;margin:0 0 4px}", "<button>Uno</button><button>Dos</button>"),
    "V-06": ("FALLA", ".c{height:26px;width:260px;overflow:hidden}", "<div class=c>Cabe justo en este renglón ahora</div>", ".c{min-height:26px;width:260px;overflow:hidden}", "<div class=c>Cabe justo en este renglón ahora</div>"),
    "W-4.1.2": ("FALLA", "", "<button><svg width=24 height=24><path d='M4 4h16v16'/></svg></button>", "", "<button aria-label='Cerrar'><svg width=24 height=24><path d='M4 4h16v16'/></svg></button>"),
    "W-3.3.2": ("FALLA", "", "<input><select><option>Uno</select>", "", "<label>Correo <input></label><label>Plan <select><option>Uno</select></label>"),
    "I-21": ("aviso", "::placeholder{color:#555}", "<input placeholder='Correo'>", "::placeholder{color:#555}", "<label>Correo <input placeholder='a@b.mx'></label>"),
    "I-16": ("FALLA", "button:focus{outline:none}", "<button>Guardar</button>", "button:focus{outline:none;box-shadow:0 0 0 3px #00f}", "<button>Guardar</button>"),
    "I-16 enlace para saltar": ("FALLA", ".s{position:absolute;left:-999px}", "<a class=s href='#a'>Saltar</a>", ".s{position:absolute;left:-999px}.s:focus{left:8px;top:8px;background:#fff}", "<a class=s href='#a'>Saltar</a>"),
    "I-16 tapado": ("FALLA", ".b{position:fixed;inset:auto 0 0 0;height:80px;background:#eee}a{display:block;margin-top:1500px;scroll-margin:0}", "<a href='#a'>Hasta abajo</a><div class=b>Aviso fijo</div>", "html{scroll-padding-bottom:100px}.b{position:fixed;inset:auto 0 0 0;height:80px;background:#eee}a{display:block;margin:1500px 0 120px}", "<a href='#a'>Hasta abajo</a><div class=b>Aviso fijo</div>"),
    "V-72": ("aviso", "button:focus{outline:3px solid #ddd}", "<button>Guardar</button>", "button:focus{outline:3px solid #00f}", "<button>Guardar</button>"),
    "I-14 trampa": ("FALLA", "", "<button>Uno</button> <label>Nota <textarea id=t></textarea></label> <button>Dos</button><script>t.onkeydown=e=>{if(e.key=='Tab')e.preventDefault()}</script>", "", "<button>Uno</button> <label>Fecha <input type=datetime-local></label> <button>Dos</button>"),
    "I-14 trampa entre dos": ("FALLA", "", "<button id=a>Uno</button> <button id=b>Dos</button> <a href='#c'>Tres</a> <a href='#d'>Cuatro</a> <a href='#e'>Cinco</a> <a href='#f'>Seis</a><script>b.onkeydown=e=>{if(e.key=='Tab'){e.preventDefault();a.focus()}}</script>", "", "<dialog id=d><button>Sí, borrar</button> <button>Cancelar</button></dialog><a href='#c'>Uno</a> <a href='#e'>Dos</a> <a href='#f'>Tres</a><script>d.showModal()</script>"),
    "I-14 solo clic": ("FALLA", ".b{cursor:pointer;background:#eee}", "<div class=b id=x>Guardar</div><script>x.addEventListener('click',()=>1)</script>", ".b{cursor:pointer;background:#eee}", "<div class=b id=x><a href='#z'>Abrir</a></div><script>x.addEventListener('click',()=>1);document.body.addEventListener('click',()=>1)</script>"),
    "T-03": ("FALLA", ".a,.b{position:absolute;top:120px;left:20px}.b{top:124px;left:40px}", "<div class=a>Texto de abajo</div><div class=b>Otro texto encima</div>", ".a,.b{position:absolute;top:120px;left:20px;background:#fff}.b{top:124px;left:40px}p{line-height:1}", f"<div class=a>Texto de abajo</div><div class=b>Tapa al otro a propósito</div><p>{P}"),
    "T-01": ("FALLA", "", "<script>noExiste()</script>", "", "<script>console.warn('solo aviso')</script>"),
    "T-02": ("FALLA", "", "<img src='no-hay.png' alt='Foto'>", "", f"<img src='{PIXEL}' alt='Foto'>"),
    "V-89": ("FALLA", "", "<script>document.documentElement.removeAttribute('lang')</script><p>Hola", "", "<p>Hola"),
    "V-89 idioma equivocado": ("FALLA", "", f"<script>document.documentElement.lang='en'</script><p>{P * 5}", "", f"<p>{P * 5}"),
    "W-1.1.1": ("FALLA", "", f"<img src='{PIXEL}' width=50 height=50>", "", f"<img src='{PIXEL}' width=50 height=50 alt=''>"),
    "W-1.3.1 sin h1": ("FALLA", "", "<script>document.querySelector('h1').remove()</script><h2>Parte</h2>", "", "<h2>Parte</h2>"),
    "W-1.3.1 salto": ("aviso", "", "<h2>Parte</h2><h4>Detalle</h4>", "", "<h2>Parte</h2><h3>Detalle</h3><h2>Otra</h2>"),
    "V-27": ("aviso", "body{background:#111;color:#eee}p{color:#8a8a8a}", "<p>Gris que pasa WCAG de noche", "body{background:#111;color:#eee}p{color:#ccc}", "<p>Gris más claro"),
    "V-02": ("aviso", "p{font-size:10px}", "<p>Letra chica", "", "<p>Agua: H<sub style='font-size:10px'>2</sub>O"),
    "V-02 de 12 a 13": ("aviso", "p{font-size:12.5px}", "<p>Letra chica", "p{font-size:13px}", "<p>Letra en el piso"),
    "V-09": ("aviso", "", "".join(f"<p style='font-size:{n}px'>Texto {n}" for n in (12, 13, 14, 15, 17, 18, 19, 21)), "", "".join(f"<p style='font-size:{n}px'>Texto {n}" for n in (12, 14, 20))),
    "V-10 pesos": ("aviso", "", "".join(f"<p style='font-weight:{n}'>Texto" for n in (400, 500, 600, 800)), "", "<p>Texto <b>fuerte</b>"),
    "V-10 delgada": ("aviso", "p{font-weight:300}", "<p>Delgada", "p{font-weight:300;font-size:32px}", "<p>Delgada"),
    "V-15": ("aviso", "", "<p style='font-family:serif'>Uno<p style='font-family:cursive'>Dos<p style='font-family:fantasy'>Tres", "", "<p>Uno <code>dos</code>"),
    "V-50": ("aviso", "div{height:60px;margin:8px 0;background:#eee}", "".join(f"<div style='border-radius:{n}px'></div>" for n in (2, 5, 8, 12, 16)), "div{height:60px;margin:8px 0;background:#eee}", "".join(f"<div style='border-radius:{n}px'></div>" for n in (8, 8, 50))),
    "V-79": ("aviso", "div{height:60px;margin:8px 0}", "".join(f"<div style='border:1px solid {c}'></div>" for c in ("#ccc", "#ddd", "#bbb", "#aaa")), "div{height:60px;margin:8px 0}", "<div style='border:1px solid #ccc'></div>" * 4),
    "V-31": ("aviso", "div{height:60px;margin:8px 0}", "".join(f"<div style='background:hsl({h} 80% 45%)'></div>" for h in (0, 40, 90, 150, 210, 270, 320)), "div{height:60px;margin:8px 0}", "<div style='background:hsl(210 80% 45%)'></div><div style='background:#eee'></div>"),
    "V-04": ("aviso", "p{max-width:500px;line-height:1.15}", f"<p>{P * 2}", "p{max-width:500px}", f"<p>{P * 2}"),
    "V-04 lista corta a 1.35": ("aviso", "li{max-width:200px;line-height:1.35}", "<ul><li>Dos renglones apretados en una lista</ul>", "li{max-width:200px;line-height:1.4}h2,td,button{max-width:200px;line-height:1.15}", "<h2>Un título de dos renglones va más junto</h2><ul><li>Dos renglones con aire en una lista</ul><button>Un botón que baja de renglón aquí</button>"),
    "V-07": ("aviso", "", f"<p>{P * 4}", "p{max-width:65ch}", f"<p>{P * 4}", {"anchos": (1400,), "modo": "leer"}),
    "V-17": ("aviso", "p{max-width:300px;text-align:center}", f"<p>{P}", "p{max-width:300px}", f"<p>{P}"),
    "V-01": ("aviso", "p{font-size:13px;max-width:500px}", f"<p>{P}" * 3, "p{font-size:16px;max-width:500px}", f"<p>{P}" * 3),
    "V-01 un solo texto a 15": ("aviso", "p{font-size:15px}", "<p>Un solo texto corto", "td,li{font-size:15px}nav,button,label,.n{font-size:14px}", "<nav><a href='#a'>Un menú con letra de apoyo</a></nav><p>Este es el texto que se lee, a dieciséis.<p class=n>Nota de apoyo<ul><li>Renglón denso<li>Otro renglón denso<li>Y otro más, también a quince</ul><table><tr><td>Una celda densa con bastante texto para que pese en la cuenta</table><button>Guardar todo</button> <label>Etiqueta <input></label>"),
    "V-01 puros renglones cortos": ("aviso", "li{font-size:14px}", "<ul>" + "<li>Factura 1042" * 5 + "</ul>", "p{font-size:14px}", "<p>3 documentos"),
    "V-01 en modo leer": ("aviso", "p{font-size:15px}", f"<p>{P}", "", f"<p>{P}", {"modo": "leer"}),
    "V-39": ("aviso", "", "".join(f"<div style='padding:{n}px;margin:{n + 2}px'>Caja</div>" for n in (5, 7, 11, 13, 17, 19)), "", "".join(f"<div style='padding:{n}px'>Caja</div>" for n in (4, 8, 8, 16, 24, 32))),
    "V-41": ("aviso", "p{margin:0 0 16px}h2{margin:0 0 16px}", "<p>Uno<h2>Título</h2><p>Dos", "p{margin:0 0 16px}h2{margin:40px 0 8px}", "<p>Uno<h2>Título</h2><p>Dos"),
    "V-40": ("aviso", ".g>*{display:block;margin-bottom:12px}.g{margin:0}", "<div class=g><b>Nombre</b><span>Ana</span></div>" * 4, ".g>*{display:block;margin-bottom:4px}.g{margin-bottom:24px}", "<div class=g><b>Nombre</b><span>Ana</span></div>" * 4),
    "V-66": ("aviso", ".a{border-radius:16px;padding:6px;background:#ddd}.b{border-radius:16px;height:80px;background:#fff}", "<div class=a><div class=b></div></div>", ".a{border-radius:16px;padding:6px;background:#ddd}.b{border-radius:10px;height:80px;background:#fff}", "<div class=a><div class=b></div></div><div class=a style='padding:20px'><div class=b></div></div>"),
    "V-78": ("aviso", ".m{margin-left:2px}", "<div><p>Uno<p>Dos<p class=m>Tres<p>Cuatro</div>", ".m{margin-left:24px}", "<div><p>Uno<p>Dos<p class=m>Tres<p>Cuatro</div>"),
    "V-77": ("aviso", "button,input{box-sizing:border-box;height:40px;font-size:16px}button{height:36px}", "<div><input aria-label=Busca> <button>Buscar</button></div>", "button,input{box-sizing:border-box;height:40px;font-size:16px}", "<div><input aria-label=Busca> <button>Buscar</button></div>"),
    "V-63": ("aviso", "table{width:100%}td{font-variant-numeric:tabular-nums}", filas(5), "table{width:100%}td:last-child,th:last-child{text-align:right;font-variant-numeric:tabular-nums}", filas(5)),
    "V-64": ("aviso", "td{height:60px}", filas(30, "style='text-align:right'"), "td{height:60px}th{position:sticky;top:0;background:#fff}", filas(30, "style='text-align:right'")),
    "V-71": ("aviso", "button{transition:all .2s}", "<button>Ir</button>", "button{transition:opacity .2s}", "<button>Ir</button>"),
    "I-41": ("aviso", "div{transition:height .2s}", "<div>Panel</div>", "div{transition:transform .2s}", "<div>Panel</div>"),
    "I-38": ("aviso", "button{transition:opacity .9s}", "<button>Ir</button>", "button{transition:opacity .15s}", "<button>Ir</button>"),
    "I-42": ("aviso", "@keyframes g{to{transform:rotate(1turn)}}div{width:40px;height:40px;background:#ddd;animation:g 1s linear infinite}", "<div></div>", "@keyframes g{to{transform:rotate(1turn)}}div{width:40px;height:40px;background:#ddd;animation:g 1s linear infinite}@media(prefers-reduced-motion:reduce){div{animation:none}}", "<div></div>"),
    "V-69": ("aviso", "a:hover{font-weight:700}", "<nav><a href='#a'>Inicio</a> <a href='#b'>Ventas</a></nav>", "a:hover{color:#00c}", "<nav><a href='#a'>Inicio</a> <a href='#b'>Ventas</a></nav>"),
    "V-70": ("aviso", "button:hover{padding:12px 24px}", "<button>Uno</button> <button>Dos</button>", "button:hover{transform:scale(1.1)}", "<button>Uno</button> <button>Dos</button>"),
    "V-47": ("aviso", "button{background:#15c;color:#fff;border:0;padding:12px}", "<form><button>Guardar</button> <button>Enviar</button></form>", "button{background:#15c;color:#fff;border:0;padding:12px}.s{background:none;color:#111;border:1px solid #777}", "<form><button>Guardar</button> <button class=s>Cancelar</button></form>"),
    "V-86": ("aviso", "", "<p>Cargando...", "", "<p>Cargando… <code>a...b</code>"),
    "V-22": ("aviso", "", "<p>Eso -- dijo -- ya no", "", "<p>Eso —dijo— ya no; usa <code>git --help</code>"),
    "V-87": ("aviso", "", "<p>Le dicen \"la buena\" aquí", "", "<p>Le dicen “la buena” aquí"),
    "V-21": ("aviso", "", "<p>Seguro que quieres borrarlo?", "", "<p>Oye, ¿seguro que quieres borrarlo? ¡Listo! ¿Uno, dos o tres?"),
    "V-88": ("aviso", "", "<p>Bajó a -12 grados", "", "<p>Bajó a −12 grados, de 2020-12-01 a A-12"),
    "V-85": ("aviso", "p{max-width:200px}", "<p>El archivo pesa como 25 MB y tarda en subir", "p{max-width:200px}", "<p>El archivo pesa como 25&nbsp;MB y tarda en subir"),
    "V-90": ("aviso", "p{width:120px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}", "<p>Un nombre muy largo que no cabe", "p{width:120px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}", "<p title='Un nombre muy largo que no cabe'>Un nombre muy largo que no cabe"),
    "V-96": ("aviso", "", f"<div id=x></div><p>{P * 6}<script>requestAnimationFrame(()=>setTimeout(()=>{{x.style.height='400px';x.className='ya'}},90))</script>", "", f"<div id=x style='height:400px'></div><p>{P * 6}<script>requestAnimationFrame(()=>setTimeout(()=>{{x.style.background='#eee';x.className='ya'}},90))</script>", {"espera": "#x.ya"}),
    "V-98": ("aviso", "input{font-size:14px}", "<label>Correo <input value=a></label>", "input{font-size:16px}", "<label>Correo <input value=a></label>", {"anchos": (375,)}),
    "T-04": ("aviso", "", "<script>document.querySelector('meta[name=viewport]').remove()</script>", "", ""),
    "T-05": ("mirar", "", "<iframe srcdoc='<p>Dentro' title=Mapa></iframe>", "", ""),
}
CIFRA = lambda n: f"<div class=c><h3>⚡ Rápido</h3><p>Texto de una tarjeta cualquiera, para rellenar.</p></div>" * n
MOLDE = (".h{background:linear-gradient(90deg,#6366f1,#a855f7);color:#fff}.g{background:linear-gradient(#6366f1,#a855f7);background-clip:text;color:transparent}.c{border-left:4px solid #6366f1;border-radius:12px;padding:24px;margin:8px;min-height:90px;background:#fafafa;box-shadow:0 20px 60px rgba(0,0,0,.2);backdrop-filter:blur(8px)}body{text-align:center}", f"<h2 class=g>Potencia tu flujo</h2><div class=h>Hola</div>{CIFRA(6)}")


class SinFotos(ojo.Revision):
    def captura(self, w, tema): "Las capturas tardan más que medir, y tienen su propia prueba."


@unittest.skipUnless(ojo.navegador() or os.environ.get("CI"), "sin Chromium, Chrome, Brave ni Edge")          # en el CI no se saltan: si falta el navegador, que falle
class Paginas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Todas las páginas de una vez, repartidas entre varios navegadores: una por una tardarían minutos."""
        p = mock.patch.object(ojo, "PAUSA", .02); p.start(); cls.addClassCleanup(p.stop)
        cls.t = tempfile.mkdtemp(prefix="ojo-prueba-"); cls.addClassCleanup(shutil.rmtree, cls.t, True); cls.r = {}; navs = []; mio = threading.local(); cls.addClassCleanup(lambda: [n.cierra() for n in navs])
        def corre(x):
            clave, css, cuerpo, op = x; f = Path(cls.t, re.sub(r"\W", "-", "-".join(clave)) + ".html"); f.write_text(BASE.format(css=css, cuerpo=cuerpo), encoding="utf-8")
            if not hasattr(mio, "n"): mio.n = ojo.Navegador(ojo.navegador()); navs.append(mio.n)
            cls.r[clave] = SinFotos(f.as_uri(), mio.n, f.with_suffix(""), op.get("anchos", (800,)), op.get("modo", "operar"), op.get("espera")).corre()
        xs = [((k, lado), c[i], c[i + 1], c[5] if len(c) > 5 else {}) for k, c in CASOS.items() for lado, i in (("mala", 1), ("buena", 3)) if c[0] or lado == "buena"] + [(("molde", "mala"), *MOLDE, {})]
        cls.nav = ojo.Navegador(ojo.navegador()); navs.append(cls.nav)
        with ThreadPoolExecutor(min(6, max(2, os.cpu_count() or 2))) as e: list(e.map(corre, xs))

    def hay(self, k, lado): return [(h["clase"], h["regla"], h["que"], h["donde"], h["mide"]) for h in self.r[k, lado].hallazgos.values()]

    def test_las_buenas_no_traen_ninguna_falla(self):
        for k in CASOS:
            with self.subTest(k): self.assertEqual([h for h in self.hay(k, "buena") if h[0] == "FALLA"], [])

    def test_las_malas_no_traen_mas_falla_que_la_suya(self):
        for k, c in CASOS.items():
            if c[0]:
                with self.subTest(k): self.assertEqual({h[1] for h in self.hay(k, "mala") if h[0] == "FALLA"}, {k.split()[0]} if c[0] == "FALLA" else set())

    def test_senales_de_molde(self):
        s = " ".join(self.r["molde", "mala"].senales)
        for x in ("morado-azul", "texto con degradado", "franja", "emojis", "todo centrado", "tarjetas iguales", "esmerilado", "sombras"): self.assertIn(x, s)
        self.assertEqual(self.r["V-24 texto pálido", "buena"].senales, []); self.assertNotIn("FALLA P", self.r["molde", "mala"].reporte())

    def test_solo_se_mide_el_oscuro_si_existe(self): self.assertEqual((self.r["V-24 solo en oscuro", "mala"].temas, self.r["V-02", "mala"].temas), (["claro", "oscuro"], ["claro"])); self.assertIn("en oscuro", self.r["V-24 solo en oscuro", "mala"].reporte())
    def test_el_arreglo_que_propone_pasa(self):
        for h in self.r["V-24 texto pálido", "mala"].hallazgos.values(): self.assertGreaterEqual(ojo.contraste(re.search(r"con (#\w+)", h["debe"])[1], "#ffffff"), 4.5)

    def corre(self, cuerpo, *args, css=""):
        f = Path(self.t, "suelta.html"); f.write_text(BASE.format(css=css, cuerpo=cuerpo), encoding="utf-8"); s, e = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(s), contextlib.redirect_stderr(e), mock.patch.object(ojo, "Navegador", lambda ruta: self.nav), mock.patch.object(self.nav, "cierra", lambda: None): c = ojo.main([str(f), "--anchos", "800", "--salida", str(Path(self.t, "s")), *args])
        return c, s.getvalue(), e.getvalue()

    def test_los_pasos_abren_un_dialogo_antes_de_medir(self):
        cuerpo = "<button id=a onclick='d.showModal()'>Abrir</button><dialog id=d><label>Nota <input id=n></label><p id=e></p></dialog><script>n.onkeydown=e=>{if(e.key=='Enter')document.querySelector('#e').innerHTML='<span style=\"color:#ccc\">Falta algo: '+n.value+'</span>'}</script>"
        pasos = Path(self.t, "pasos.json"); pasos.write_text(json.dumps([{"clic": "button", "texto": "Abrir"}, {"escribe": "hola", "en": "#n"}, {"tecla": "Enter"}, {"espera": "#e span"}]))
        self.assertEqual(self.corre(cuerpo)[0], 0); c, s, _ = self.corre(cuerpo, "--pasos", str(pasos)); self.assertEqual(c, 1); self.assertIn("Falta algo: hola", s)
        pasos.write_text('[{"clic": ".no-hay"}]')
        with mock.patch.object(self.nav, "espera", lambda x, que, s=8, o=self.nav.espera: o(x, que, .2)): c, _, e = self.corre(cuerpo, "--pasos", str(pasos))
        self.assertEqual(c, 2); self.assertIn("paso 1: no hallé qué picar: .no-hay", e)

    BORRA = "<button onclick=\"if(confirm('¿Borrar todo?'))document.querySelector('#r').textContent='Se borró'\">Borrar</button><p id=r>Sigue ahí</p><script>onbeforeunload=e=>e.preventDefault()</script>"
    NOCHE = "@media(prefers-color-scheme:dark){body{background:#111;color:#eee}}"
    def pica(self, *args):
        """Corre con un paso que pica «Borrar» y dice qué quedó en la página y cuántas veces picó."""
        f = Path(self.t, "pica.json"); f.write_text('[{"clic": "button"}]')
        with mock.patch.object(self.nav, "paso", side_effect=self.nav.paso) as p: c, s, _ = self.corre(self.BORRA, "--pasos", str(f), *args, css=self.NOCHE); return c, s, self.nav.js("document.querySelector('#r').textContent"), p.call_count

    def test_los_dialogos_se_cancelan_salvo_que_se_pida(self):
        c, s, quedo, _ = self.pica(); self.assertEqual((c, quedo), (0, "Sigue ahí")); self.assertRegex(s, r"cancelé .*«¿Borrar todo\?»"); self.assertEqual(self.pica("--acepta-dialogos")[2], "Se borró")

    def test_los_pasos_corren_en_un_solo_tema_salvo_que_se_pidan_los_dos(self):
        c, s, _, veces = self.pica(); self.assertEqual((c, veces), (0, 1)); self.assertIn("solo claro, el otro no se revisó", s)
        c, s, _, veces = self.pica("--tema", "ambos"); self.assertEqual((c, veces), (0, 2)); self.assertIn("claro y oscuro", s); self.assertIn("solo oscuro", self.pica("--tema", "oscuro")[1])

    def test_una_pagina_vacia_no_sale_limpia(self):
        for cuerpo in ("<script>document.body.innerHTML='<div id=raiz></div>'</script>", "<script>document.body.innerHTML='<p style=opacity:0>No se ve</p><button hidden>Ni esto</button>';noExiste()</script>"):
            c, s, e = self.corre(cuerpo); self.assertEqual((c, s), (2, "")); self.assertIn("no hay contenido que medir: ¿cargó la página?", e)
        self.assertIn("noExiste", e); tarda = "<script>document.body.innerHTML='';setTimeout(()=>document.body.innerHTML='<h1 id=ya>Ya llegó</h1>',900)</script>"
        self.assertEqual([self.corre(tarda, *x)[0] for x in ((), ("--espera", "#ya"))], [2, 0]); self.assertEqual(self.corre("<script>document.body.innerHTML='<input aria-label=Busca>'</script>")[0], 0)

    def test_dice_cuantos_y_los_peores(self):
        _, s, _ = self.corre("<p>Dieciséis letras<p style='font-size:12px'>Doce<p style='font-size:11px'>Once"); self.assertRegex(s, r"V-02 .*«Once»: 2 textos; el menor, 11 px \(también 12 px en p\)"); _, s, _ = self.corre("<p style='font-size:15px'>Un texto a quince"); self.assertIn("15 px en 14 de las 14 letras de texto corrido", s)
        _, s, _ = self.corre("".join(f"<button style='display:block;height:{h}px'>B{h}</button>" for h in (40, 30, 26, 28, 60)), "--anchos", "375"); self.assertRegex(s, r"V-46 .*: 4 de 5 controles; los peores: «B26» \S+×26, «B28» \S+×28, «B30» \S+×30 →")

    def test_reporte_corto_json_completo_solo_y_capturas(self):
        mucho = "".join(f"<p class=c{i} style='color:#ff{i:02d}ff'>Texto {i}</p>" for i in range(60)); c, s, _ = self.corre(mucho); self.assertEqual(c, 1); self.assertLess(len(s.splitlines()), 46); self.assertRegex(s, r"FALLA V-24 .*\(60\)")
        self.assertTrue(all(Path(self.t, "s", x).read_bytes()[:4] == b"\x89PNG" for x in ("800-claro.png", "800-claro-primera.png"))); self.assertGreaterEqual(len(json.loads(Path(self.t, "s", "ojo.json").read_text())["hallazgos"]), 60)
        c, s, _ = self.corre(mucho, "--json", "--solo", "V-02"); self.assertEqual((c, json.loads(s)["hallazgos"]), (0, []))


def prueba(k):
    def test(self):
        clase = CASOS[k][0]; regla = k.split()[0]
        if clase: self.assertIn((clase, regla), [h[:2] for h in self.hay(k, "mala")], "la mala no se marcó")
        self.assertNotIn(regla, [h[1] for h in self.hay(k, "buena")], self.hay(k, "buena"))
    return test


for _k in CASOS: setattr(Paginas, "test_" + re.sub(r"\W+", "_", _k), prueba(_k))


class SinNavegador(unittest.TestCase):
    def test_lo_dice_y_sale_3(self):
        e = io.StringIO()
        with mock.patch.dict(os.environ, OJO_NAVEGADOR="/no/hay"), contextlib.redirect_stderr(e): self.assertEqual(ojo.main([__file__]), 3)
        self.assertIn("OJO_NAVEGADOR", e.getvalue())

    def test_lo_mal_pedido_sale_2(self):
        for a in (["no-existe.html"], [__file__, "--anchos", "x"], [__file__, "--anchos", "9"], [__file__, "--pasos", "no-hay.json"]):
            with contextlib.redirect_stderr(io.StringIO()): self.assertEqual(ojo.main(a), 2, a)

    def test_solo_con_un_id_que_no_existe_sale_2_y_dice_los_validos(self):
        e = io.StringIO()
        with contextlib.redirect_stderr(e): self.assertEqual(ojo.main([__file__, "--solo", "V-24,V-999"]), 2)
        self.assertRegex(e.getvalue(), r"no existe V-999\. Valen: I-14, .*T-01.*V-02, .*V-24.*W-1\.4\.10")

    def test_saltarse_las_pruebas_se_dice_y_en_el_CI_falla(self):
        for f, clase in (("test_ojo.py", "Paginas.test_V_02"), ("test_paleta.py", "Paletas.test_la_muestra_pasa_por_ojo_sin_fallas_ni_avisos")):
            with tempfile.TemporaryDirectory() as t:
                for ci in ("", "true"):
                    r = subprocess.run([sys.executable, "-I", str(Path(__file__).with_name(f)), clase], env={**os.environ, "OJO_NAVEGADOR": "/no/hay", "CI": ci, "TMPDIR": t}, capture_output=True, text=True)
                    self.assertEqual((r.returncode != 0, "SE SALTA: " in r.stdout), (bool(ci), not ci), f + r.stderr)


def termina():
    """unittest sale en 0 aunque se salte todo: se dice con las palabras que busca verificar.sh."""
    r = unittest.main(exit=False).result
    if r.skipped: print(f"SE SALTA: {r.skipped[0][1]}, y lo que abre páginas no se probó")
    sys.exit(not r.wasSuccessful())


if __name__ == "__main__": termina()
