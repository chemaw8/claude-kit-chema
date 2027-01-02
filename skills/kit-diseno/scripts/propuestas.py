#!/usr/bin/env python3
"""propuestas.py — enseñar antes de terminar: junta tus versiones en una página para que la persona escoja mirando, y recuerda qué escoge.

  propuestas.py hacer escoge.html "Qué es" minimal=a.html premium=b.html [grafica=c.html …] [--ancho 1440 --alto 900]
  propuestas.py anotar <pieza> --escogio minimal --entre minimal,premium,grafica [--nota "…"]     pieza: pantalla, tablero, lamina, pagina, tienda, cartel, 3d…
  propuestas.py gusto [pieza]     qué direcciones escoge, para proponer primero lo que le gusta

El nombre antes del «=» es la dirección (referencias/direcciones/). Cada versión se retrata a su medida, sin decir cuál es cuál. En la Mesa de pi su elección te llega sola; en otro lado, abre la página y pídele el número.
Lo que escoge se guarda en esta computadora (~/.local/state/kit-chema/gusto.jsonl) y no sale de ella."""
import argparse, base64, collections, datetime, html, json, os, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import ojo

GUSTO = Path(os.environ.get("KIT_GUSTO", Path.home() / ".local/state/kit-chema/gusto.jsonl")); DIRECCIONES = Path(__file__).resolve().parents[1] / "referencias/direcciones"
PAGINA = """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>__TITULO__</title><style>
:root{--fondo:#f6f4ef;--letra:#1d1a17;--suave:#625a52;--linea:#d9d2c7;--acento:#b3243d;--sobre:#fff;color-scheme:light}:root[data-tema=oscuro]{--fondo:#131011;--letra:#ece5db;--suave:#b9aea2;--linea:#3a3033;--acento:#f25b70;--sobre:#1a0d10;color-scheme:dark}@media (prefers-color-scheme:dark){:root:not([data-tema]){--fondo:#131011;--letra:#ece5db;--suave:#b9aea2;--linea:#3a3033;--acento:#f25b70;--sobre:#1a0d10;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--fondo);color:var(--letra);font:16px/1.5 system-ui,"Noto Sans",sans-serif}main{max-width:1720px;margin:auto;padding:28px 28px 120px}h1{font-size:28px;line-height:1.2;margin:0;font-weight:600}p{margin:6px 0 0;color:var(--suave)}
.todas{display:grid;gap:28px;margin-top:24px;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr))}figure{margin:0}.foto{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in;outline:1px solid var(--linea);border-radius:4px;overflow:hidden}.foto img{width:100%;display:block}figure.si .foto{outline:4px solid var(--acento)}figcaption{display:flex;gap:12px;align-items:center;margin-top:10px}figcaption b{font-size:20px;min-width:1.2em}
button{font:inherit;color:inherit;min-height:44px;padding:0 18px;border:1px solid var(--suave);border-radius:6px;background:none;cursor:pointer}button[aria-pressed=true],button.manda{background:var(--acento);border-color:var(--acento);color:var(--sobre);font-weight:600}button:disabled{opacity:.45;cursor:not-allowed}:focus-visible{outline:2px solid var(--acento);outline-offset:2px}
.pie{position:fixed;inset:auto 0 0;background:var(--fondo);border-top:1px solid var(--linea);padding:12px 28px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}.pie input{flex:1 1 320px;font:inherit;color:inherit;background:transparent;border:1px solid var(--suave);border-radius:6px;min-height:44px;padding:0 12px}dialog{width:97vw;max-width:none;max-height:97vh;padding:0;border:0;background:none}dialog img{display:block;max-width:100%;max-height:96vh;margin:auto}dialog::backdrop{background:#000d}
</style></head><body><main><h1>__TITULO__</h1><p>Es lo mismo resuelto de __CUANTAS__ formas. Pícale a una para verla en grande y escoge con cuál sigo.</p><div class=todas>__FOTOS__</div></main><div class=pie><input id=nota aria-label="Qué le cambiarías" placeholder="¿Le cambiarías algo? Por ejemplo: la 2, pero con la letra de la 1"><button type=button id=otra>Ninguna, prueba otras</button><button type=button class=manda id=manda disabled>Sigue con ésta</button></div><dialog><img alt=""></dialog><script>
let c=null;const q=(s)=>document.querySelector(s),d=q("dialog"),N=__NOMBRES__,ver=()=>{for(const f of document.querySelectorAll("figure")){const s=f.dataset.n===c;f.className=s?"si":"";f.querySelector("[data-e]").setAttribute("aria-pressed",s)}q("#manda").disabled=!c;q("#manda").textContent=c?"Sigue con la "+c:"Sigue con ésta"};
const manda=(v)=>{if(window.mesa){mesa.enviar(v);q(".pie").textContent="Mandado. Ya puedes cerrar esta página."}else q(".pie").textContent="Dile al agente: «"+(v.sigue?"la "+v.sigue:"ninguna, prueba otras")+(v.cambia?", "+v.cambia:"")+"»."};
document.addEventListener("click",(e)=>{const b=e.target.closest("button");if(!b){if(e.target.closest("dialog"))d.close();return}if(b.classList.contains("foto")){d.querySelector("img").src=b.querySelector("img").src;d.showModal()}else if(b.dataset.e){c=c===b.dataset.e?null:b.dataset.e;ver()}else if(b.id==="manda")manda({sigue:c,direccion:atob(N[c-1]),cambia:q("#nota").value.trim()});else if(b.id==="otra")manda({sigue:null,cambia:q("#nota").value.trim()})});</script></body></html>"""


