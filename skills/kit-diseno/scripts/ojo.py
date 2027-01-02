#!/usr/bin/env python3
"""ojo: abre una página en un navegador de verdad y mide lo que está mal dibujado.

  python3 ojo.py pagina.html                      a 375, 768 y 1440 px, en claro y en oscuro
  python3 ojo.py http://127.0.0.1:8000 --modo operar --anchos 375,1440
  python3 ojo.py pagina.html --pasos pasos.json   pica, escribe o espera antes de medir

FALLA es norma incumplida o algo roto (sale 1); aviso es convención (no cambia la salida); mirar es lo que un programa no
decide. Sale 2 si la página no abrió, no trae nada que medir o un paso no se pudo dar, y 3 si no hay navegador. Los ids V- e
I- son los de la investigación del kit; W- es el criterio de WCAG 2.2, y T- algo técnico.

Los diálogos de confirmación se cancelan, salvo con --acepta-dialogos. Con --pasos se mide un solo tema (claro), para no
borrar ni mandar dos veces: con --tema ambos se recarga y los pasos corren otra vez en oscuro.

pasos.json es una lista; cada paso trae una de estas llaves:
  {"clic": "button.abre"}   {"clic": "button", "texto": "Guardar"}   {"escribe": "hola", "en": "#correo"}
  {"tecla": "Enter"}        {"espera": ".dialogo"}                   {"espera": 300}
"""
import argparse, base64, collections, json, os, re, select, shutil, socket, struct, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paleta import contraste

NAVEGADORES = ("chromium", "chromium-browser", "google-chrome-stable", "google-chrome", "brave", "brave-browser", "microsoft-edge", "microsoft-edge-stable",
               "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")
TECLAS = {"Tab": 9, "Enter": 13, "Escape": 27, "Space": 32, "ArrowLeft": 37, "ArrowUp": 38, "ArrowRight": 39, "ArrowDown": 40, "Backspace": 8}
PAUSA = .12                                                           # lo que se le da a la página para acomodarse tras cambiar de ancho o de tema
CLASES = ("FALLA", "aviso", "mirar")
ROLES = {"button", "link", "textbox", "searchbox", "combobox", "listbox", "checkbox", "radio", "switch", "slider", "spinbutton", "menuitem", "tab"}


class NoSePudo(Exception): """La página no abrió, un paso no se pudo dar o el navegador se cayó."""


def navegador():
    return next((r for r in map(shutil.which, [os.environ["OJO_NAVEGADOR"]] if os.environ.get("OJO_NAVEGADOR") else NAVEGADORES) if r), None)


