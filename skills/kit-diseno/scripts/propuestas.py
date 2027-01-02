#!/usr/bin/env python3
"""propuestas.py — enseñar antes de terminar: junta tus versiones en una página para que la persona escoja mirando, y recuerda en imagen qué escogió y qué dejó.

  propuestas.py gusto [pieza]     ANTES de diseñar: hojas con lo que ha escogido y lo que ha dejado. Ábrelas
  propuestas.py hacer escoge.html "Qué es" anaquel=a.html cifra=b.html [cortina=c.html …] [--ancho 1440 --alto 900]
  propuestas.py anotar <pieza> escoge.html --escogio 2 [--nota "sus palabras"]     pieza: pantalla, tablero, lamina, pagina, tienda, cartel, 3d… Con dos: --escogio 1,3. Si ninguna: --escogio ninguna

El nombre antes del «=» es la idea de esa versión. Cada una se retrata a su medida, sin decir cuál es cuál. En la Mesa de pi su elección te llega sola; en otro lado, abre la página y pídele el número.
Por qué en imagen: sin ver sus elecciones, tres modelos predijeron qué escogería una persona 26 de 60 veces; viéndolas, 73 de 108.
Lo que escoge se guarda en esta computadora (~/.local/state/kit-chema/gusto/). El agente abre esas hojas, así que le llegan al modelo que uses: una pieza confidencial no se anota."""
import argparse, base64, datetime, html, json, os, re, struct, subprocess, sys, tempfile, uuid
from pathlib import Path

sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
import ojo

GUSTO = Path(os.environ.get("KIT_GUSTO", Path.home() / ".local/state/kit-chema/gusto")); ANCHO, TOPE = 1500, 1500      # de una hoja: más grande, el modelo la achica y ya no se ve
PAGINA = """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>__TITULO__</title><style>
:root{--fondo:#f6f4ef;--letra:#1d1a17;--suave:#625a52;--linea:#d9d2c7;--acento:#b3243d;--sobre:#fff;color-scheme:light}:root[data-tema=oscuro]{--fondo:#131011;--letra:#ece5db;--suave:#b9aea2;--linea:#3a3033;--acento:#f25b70;--sobre:#1a0d10;color-scheme:dark}@media (prefers-color-scheme:dark){:root:not([data-tema]){--fondo:#131011;--letra:#ece5db;--suave:#b9aea2;--linea:#3a3033;--acento:#f25b70;--sobre:#1a0d10;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--fondo);color:var(--letra);font:16px/1.5 system-ui,"Noto Sans",sans-serif}main{max-width:1720px;margin:auto;padding:28px 28px 120px}h1{font-size:28px;line-height:1.2;margin:0;font-weight:600}p{margin:6px 0 0;color:var(--suave)}
.todas{display:grid;gap:28px;margin-top:24px;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr))}figure{margin:0}.foto{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in;outline:1px solid var(--linea);border-radius:4px;overflow:hidden}.foto img{width:100%;display:block}figure.si .foto{outline:4px solid var(--acento)}figcaption{display:flex;gap:12px;align-items:center;margin-top:10px}figcaption b{font-size:20px;min-width:1.2em}
button{font:inherit;color:inherit;min-height:44px;padding:0 18px;border:1px solid var(--suave);border-radius:6px;background:none;cursor:pointer}button[aria-pressed=true],button.manda{background:var(--acento);border-color:var(--acento);color:var(--sobre);font-weight:600}button:disabled{opacity:.45;cursor:not-allowed}:focus-visible{outline:2px solid var(--acento);outline-offset:2px}
.pie{position:fixed;inset:auto 0 0;background:var(--fondo);border-top:1px solid var(--linea);padding:12px 28px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}.pie input{flex:1 1 320px;font:inherit;color:inherit;background:transparent;border:1px solid var(--suave);border-radius:6px;min-height:44px;padding:0 12px}dialog{width:97vw;max-width:none;max-height:97vh;padding:0;border:0;background:none}dialog img{display:block;max-width:100%;max-height:96vh;margin:auto}dialog::backdrop{background:#000d}
</style></head><body><main><h1>__TITULO__</h1><p>Es lo mismo resuelto de __CUANTAS__ formas. Pícale a una para verla en grande y escoge con cuál sigo.</p><div class=todas>__FOTOS__</div></main><div class=pie><input id=nota aria-label="Qué le cambiarías" placeholder="¿Le cambiarías algo? Por ejemplo: la 2, pero con la letra de la 1"><button type=button id=otra>Ninguna, prueba otras</button><button type=button class=manda id=manda disabled>Sigue con ésta</button></div><dialog><img alt=""></dialog><script>
let c=null;const q=(s)=>document.querySelector(s),d=q("dialog"),N=__NOMBRES__,ver=()=>{for(const f of document.querySelectorAll("figure")){const s=f.dataset.n===c;f.className=s?"si":"";f.querySelector("[data-e]").setAttribute("aria-pressed",s)}q("#manda").disabled=!c;q("#manda").textContent=c?"Sigue con la "+c:"Sigue con ésta"};
const manda=(v)=>{if(window.mesa){mesa.enviar(v);q(".pie").textContent="Mandado. Ya puedes cerrar esta página."}else q(".pie").textContent="Dile al agente: «"+(v.sigue?"la "+v.sigue:"ninguna, prueba otras")+(v.cambia?", "+v.cambia:"")+"»."};
document.addEventListener("click",(e)=>{const b=e.target.closest("button");if(!b){if(e.target.closest("dialog"))d.close();return}if(b.classList.contains("foto")){d.querySelector("img").src=b.querySelector("img").src;d.showModal()}else if(b.dataset.e){c=c===b.dataset.e?null:b.dataset.e;ver()}else if(b.id==="manda")manda({sigue:c,idea:new TextDecoder().decode(Uint8Array.from(atob(N[c-1]),(x)=>x.charCodeAt())),cambia:q("#nota").value.trim()});else if(b.id==="otra")manda({sigue:null,cambia:q("#nota").value.trim()})});</script></body></html>"""