def retrata(pagina, ancho, alto, sale):
    nav = ojo.navegador() or sys.exit("Hace falta Chromium, Chrome, Brave o Edge para retratar las propuestas.")
    with tempfile.TemporaryDirectory(prefix="propuestas-") as t:
        orden = [nav, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--force-color-profile=srgb", "--allow-file-access-from-files", f"--window-size={ancho},{alto}", "--virtual-time-budget=4000", f"--user-data-dir={t}", f"--screenshot={sale}", Path(pagina).resolve().as_uri()]
        if os.environ.get("CI") or hasattr(os, "geteuid") and os.geteuid() == 0: orden.insert(1, "--no-sandbox")
        subprocess.run(orden, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    if not Path(sale).is_file(): sys.exit(f"No pude retratar {pagina}.")


def hacer(a):
    op = [x.partition("=") for x in a.opciones]; mal = [x for x, (n, s, p) in zip(a.opciones, op) if not (n and s and Path(p).is_file())]
    if mal or len(op) < 2: sys.exit("Van al menos dos, cada una como nombre=archivo.html que exista." + (f" Revisa: {', '.join(mal)}" if mal else ""))
    fotos = []
    with tempfile.TemporaryDirectory(prefix="propuestas-") as t:
        for k, (n, _, p) in enumerate(op, 1):
            f = Path(t, f"{k}.png"); retrata(p, a.ancho, a.alto, f); b = base64.b64encode(f.read_bytes()).decode()
            fotos.append(f'<figure data-n="{k}"><button type=button class=foto aria-label="Ver en grande la {k}"><img alt="Propuesta {k}" src="data:image/png;base64,{b}"></button><figcaption><b>{k}</b><button type=button data-e="{k}" aria-pressed=false>Ésta</button></figcaption></figure>')
    s = Path(a.salida); s.parent.mkdir(parents=True, exist_ok=True); t = html.escape(a.titulo)
    s.write_text(PAGINA.replace("__TITULO__", t).replace("__CUANTAS__", str(len(op))).replace("__FOTOS__", "".join(fotos)).replace("__NOMBRES__", json.dumps([base64.b64encode(n.encode()).decode() for n, _, _ in op])), encoding="utf-8")
    print(f"{s}\nOrden: " + ", ".join(f"{k} {n}" for k, (n, _, _) in enumerate(op, 1)) + "\nEnséñala (en pi: `mostrar`, con abrir=true) y espera su elección. Después: propuestas.py anotar.")


def anotar(a):
    entre = [x.strip() for x in a.entre.split(",") if x.strip()]
    if a.escogio not in (*entre, "ninguna"): sys.exit(f"«{a.escogio}» no está entre {', '.join(entre)}. Si no le gustó ninguna: --escogio ninguna")
    GUSTO.parent.mkdir(parents=True, exist_ok=True)
    with GUSTO.open("a", encoding="utf-8") as f: f.write(json.dumps({"fecha": f"{datetime.date.today()}", "pieza": a.pieza, "escogio": a.escogio, "entre": entre, **({"nota": a.nota} if a.nota else {})}, ensure_ascii=False) + "\n")
    gusto(a)


def gusto(a):
    L = []
    for r in GUSTO.read_text(encoding="utf-8").splitlines() if GUSTO.is_file() else []:
        try: x = json.loads(r); L.append((str(x["pieza"]), str(x["escogio"]), list(x["entre"]), str(x.get("nota", ""))))
        except (ValueError, KeyError, TypeError): continue      # un renglón a medias no tira lo demás
    suya = [x for x in L if x[0] == a.pieza]
    if not L: print("Todavía no hay elecciones anotadas: propón una segura, una con más carácter y una que se salga de lo esperado."); return
    def cuenta(X):
        g, v = collections.Counter(x[1] for x in X), collections.Counter(d for x in X for d in x[2]); return sorted(((g[d], v[d], d) for d in v), key=lambda t: (-t[0] / t[1], -t[1], t[2]))
    for que, X in ((f"En «{a.pieza}»", suya), ("En todo", L)):
        if X: print(f"{que}: " + " · ".join(f"{d} {g} de {v}" for g, v, d in cuenta(X)))
    for n in [x[3] for x in (suya or L) if x[3]][-5:]: print(f"  dijo: {n}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="c", required=True)
    h = s.add_parser("hacer"); h.add_argument("salida"); h.add_argument("titulo"); h.add_argument("opciones", nargs="+"); h.add_argument("--ancho", type=int, default=1440); h.add_argument("--alto", type=int, default=900)
    n = s.add_parser("anotar"); n.add_argument("pieza"); n.add_argument("--escogio", required=True); n.add_argument("--entre", required=True); n.add_argument("--nota", default="")
    g = s.add_parser("gusto"); g.add_argument("pieza", nargs="?"); a = p.parse_args(argv); {"hacer": hacer, "anotar": anotar, "gusto": gusto}[a.c](a)


if __name__ == "__main__": main()