class Navegador:
    """Lo mínimo del protocolo de DevTools sobre un WebSocket hecho con la biblioteca estándar."""
    def __init__(self, ruta):
        self.perfil = tempfile.mkdtemp(prefix="ojo-perfil-"); self.n = 0; self.b = bytearray(); self.s = None; self.acepta, self.dialogos = False, []; self.olvida()
        orden = [ruta, "--headless=new", f"--user-data-dir={self.perfil}", "--remote-debugging-port=0", "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--disable-sync", "--disable-gpu",
                 "--disable-background-networking", "--disable-component-update", "--password-store=basic", "--use-mock-keychain", "--force-color-profile=srgb", "--mute-audio", "about:blank"]
        if os.environ.get("CI") or hasattr(os, "geteuid") and os.geteuid() == 0: orden.insert(1, "--no-sandbox")          # en un contenedor la caja de arena no arranca
        self.p = subprocess.Popen(orden, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try: self.conecta()
        except BaseException: self.cierra(); raise

    def conecta(self):
        fin = time.time() + 25
        while True:
            try:
                puerto = int(Path(self.perfil, "DevToolsActivePort").read_text().split()[0])
                with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{puerto}/json", timeout=5) as r: u = urlparse(next(t for t in json.load(r) if t["type"] == "page")["webSocketDebuggerUrl"])
                break
            except (OSError, ValueError, IndexError, StopIteration):
                if time.time() > fin or self.p.poll() is not None: raise NoSePudo("el navegador no arrancó") from None
                time.sleep(.05)
        self.s = socket.create_connection((u.hostname, u.port), timeout=45)
        self.s.sendall(f"GET {u.path} HTTP/1.1\r\nHost: {u.netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        while b"\r\n\r\n" not in self.b: self.b += self.s.recv(4096)
        del self.b[:self.b.index(b"\r\n\r\n") + 4]
        for m in ("Page", "Runtime", "Log", "Network", "DOM", "Accessibility"): self.pide(m + ".enable")
        self.pide("Emulation.setFocusEmulationEnabled", enabled=True); self.pide("Emulation.setScrollbarsHidden", hidden=True)

    def cierra(self):
        """Por las buenas primero: si se le mata, sus hijos vuelven a crear el perfil después de borrarlo."""
        try: self.s and self._manda("Browser.close", {}); self.p.wait(4 if self.s else 0)
        except (OSError, subprocess.TimeoutExpired): self.p.kill(); self.p.wait()
        if self.s: self.s.close()
        for _ in range(12):
            shutil.rmtree(self.perfil, ignore_errors=True); time.sleep(.05)
            if not os.path.exists(self.perfil): break

    def _lee(self, n):
        while len(self.b) < n:
            x = self.s.recv(1 << 18)
            if not x: raise NoSePudo("el navegador se cerró a medio camino")
            self.b += x
        r = bytes(self.b[:n]); del self.b[:n]; return r

    def _mensaje(self):
        t = b""
        while True:
            a, l = self._lee(2); l &= 127
            if l == 126: l = struct.unpack(">H", self._lee(2))[0]
            elif l == 127: l = struct.unpack(">Q", self._lee(8))[0]
            t += self._lee(l)
            if a & 128: return json.loads(t) if a & 15 < 8 else {}

    def _manda(self, metodo, k):
        self.n += 1; d = json.dumps({"id": self.n, "method": metodo, "params": k}).encode(); l = len(d)
        self.s.sendall(b"\x81" + (bytes([128 | l]) if l < 126 else b"\xfe" + struct.pack(">H", l) if l < 65536 else b"\xff" + struct.pack(">Q", l)) + b"\0\0\0\0" + d); return self.n

    def pide(self, metodo, **k):
        n = self._manda(metodo, k)
        while True:
            try: m = self._mensaje()
            except TimeoutError: raise NoSePudo(f"la página no respondió en 45 s ({metodo})") from None
            if m.get("id") == n:
                if "error" in m: raise NoSePudo(f"{metodo}: {m['error'].get('message')}")
                return m["result"]
            self._oye(m.get("method"), m.get("params", {}))

    def olvida(self): self.quejas, self.vuelan, self.pedidos, self.cargo, self.ultimo = [], set(), {}, False, time.time()

    def _oye(self, que, p):
        """Lo que la página dice sin que se le pregunte: errores, recursos que fallan y diálogos que la detendrían."""
        if que == "Page.loadEventFired": self.cargo = True
        elif que == "Page.javascriptDialogOpening": sale = p["type"] == "beforeunload"; self._manda("Page.handleJavaScriptDialog", {"accept": self.acepta or sale}); sale or self.dialogos.append(p["message"])          # si no se le deja salir, la página ya no se puede recargar
        elif que == "Network.requestWillBeSent" and not p["request"]["url"].startswith("data:"): self.vuelan.add(p["requestId"]); self.pedidos[p["requestId"]] = (p["request"]["url"], p.get("type", "")); self.ultimo = time.time()
        elif que in ("Network.loadingFinished", "Network.loadingFailed"):
            self.vuelan.discard(p["requestId"]); self.ultimo = time.time()
            if que.endswith("Failed") and not p.get("canceled") and "ERR_ABORTED" not in p.get("errorText", ""): self.quejas.append(("recurso", *self.pedidos.get(p["requestId"], ("", "")), p.get("errorText") or p.get("blockedReason", "")))
        elif que == "Network.responseReceived" and p["response"]["status"] >= 400: self.quejas.append(("recurso", p["response"]["url"], p.get("type", ""), str(p["response"]["status"])))
        elif que == "Runtime.exceptionThrown": d = p["exceptionDetails"]; self.quejas.append(("consola", d.get("url", ""), "", (d.get("exception", {}).get("description") or d["text"]).split("\n")[0] + f" (renglón {d['lineNumber'] + 1})"))
        elif que == "Runtime.consoleAPICalled" and p["type"] in ("error", "assert"): self.quejas.append(("consola", (p.get("stackTrace", {}).get("callFrames") or [{}])[0].get("url", ""), "", " ".join(str(a.get("value", a.get("description", ""))) for a in p["args"]).split("\n")[0]))
        elif que == "Log.entryAdded" and p["entry"]["level"] == "error" and p["entry"]["source"] != "network": self.quejas.append(("consola", p["entry"].get("url", ""), "", p["entry"]["text"].split("\n")[0]))

    def js(self, x, **k):
        r = self.pide("Runtime.evaluate", expression=x, awaitPromise=True, returnByValue=True, **k)
        if "exceptionDetails" in r: raise NoSePudo("falló dentro de la página: " + (r["exceptionDetails"].get("exception", {}).get("description") or r["exceptionDetails"]["text"])[:400])
        return r["result"].get("value")

    def ojo(self, x, **k):
        """Corre `__ojo.x`; si la página se recargó sola y ya no está, lo vuelve a poner."""
        r = self.js(f"globalThis.__ojo?__ojo.{x}:'¬'", **k)
        if r != "¬": return r
        self.js(Path(__file__).with_name("ojo.js").read_text(encoding="utf-8") + ";0"); return self.js("__ojo." + x, **k)

    def hasta(self, listo, s):
        fin = time.time() + s
        while time.time() < fin and not listo():
            if self.b or select.select([self.s], [], [], .05)[0]: m = self._mensaje(); self._oye(m.get("method"), m.get("params", {}))

    def abre(self, url):
        if "#" in url: self.olvida(); self.pide("Page.navigate", url="about:blank"); self.hasta(lambda: self.cargo, 5)          # sin el blanco, volver a la misma dirección con # no recarga; sin esperarlo, las dos idas chocan
        self.olvida(); r = self.pide("Page.navigate", url=url)
        if r.get("errorText"): raise NoSePudo(f"no abrió {url}: {r['errorText']}")
        def listo(): calla = time.time() - self.ultimo; return self.cargo and (calla > (.35 if url.startswith("http") else .12) and not self.vuelan or calla > 1.5)          # hay páginas que nunca terminan de pedir: 1.5 s de silencio bastan
        self.hasta(listo, 25)

    def ancho(self, w, h): self.pide("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
    def medios(self, tema, quieto=False): self.pide("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": tema}, {"name": "prefers-reduced-motion", "value": "reduce" if quieto else "no-preference"}])
    def tecla(self, k, **m): [self.pide("Input.dispatchKeyEvent", type=t, key=" " if k == "Space" else k, code=k, windowsVirtualKeyCode=TECLAS.get(k, ord(k[0].upper())), **({"text": "\r"} if k == "Enter" and t == "keyDown" else {}), **m) for t in ("keyDown", "keyUp")]
    def raton(self, t, x, y): self.pide("Input.dispatchMouseEvent", type=t, x=x, y=y, **({} if t == "mouseMoved" else {"button": "left", "clickCount": 1}))

    def foto(self, zona=None, completa=False):
        """`zona` va en coordenadas de lo que está a la vista."""
        k = {"format": "png", "optimizeForSpeed": True}
        if zona: x, y = self.js("[scrollX,scrollY]"); k["clip"] = {**zona, "x": zona["x"] + x, "y": zona["y"] + y, "scale": 1}
        if completa: t = self.pide("Page.getLayoutMetrics")["cssContentSize"]; k.update(captureBeyondViewport=True, clip={"x": 0, "y": 0, "width": t["width"], "height": min(t["height"], 12000), "scale": 1})
        return self.pide("Page.captureScreenshot", **k)["data"]

    def espera(self, x, que, s=8):
        fin = time.time() + s
        while time.time() < fin:
            v = self.js(x)
            if v: return v
            time.sleep(.05)
        raise NoSePudo(f"{que}. En la página dice: «{self.js('document.body.innerText.slice(0,200)')}»")

    def paso(self, p):
        if "espera" in p: return time.sleep(p["espera"] / 1000) if isinstance(p["espera"], (int, float)) else self.espera(f"!!document.querySelector({json.dumps(p['espera'])})", f"nunca apareció {p['espera']}")
        q = p.get("clic") or p.get("en")
        if q:
            x, y = self.espera(f"(()=>{{const e=[...document.querySelectorAll({json.dumps(q)})].find(e=>e.checkVisibility()&&e.textContent.includes({json.dumps(p.get('texto', ''))}));if(!e)return 0;e.scrollIntoView({{block:'center',behavior:'instant'}});const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}})()", f"no hallé qué picar: {q} {p.get('texto', '')}".rstrip())
            for t in ("mouseMoved", "mousePressed", "mouseReleased"): self.raton(t, x, y)
        if "escribe" in p: self.pide("Input.insertText", text=p["escribe"])
        elif "tecla" in p: self.tecla(p["tecla"])
        elif not q: raise NoSePudo(f"no entiendo este paso: {json.dumps(p, ensure_ascii=False)}")
        time.sleep(.15)


class Revision:
    def __init__(self, url, nav, carpeta, anchos=(375, 768, 1440), modo="operar", espera=None, pasos=(), solo=(), tema=None):
        self.url, self.n, self.carpeta, self.anchos, self.modo, self.espera, self.pasos, self.solo = url, nav, Path(carpeta), sorted(anchos), modo, espera, pasos, set(solo)
        self.hallazgos, self.senales, self.fotos, self.temas, self.firmas, self.pide_tema = {}, [], [], [], {}, tema or ("claro" if pasos else "ambos"); nav.dialogos = []; self.carpeta.mkdir(parents=True, exist_ok=True)

    def pide(self, *reglas): return not self.solo or bool(self.solo & set(reglas))

    def suma(self, hs, donde):
        """Lo mismo visto a otro ancho o en el otro tema es un solo hallazgo."""
        for h in hs or []:
            if self.pide(h["regla"]): self.hallazgos.setdefault((h["regla"], h["que"], h["donde"], h["texto"]), {**h, "cuando": []})["cuando"].append(donde)

    def corre(self):
        t0 = time.time(); self.tema("dark" if self.pide_tema == "oscuro" else "light", True)
        if self.pide_tema == "ambos" and not self.n.ojo("sinOscuro()"): self.tema("dark", False)
        for h in self.hallazgos.values(): h.pop("i", None); h["cuando"] = list(dict.fromkeys(h["cuando"]))
        self.tardo = time.time() - t0; return self

    def tema(self, tema, primero):
        n, nombre = self.n, "claro" if tema == "light" else "oscuro"; n.medios(tema); n.ancho(self.anchos[0], 812); n.abre(self.url)
        if self.espera: n.paso({"espera": int(self.espera) if self.espera.isdigit() else self.espera})
        if primero and self.pide("V-96"): self.suma(n.ojo("cls()"), (self.anchos[0], nombre))
        n.ojo("asienta()"); n.ojo("firmaColor()")
        for i, p in enumerate(self.pasos, 1):
            try: n.paso(p)
            except NoSePudo as e: raise NoSePudo(f"paso {i}: {e}") from None
        quejas, anchos, hay = list(n.quejas), [], False                # lo que se queje mientras la mido ya no es de la página
        for w in self.anchos:
            donde = (w, nombre); self.a(w); firma = n.ojo("firmaColor()")
            if firma == self.firmas.setdefault(w, firma) and not primero: continue          # a este ancho no tiene versión oscura: medirla dos veces solo repite
            anchos.append(w); self.captura(w, nombre)
            r = n.ojo(f"mide({json.dumps(self.modo)},{json.dumps(not primero)})"); hay = hay or r["hay"]; self.senales = r["plantilla"] if primero else self.senales; self.revisa(r["hallazgos"]); self.suma(r["hallazgos"], donde)
            if primero and w in (self.anchos[0], self.anchos[-1]): self.nombres(donde); self.suma(n.ojo("soloClic(getEventListeners)", includeCommandLineAPI=True), donde); self.suma(n.ojo("espacia()"), donde)
        if not anchos: return
        if not hay: raise NoSePudo("no hay contenido que medir: ¿cargó la página? Si tarda, di qué esperar con --espera." + (f" Se quejó de: {quejas[0][3]} {quejas[0][1]}" if quejas else ""))
        self.temas.append(nombre)
        if anchos[-1] != self.anchos[-1]: self.a(anchos[-1])
        if self.pide("I-14", "I-16", "V-72"): self.foco((anchos[-1], nombre))
        if primero:
            if self.pide("V-69", "V-70"): self.cursor((self.anchos[-1], nombre))
            n.medios(tema, quieto=True); time.sleep(PAUSA); self.suma(n.ojo("sigueMoviendo()"), (self.anchos[-1], nombre)); n.medios(tema)
            if 320 not in self.anchos: self.a(320); self.suma(n.ojo("soloDesborde()"), (320, nombre))
            self.quejas(quejas)

    def a(self, w): self.n.ancho(w, 812 if w < 600 else 1024 if w < 1000 else 900); time.sleep(PAUSA); self.n.ojo("acaba()"); self.n.js("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))")

    def guarda(self, nombre, datos): (self.carpeta / nombre).write_bytes(base64.b64decode(datos)); return nombre

    def captura(self, w, tema):
        self.n.js("scrollTo({top:0,behavior:'instant'})"); self.fotos += [self.guarda(f"{w}-{tema}-primera.png", self.n.foto()), self.guarda(f"{w}-{tema}.png", self.n.foto(completa=True))]

    def revisa(self, hs):
        """Antes de decir FALLA por contraste se ve la foto: si el fondo pintado es otro y con ese sí pasa, es para mirar. De lo demás se guarda un recorte."""
        vistos = {}
        for h in hs:
            k = (h["regla"], h["donde"], h.get("fondo"))
            if h["clase"] == "FALLA" and h["regla"] == "V-24" and k not in vistos and len(vistos) < 24:
                z = self.n.ojo(f"acerca({h['i']})"); pintado = z and self.n.ojo(f"dominante('{self.n.foto(z)}')"); vistos[k] = pintado and contraste(pintado, h["color"]) >= float(h["debe"].split(":")[0]) and pintado
            if vistos.get(k): h.update(clase="mirar", que="el fondo pintado no es el que dice el código: revisa que se lea", mide=f"se ve {vistos[k]}, se calcula {h['fondo']}", foto=1)
            if h.pop("foto", 0) and self.pide(h["regla"]) and (h["regla"], h["que"], h["donde"], h["texto"]) not in self.hallazgos and sum("recorte" in f for f in self.fotos) < 12:
                z = self.n.ojo(f"acerca({h['i']},16)")
                if z: h["recorte"] = self.guarda(f"recorte-{sum('recorte' in f for f in self.fotos) + 1}.png", self.n.foto(z)); self.fotos.append(h["recorte"])

    def nombres(self, donde):
        """Lo que oye quien usa lector de pantalla, según el árbol de accesibilidad del propio navegador."""
        if self.pide("I-21"): self.suma(self.n.ojo("soloEjemplo()"), donde)
        if not self.pide("W-4.1.2", "W-3.3.2"): return
        for x in self.n.pide("Accessibility.getFullAXTree")["nodes"]:
            rol = x.get("role", {}).get("value", "")
            if x.get("ignored") or rol not in ROLES or x.get("name", {}).get("value", "").strip() or "backendDOMNodeId" not in x: continue
            try: o = self.n.pide("DOM.resolveNode", backendNodeId=x["backendDOMNodeId"])["object"]["objectId"]; r = self.n.pide("Runtime.callFunctionOn", objectId=o, functionDeclaration="function(r){return this.nodeType===1?__ojo.sinNombre.call(this,r):[]}", arguments=[{"value": rol}], returnByValue=True)
            except NoSePudo: continue                                  # el nodo se fue entre que se listó y se miró
            self.suma(r["result"].get("value"), donde)

    def foco(self, donde):
        """Tab de verdad por toda la página: se fotografía cada control con foco y sin él, y se comparan los puntos."""
        n = self.n; n.ojo("quieto()"); n.raton("mouseMoved", 0, 0); total = n.ojo("tabulables()"); vistas, igual, antes, suelto = set(), 0, None, False
        for _ in range(90):
            n.tecla("Tab"); f = n.ojo("enfocado()")
            if not f: break
            igual = igual + 1 if f["n"] == antes else 0; antes = f["n"]
            if f["marco"]:                                             # por dentro de un marco no se ve en qué va: solo se deja pasar
                if igual > 25: break
                continue
            if f["repetido"]:
                if f["modal"] or igual and igual < 9:
                    if igual: continue                                 # una fecha usa varios Tab por dentro
                    break
                if suelto and not igual: break                         # al quitarle el foco se perdió el lugar: no es culpa de la página
                n.tecla("Escape"); dando = set()
                for _ in range(12): n.tecla("Tab"); g = n.ojo("enfocado()"); dando.add(g["n"] if g and g["repetido"] and not g["marco"] else None)
                if None not in dando and len(dando) < min(5, total): self.suma(n.ojo("delFoco('FALLA','I-14','trampa de teclado: con Tab ya no se sale de aquí','no avanza ni con Esc','que Tab siga de largo')"), donde)
                break
            suelto = False
            if f["tapa"]: self.suma(n.ojo(f"delFoco('FALLA','I-16','el control con foco queda tapado','lo cubre '+{json.dumps(f['tapa'])},'scroll-padding del alto de lo que tapa')"), donde)
            if f["firma"] in vistas or len(vistas) > 24: continue
            vistas.add(f["firma"])
            if not f["zona"]: self.suma(n.ojo("delFoco('FALLA','I-16','el foco cae en algo que no se ve','fuera de la vista','que aparezca al recibir foco, o tabindex=-1')"), donde); continue
            suelto = True; con = n.foto(f["zona"]); n.ojo("suelta()"); sin = n.foto(f["zona"]); n.ojo("retoma()"); cambian, razon = (0, 1) if con == sin else n.ojo(f"difiere('{con}','{sin}')")
            if cambian < 8: self.suma(n.ojo("delFoco(" + ("'aviso','I-16','en el campo solo el cursor dice que tiene foco'" if f["campo"] else "'FALLA','I-16','el foco cae en algo que no se ve'" if f["solo"] else "'FALLA','I-16','el foco no se ve'") + ",'nada cambia al llegar con Tab'," + ("'que aparezca con foco, o que no lo reciba (visibility: hidden)'" if f["solo"] else "':focus-visible { outline: 2px solid }'") + ")"), donde)
            elif razon < 2.95: self.suma(n.ojo(f"delFoco('aviso','V-72','el foco apenas se nota','{razon}:1 entre con y sin foco','3:1')"), donde)
        n.ojo("sueltaTodo()")

    def cursor(self, donde):
        n = self.n; n.ojo("quieto()")
        for i in range(n.ojo("paraHover()")):
            p = n.ojo(f"antes({i})")
            if p: n.raton("mouseMoved", *p); self.suma(n.ojo(f"despues({i})"), donde); n.raton("mouseMoved", 0, 0)
        n.ojo("sueltaTodo()")

    def quejas(self, quejas):
        """Lo de la casa, y los estilos y letras de quien sean, es FALLA; un contador de visitas ajeno que no contesta, para mirar. Las imágenes rotas ajenas las ve ojo.js."""
        casa = lambda u: ".".join((urlparse(u).hostname or "").split(".")[-2:])
        for tipo, url, clase, dice in dict.fromkeys(quejas):
            if url.endswith("/favicon.ico") or "report-only" in dice: continue
            grave = casa(url) == casa(self.url) or not url.startswith("http") or clase in ("Stylesheet", "Font"); grave = grave and not (clase in ("Fetch", "XHR") and dice in ("401", "403"))          # así pregunta una página si ya entraste
            que = ("T-01", "error en la consola") if tipo == "consola" else ("T-02", "recurso que no carga")
            suelta = self.url.startswith("file:") and ("origin 'null'" in dice or url.startswith("file:") and "ERR_FAILED" in dice)          # se lo niega el navegador por ser archivo, no la página
            self.suma([{"clase": "FALLA" if grave and not suelta else "mirar", "regla": que[0], "que": que[1], "donde": (url.split("?")[0].rsplit("/", 1)[-1] or url)[:60], "texto": "", "mide": dice[:140], "debe": "ábrela desde un servidor: python3 -m http.server" * suelta, "url": url}], (self.anchos[-1], self.temas[0]))

    # ── reporte ──
    def grupos(self):
        g = collections.defaultdict(list)
        for h in self.hallazgos.values(): g[CLASES.index(h["clase"]), h["regla"], h["que"]].append(h)
        return sorted(g.items(), key=lambda x: (x[0][0], -len(x[1])))

    def cuando(self, h):
        ws, ts = [list(dict.fromkeys(x)) for x in zip(*h["cuando"])]; una = h["regla"] in ("I-14", "I-16", "V-72", "V-69", "V-70", "I-42", "T-01", "T-02", "V-96", "V-06", "I-21", "W-4.1.2", "W-3.3.2")
        r = ([] if una or len(ws) >= len(self.anchos) else [f"a {', '.join(map(str, ws))}"]) + (["en oscuro"] if ts == ["oscuro"] else ["en claro"] if len(self.temas) > 1 and h.get("tema") and ts == ["claro"] else [])
        return f" [{' '.join(r)}]" if r else ""

    def renglon(self, h, veces=1):
        cual = h["donde"] + (f" «{h['texto']}»" if h["texto"] else ""); mide = h["mide"] + (f" → {h['debe']}" if h["debe"] else "")
        return cual + (f" ×{veces}" if veces > 1 else "") + (": " if cual and mide else "") + mide + self.cuando(h) + (f" · {h['recorte']}" if h.get("recorte") else "")

    def reporte(self, tope=40):
        g = self.grupos(); cuenta = collections.Counter(h["clase"] for h in self.hallazgos.values()); fallas = [x for x in g if x[0][0] == 0]; otros = [x for x in g if x[0][0]]
        temas = "claro y oscuro" if len(self.temas) > 1 else f"solo {self.temas[0]}, el otro no se revisó (--tema ambos)" if self.pide_tema != "ambos" else "igual en claro y en oscuro (si el tema se cambia con un botón, pícalo con --pasos)"
        r = [f"{self.url} · {', '.join(map(str, self.anchos))} px · {temas} · modo {self.modo} · {self.tardo:.1f} s", f"{cuenta['FALLA']} FALLA · {cuenta['aviso']} avisos · {cuenta['mirar']} por mirar", ""]
        def ejemplos(hs, n):
            m = {}
            for h in hs: m.setdefault((h["donde"], h["mide"]), []).append(h)
            v = [self.renglon(x[0], len(x)) for x in sorted(m.values(), key=len, reverse=True)]; return v[:n] + ([f"y {len(v) - n} más"] if len(v) > n else [])
        por = next((n for n in (4, 3, 2, 1) if sum(min(len(hs), n + 1) + 1 for _, hs in fallas) <= tope - 16), 1)
        for (_, regla, que), hs in fallas: v = ejemplos(hs, por); r += [f"FALLA {regla} · {que}" + (f" ({len(hs)})" if len(hs) > 1 else "") + (": " + v[0] if len(v) == 1 else "")] + (["    " + x for x in v] if len(v) > 1 else [])
        cabe = max(4, tope - len(r) - 4); mirar = [x for x in otros if x[0][0] == 2]; avisos = [x for x in otros if x[0][0] == 1]; m = min(len(mirar), max(2, cabe - len(avisos))); a = min(len(avisos), cabe - m)
        for (c, regla, que), hs in avisos[:a] + mirar[:m]: r.append(f"{CLASES[c]} {regla} · {que}" + (f" ({len(hs)})" if len(hs) > 1 else "") + ": " + ejemplos(hs, 1)[0])
        resto = avisos[a:] + mirar[m:]
        if resto: r.append(f"y {len(resto)} más en ojo.json: " + ", ".join(dict.fromkeys(x[0][1] for x in resto)))
        if len(self.senales) > 1 and not self.solo: r.append(f"plantilla: trae {len(self.senales)} de 12 señales de diseño de molde: " + ", ".join(self.senales))
        if self.n.dialogos: r.append(f"diálogos que {'acepté' if self.n.acepta else 'cancelé (--acepta-dialogos los acepta)'}: " + ", ".join(f"«{x[:60]}»" for x in dict.fromkeys(self.n.dialogos)))
        return "\n".join(r + ["", f"capturas y detalle en {self.carpeta}"])

    def detalle(self): return {"url": self.url, "modo": self.modo, "anchos": self.anchos, "temas": self.temas, "segundos": round(self.tardo, 1), "carpeta": str(self.carpeta), "plantilla": self.senales, "capturas": self.fotos, "dialogos": self.n.dialogos, "hallazgos": sorted(self.hallazgos.values(), key=lambda h: CLASES.index(h["clase"]))}


def main(argv=None):
    p = argparse.ArgumentParser(prog="ojo.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pagina", help="archivo .html o dirección http(s)"); p.add_argument("--anchos", default="375,768,1440"); p.add_argument("--modo", choices=("operar", "persuadir", "leer"), default="operar", help="herramienta diaria, página pública o lectura larga: cambia el tamaño de letra y el largo de renglón que se piden")
    p.add_argument("--espera", help="selector que debe aparecer, o milisegundos"); p.add_argument("--pasos", help="archivo JSON con lo que hay que hacer antes de medir"); p.add_argument("--salida", help="carpeta de las capturas (si no, una temporal)")
    p.add_argument("--json", action="store_true", help="el detalle completo en vez del reporte corto"); p.add_argument("--solo", default="", help="ids separados por coma")
    p.add_argument("--tema", choices=("claro", "oscuro", "ambos"), help="ambos, si no hay --pasos"); p.add_argument("--acepta-dialogos", action="store_true", help="contesta que sí a lo que pregunte la página (por omisión, que no)"); a = p.parse_args(argv)
    try:
        anchos = sorted({int(x) for x in a.anchos.split(",")}); pasos = json.loads(Path(a.pasos).read_text(encoding="utf-8")) if a.pasos else []
        if not all(200 <= w <= 4000 for w in anchos): raise ValueError("los anchos van de 200 a 4000 px")
        solo = {x.strip().upper() for x in a.solo.split(",") if x.strip()}; validos = {x for f in ("ojo.py", "ojo.js") for x in re.findall(r"[\"']([VITW]-\d[\d.]*)[\"']", Path(__file__).with_name(f).read_text(encoding="utf-8"))}
        if solo - validos: raise ValueError(f"no existe {', '.join(sorted(solo - validos))}. Valen: {', '.join(sorted(validos, key=lambda x: (x[0], [int(n) for n in re.findall(r'[0-9]+', x)])))}")
    except (ValueError, OSError) as e: print(f"ojo: {e}", file=sys.stderr); return 2
    url = a.pagina
    if not re.match(r"https?://|file://", url):
        if not os.path.isfile(url): print(f"ojo: no existe {url}", file=sys.stderr); return 2
        url = Path(url).resolve().as_uri()
    ruta = navegador()
    if not ruta: print("ojo: no hallé Chromium, Chrome, Brave ni Edge. Instala uno o di cuál con OJO_NAVEGADOR=/ruta. No se midió nada.", file=sys.stderr); return 3
    nav = None
    try:
        nav = Navegador(ruta); nav.acepta = a.acepta_dialogos; r = Revision(url, nav, Path(a.salida or tempfile.mkdtemp(prefix="ojo-")).resolve(), anchos, a.modo, a.espera, pasos, solo, a.tema).corre()
    except (NoSePudo, OSError) as e: print(f"ojo: {e}", file=sys.stderr); return 2
    finally: nav and nav.cierra()
    d = r.detalle(); (r.carpeta / "ojo.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(d, ensure_ascii=False, indent=1) if a.json else r.reporte()); return int(any(h["clase"] == "FALLA" for h in d["hallazgos"]))


if __name__ == "__main__": sys.exit(main())