def retrata(pagina, ancho, alto, sale):
    nav = ojo.navegador() or sys.exit("Hace falta Chromium, Chrome, Brave o Edge para retratar las propuestas."); Path(sale).unlink(missing_ok=True)      # una captura vieja no pasa por nueva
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
            Path(t, f"{k}.b64").write_text(b); fotos.append(f'<figure data-n="{k}"><button type=button class=foto aria-label="Ver en grande la {k}"><img alt="Propuesta {k}" src="data:image/png;base64,{b}"></button><figcaption><b>{k}</b><button type=button data-e="{k}" aria-pressed=false>Ésta</button></figcaption></figure>')
        w = (ANCHO - 12 * (len(op) - 1)) // len(op); junta = Path(t, "junta.html"); junta.write_text("<!doctype html><meta charset=utf-8><style>body{margin:0;display:flex;gap:12px;background:#fff;font:600 20px system-ui,sans-serif}figure{margin:0;width:%dpx}img{display:block;width:100%%}</style>" % w + "".join(f'<figure>{k}<img src="data:image/png;base64,{Path(t, f"{k}.b64").read_text()}"></figure>' for k in range(1, len(op) + 1)), encoding="utf-8")
        s = Path(a.salida); s.parent.mkdir(parents=True, exist_ok=True); juntas = s.with_suffix(".png"); retrata(junta, ANCHO, round(w * a.alto / a.ancho) + 30, juntas.resolve())
    t = html.escape(a.titulo)
    s.write_text(PAGINA.replace("__TITULO__", t).replace("__CUANTAS__", str(len(op))).replace("__FOTOS__", "".join(fotos)).replace("__NOMBRES__", json.dumps([base64.b64encode(n.encode()).decode() for n, _, _ in op])), encoding="utf-8")
    print(f"{s}\nOrden: " + ", ".join(f"{k} {n}" for k, (n, _, _) in enumerate(op, 1)) + f"\n{juntas}   las {len(op)} juntas, para que las compares tú\nEnséñale la página (en pi: `mostrar`, con abrir=true) y espera su elección. Después: propuestas.py anotar.")


def guarda(pieza, titulo, si, no, nota="", fecha=None):
    """Una elección: si y no son listas de (idea, png, número que tenía en la página). Queda como una tira: a la izquierda y en verde lo que escogió; después, en gris, lo que dejó. El número se conserva porque la nota puede decir «con la letra de la 1»."""
    todas = [(*x, True) for x in si] + [(*x, False) for x in no]; largo = max(min(h / a, 2.4) for _, b, *_ in todas for a, h in [struct.unpack(">II", b[16:24])]); w = int(min(560, (ANCHO - 20 - 14 * (len(todas) - 1)) // len(todas), 720 / largo)); alto = round(largo * w)      # la de celular sale angosta, no cortada
    pie = html.escape(f"{pieza} · {titulo}" + (f" · dijo: «{nota}»" if nota else "")); i = uuid.uuid4().hex[:10]; GUSTO.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="propuestas-") as t:
        for k, (_, b, *_) in enumerate(todas): Path(t, f"{k}.png").write_bytes(b)
        Path(t, "tira.html").write_text("<!doctype html><meta charset=utf-8><style>body{margin:0;padding:8px 10px;background:#fff;font:600 17px system-ui,sans-serif;color:#222}div{display:flex;gap:14px;align-items:flex-start}figure{margin:0;width:%dpx}figcaption{height:26px}img{display:block;width:100%%;max-height:%dpx;object-fit:cover;object-position:top;box-sizing:border-box;border:5px solid #b9b9b9}.si{color:#0a7d33}.si img{border-color:#0a7d33}p{margin:6px 0 0;font-weight:400;height:24px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}</style><div>" % (w, alto) + "".join(f"<figure class={'si' if s else 'no'}><figcaption>{'ESCOGIÓ' if s else 'DEJÓ'} la {n}</figcaption><img src={k}.png></figure>" for k, (_, _, n, s) in enumerate(todas)) + f"</div><p>{pie}</p>", encoding="utf-8")
        retrata(Path(t, "tira.html"), ANCHO, alto + 74, GUSTO / f"{i}.png")
    with (GUSTO / "elecciones.jsonl").open("a", encoding="utf-8") as f: f.write(json.dumps({"fecha": fecha or f"{datetime.date.today()}", "pieza": pieza, "titulo": titulo, "escogio": {str(n): i for i, _, n in si}, "dejo": {str(n): i for i, _, n in no}, "nota": nota, "tira": f"{i}.png"}, ensure_ascii=False) + "\n")


def anotar(a):
    t = Path(a.pagina).read_text(encoding="utf-8") if Path(a.pagina).is_file() else sys.exit(f"No encuentro {a.pagina}: es la página que hiciste con «hacer».")
    fotos = [base64.b64decode(x) for x in re.findall(r'src="data:image/png;base64,([^"]+)"', t)]; m = re.search(r",N=(\[[^\]]*\]),ver=", t); nombres = [base64.b64decode(x).decode() for x in json.loads(m[1])] if m else []
    if not fotos or len(fotos) != len(nombres): sys.exit(f"{a.pagina} no es una página de propuestas.")
    if not re.fullmatch(r"ninguna|\d+( *, *\d+)*", a.escogio) or (cuales := {int(x) for x in re.findall(r"\d+", a.escogio)}) - set(range(1, len(fotos) + 1)): sys.exit(f"--escogio lleva el número, del 1 al {len(fotos)}, o «ninguna». Lo que pidió cambiar va en --nota.")
    P = list(zip(nombres, fotos, range(1, len(fotos) + 1))); guarda(a.pieza, html.unescape(re.search(r"<title>(.*?)</title>", t)[1]), [x for x in P if x[2] in cuales], [x for x in P if x[2] not in cuales], a.nota.strip()); print("Anotado: " + (", ".join(nombres[k - 1] for k in sorted(cuales)) or "ninguna") + ".")


def gusto(a):
    L = []
    for r in (GUSTO / "elecciones.jsonl").read_text(encoding="utf-8").splitlines() if (GUSTO / "elecciones.jsonl").is_file() else []:
        try: x = json.loads(r); L.append({k: x[k] for k in ("fecha", "pieza", "titulo", "escogio", "dejo", "nota", "tira")})
        except (ValueError, KeyError, TypeError): continue      # un renglón a medias no tira lo demás
    L = [x for x in L[::-1] if (GUSTO / Path(str(x["tira"])).name).is_file()]; L = sorted(L, key=lambda x: x["pieza"] != a.pieza)[:16]
    if not L: print("Todavía no hay elecciones anotadas: propón una segura, una con más carácter y una que no esperaría."); return
    d = Path(tempfile.mkdtemp(prefix="gusto-")); hojas, H = [[]], 0
    for x in L:
        f = GUSTO / Path(x["tira"]).name; h = struct.unpack(">I", f.read_bytes()[20:24])[0]
        if hojas[-1] and H + h > TOPE: hojas.append([]); H = 0
        hojas[-1].append((f, h)); H += h
    for k, X in enumerate(hojas, 1):
        p = d / "hoja.html"; p.write_text("<!doctype html><style>body{margin:0}img{display:block}</style>" + "".join(f'<img src="{f.resolve().as_uri()}">' for f, _ in X), encoding="utf-8"); retrata(p, ANCHO, sum(h for _, h in X), d / f"{k}.png")
    (d / "hoja.html").unlink(); print(f"{len(L)} elecciones" + (f", primero las de «{a.pieza}»" if any(x["pieza"] == a.pieza for x in L) else "") + ". Abre las hojas, todas, antes de diseñar:"); [print(f"  {d / f'{k}.png'}") for k in range(1, len(hojas) + 1)]
    for x in L:
        if x["nota"]: print(f"  {x['pieza']}, {x['fecha']}: dijo «{x['nota']}»")
    print("Di en dos renglones qué tienen en común las que escogió y qué las que dejó. Empieza por ahí; no le repitas lo que ya dejó.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="c", required=True)
    h = s.add_parser("hacer"); h.add_argument("salida"); h.add_argument("titulo"); h.add_argument("opciones", nargs="+"); h.add_argument("--ancho", type=int, default=1440); h.add_argument("--alto", type=int, default=900)
    n = s.add_parser("anotar"); n.add_argument("pieza"); n.add_argument("pagina"); n.add_argument("--escogio", required=True); n.add_argument("--nota", default="")
    g = s.add_parser("gusto"); g.add_argument("pieza", nargs="?"); a = p.parse_args(argv); {"hacer": hacer, "anotar": anotar, "gusto": gusto}[a.c](a)


if __name__ == "__main__": main()
