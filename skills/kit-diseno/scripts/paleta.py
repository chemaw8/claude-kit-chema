#!/usr/bin/env python3
"""paleta: genera los colores de una interfaz en OKLCH, para claro y oscuro, y comprueba cada par antes de entregarlos.

  python3 paleta.py --tono 250                         azul, con neutros fríos
  python3 paleta.py --tono 30 --neutro calido --ver    además escribe paleta.html, una página de muestra

Doce pasos por función: 1-2 fondos, 3-5 componentes (normal, cursor, presionado), 6-7 bordes de adorno, 8 borde de control,
9-10 sólidos, 11-12 textos. Los cuatro estados traen solo los pasos que se usan. Sale 1, sin imprimir colores, si un par no pasa.
"""
import argparse, functools, itertools, math, re, sys
from pathlib import Path

NEUTROS = {"calido": (75, .008), "frio": (255, .01), "puro": (0, 0)}
CLARO = (.993, .98, .957, .933, .908, .875, .82, .70, .56, .52, .52, .25)          # luminosidad de partida; de la 8 en adelante se ajusta hasta que pase
OSCURO = (.178, .213, .25, .283, .318, .365, .43, .52, .56, .60, .74, .94)
CROMA = (.03, .08, .2, .33, .42, .48, .6, .75, 1, 1, .85, .35)
ESTADOS = {"exito": 155, "aviso": 80, "error": 27, "info": 250}
PASOS_ESTADO = (3, 6, 9, 11)
ROTULOS = {"exito": "Éxito", "info": "Información"}


# ── color ──
def lineal(l, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h)); x, y, z = (l + .3963377774 * a + .2158037573 * b) ** 3, (l - .1055613458 * a - .0638541728 * b) ** 3, (l - .0894841775 * a - 1.291485548 * b) ** 3
    return 4.0767416621 * x - 3.3077115913 * y + .2309699292 * z, -1.2684380046 * x + 2.6097574011 * y - .3413193965 * z, -.0041960863 * x - .7034186147 * y + 1.707614701 * z


def oklab(rgb):
    r, g, b = rgb; x, y, z = (max(0, v) ** (1 / 3) for v in (.4122214708 * r + .5363325363 * g + .0514459929 * b, .2119034982 * r + .6806995451 * g + .1073969566 * b, .0883024619 * r + .2817188376 * g + .6299787005 * b))
    return .2104542553 * x + .793617785 * y - .0040720468 * z, 1.9779984951 * x - 2.428592205 * y + .4505937099 * z, .0259040371 * x + .7827717662 * y - .808675766 * z


def en_gama(l, c, h):
    """El mismo tono y luz con la croma que cabe en sRGB: así el respaldo y el OKLCH son el mismo color."""
    cabe = lambda c: all(-.0005 <= v <= 1.0005 for v in lineal(l, c, h))
    if cabe(c): return l, c, h
    a, b = 0, c
    for _ in range(20): m = (a + b) / 2; a, b = (m, b) if cabe(m) else (a, m)
    return l, a, h


def a_hex(color): return "#" + "".join(f"{round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)):02x}" for v in (min(1, max(0, v)) for v in lineal(*color)))
def canales(x): x = x.lstrip("#"); x = "".join(c * 2 for c in x) if len(x) == 3 else x; return [int(x[i:i + 2], 16) / 255 for i in (0, 2, 4)]
def de_hex(x): return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in canales(x)]


def contraste(a, b):
    """La razón de WCAG 2.2 entre dos colores en hexadecimal."""
    x, y = sorted((sum(k * v for k, v in zip((.2126, .7152, .0722), de_hex(c))) for c in (a, b)), reverse=True); return (x + .05) / (y + .05)


def apca(texto, fondo):
    """El Lc de APCA 0.1.9, sin signo."""
    t, f = (y if y >= .022 else y + (.022 - y) ** 1.414 for y in (sum(k * v ** 2.4 for k, v in zip((.2126729, .7151522, .072175), canales(c))) for c in (texto, fondo)))
    s = abs((f ** .56 - t ** .57 if f > t else f ** .65 - t ** .62) * 1.14); return 0 if s < .1 else (s - .027) * 100


# Machado, Oliveira y Fernandes (2009), severidad 1, sobre RGB lineal.
VISTAS = {"normal": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "deuteranopía": ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.01182, .04294, .968881)), "protanopía": ((.152286, 1.052583, -.204868), (.114503, .786281, .099216), (-.003882, -.048116, 1.051998))}
def distancia(a, b, vista): return math.dist(*(oklab([sum(k * v for k, v in zip(f, de_hex(c))) for f in VISTAS[vista]]) for c in (a, b)))


@functools.cache
def separa():
    """Rojo y verde se parecen para quien tiene deuteranopía: se separan también en luz, y de las combinaciones gana la que deja más lejos a la pareja más parecida."""
    def lejos(x): v = [a_hex(en_gama(l, .12 if i == 0 else .17, x[1] if i == 0 else h)) for i, (l, h) in enumerate(zip(x[0], ESTADOS.values()))]; return min(distancia(a, b, vista) for a, b in itertools.combinations(v, 2) for vista in VISTAS)
    return max(itertools.product(itertools.product((.40, .45, .50, .54), (.80, .84), (.50, .55, .59), (.42, .48, .54)), (150, 165, 180)), key=lejos)


# ── paleta ──
class Tema:
    def __init__(self, oscuro, tono, croma, neutro):
        self.oscuro, self.base, self.lado = oscuro, OSCURO if oscuro else CLARO, 1 if oscuro else -1; self.c = {}
        h, c = NEUTROS[neutro]; self.escala("neutro", h, c); self.escala("acento", tono, croma); self.estados()

    def pon(self, k, l, c, h): self.c[k] = en_gama(l, c, h); return self.hex(k)
    def hex(self, *k): return a_hex(self.c[k[0] if len(k) == 1 else k])
    def busca(self, k, l, c, h, pasa, lado):
        """Mueve la luz de poco en poco hasta que el par pase."""
        while 0 < l < 1:
            if pasa(self.pon(k, l, c, h)): return l
            l += lado * .004
        raise ValueError(f"no hay color que pase para {k[0]} {k[1]}")

    def escala(self, f, h, c, pasos=range(1, 13), solido=None):
        gris = f == "neutro"; cr = lambda i: c * (1 if gris else CROMA[i - 1]); fondos = lambda *n: [self.hex("neutro", i) for i in n]
        for i in pasos:
            if i < 8: self.pon((f, i), self.base[i - 1], cr(i), h)
        if 8 in pasos: self.busca((f, 8), self.base[7], cr(8), h, lambda x: min(contraste(x, y) for y in fondos(1, 2, 3)) >= 3.05, self.lado)
        if 9 in pasos:
            negro = (60 <= h <= 125 and c > .05); l = solido or (.80 if negro else self.base[8]); self.c[f, "sobre"] = (.2, min(c, .03), h) if negro else (.995, 0, 0); s = self.hex(f, "sobre"); lee = lambda x: contraste(s, x) >= 4.55 and apca(s, x) >= 61
            l = self.busca((f, 9), l, c, h, lee, 1 if negro else -1)
            if 10 in pasos: self.busca((f, 10), l + (.04 if negro else -.045), c, h, lee, 1 if negro else -1)
        for i, pide in ((11, 76), (12, 91)):
            suaves = [self.hex(f, j) for j in (3, 4) if (f, j) in self.c] + fondos(3, 4)
            if i in pasos: self.busca((f, i), self.base[i - 1], cr(i), h, lambda x: all(contraste(x, y) >= 4.55 and apca(x, y) >= pide for y in fondos(1, 2)) and all(contraste(x, y) >= 4.55 and apca(x, y) >= 61 for y in suaves), self.lado)

    def estados(self):
        luces, verde = separa()
        for (f, h), l in zip(ESTADOS.items(), luces): self.escala(f, verde if f == "exito" else h, .12 if f == "exito" else .17, PASOS_ESTADO, l)

    def pares(self):
        """Todo par que la interfaz va a usar: (qué es, color, fondo, WCAG mínimo, Lc mínimo)."""
        H, r = self.hex, []
        for f in ("neutro", "acento", *ESTADOS):
            for i, lc in ((11, 75), (12, 90)):
                if (f, i) in self.c: r += [(f"texto {f}-{i} sobre {g}-{j}", H(f, i), H(g, j), 4.5, lc if g == "neutro" and j < 3 else 60) for g, j in dict.fromkeys([("neutro", 1), ("neutro", 2), ("neutro", 3), ("neutro", 4), (f, 3), (f, 4)]) if (g, j) in self.c]
            if (f, 8) in self.c: r += [(f"borde {f}-8 sobre neutro-{j}", H(f, 8), H("neutro", j), 3, 0) for j in (1, 2, 3)]
            r += [(f"texto sobre el sólido {f}-{i}", H(f, "sobre"), H(f, i), 4.5, 60) for i in (9, 10) if (f, i) in self.c]
        return r

    def parecidos(self): return [(a, b, v, distancia(self.hex(a, 9), self.hex(b, 9), v)) for a, b in itertools.combinations(ESTADOS, 2) for v in VISTAS]
    def fallas(self): return [f"{q}: {contraste(a, b):.2f}:1 y Lc {apca(a, b):.0f}, pide {w}:1 y Lc {lc}" for q, a, b, w, lc in self.pares() if contraste(a, b) < w or apca(a, b) < lc] + [f"{a} y {b} se confunden con vista {v} ({d:.3f})" for a, b, v, d in self.parecidos() if d < .08]

    def variables(self, prefijo, oklch):
        return [f"--{prefijo}-{f}-{i}: " + (f"oklch({c[0]:.4f} {c[1]:.4f} {c[2]:g})" if oklch else a_hex(c)) + ";" for (f, i), c in self.c.items()]


def css(temas, prefijo):
    claro, oscuro = temas; bloque = lambda sel, v, s="": f"{s}{sel} {{\n" + "".join(f"{s}  {x}\n" for x in v) + f"{s}}}\n"
    def juego(o, s=""): return bloque(":root", ["color-scheme: light;"] * (not o) + claro.variables(prefijo, o), s) + f"{s}@media (prefers-color-scheme: dark) {{\n" + bloque(":root:not([data-tema=claro])", ["color-scheme: dark;"] * (not o) + oscuro.variables(prefijo, o), s + "  ") + f"{s}}}\n" + bloque(":root[data-tema=oscuro]", ["color-scheme: dark;"] * (not o) + oscuro.variables(prefijo, o), s)
    return ("/* 1-2 fondos · 3-5 componentes · 6-7 bordes de adorno · 8 borde de control · 9-10 sólidos (su texto: -sobre) · 11 texto secundario · 12 texto.\n   El estado nunca va solo en el color: súmale palabra o ícono. */\n"
            + juego(False) + "@supports (color: oklch(0 0 0)) {\n" + juego(True, "  ") + "}\n")


def muestra(hoja, p):
    v = lambda x: f"var(--{p}-{x})"; tira = lambda f, n: f"<h2>{ROTULOS.get(f, f.capitalize())}</h2><div class=tira>" + "".join(f"<div><i style='background:{v(f'{f}-{i}')}'></i>{i}</div>" for i in n) + "</div>"
    avisos = "".join(f"<p class=nota style='background:{v(f + '-3')};border-color:{v(f + '-6')};color:{v(f + '-11')}'><b style='background:{v(f + '-9')};color:{v(f + '-sobre')}'>{n}</b> {t}</p>" for f, n, t in (("exito", "Listo", "El pedido se guardó."), ("aviso", "Ojo", "Quedan dos piezas."), ("error", "Error", "No se pudo cobrar la tarjeta."), ("info", "Dato", "El corte es a las 18:00.")))
    return f"""<!doctype html>
<html lang="es-MX"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Paleta</title>
<style>
{hoja}
body {{ margin: 0; padding: 32px 16px; font: 16px/1.5 system-ui, sans-serif; background: {v('neutro-1')}; color: {v('neutro-12')} }}
main {{ max-width: 720px; margin: auto }} h1 {{ margin: 0; font-size: 28px; line-height: 1.2 }} h2 {{ margin: 32px 0 8px; font-size: 16px }}
.sec {{ color: {v('neutro-11')} }} a {{ color: {v('acento-11')} }}
.tira {{ display: grid; grid-template-columns: repeat(12, 1fr); gap: 4px; font-size: 13px; text-align: center; font-variant-numeric: tabular-nums }} .tira i {{ display: block; height: 40px; border-radius: 4px }}
.fila {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 24px 0 }} .fila > * {{ font: inherit; height: 44px; padding: 0 16px; border-radius: 6px; box-sizing: border-box; border: 1px solid {v('neutro-8')}; background: {v('neutro-1')}; color: {v('neutro-12')} }}
.fila .si {{ background: {v('acento-9')}; border-color: {v('acento-9')}; color: {v('acento-sobre')} }} .fila .si:hover {{ background: {v('acento-10')} }} :focus-visible {{ outline: 2px solid {v('acento-8')}; outline-offset: 2px }}
.nota {{ margin: 8px 0; padding: 8px 12px; border: 1px solid; border-radius: 6px }} .nota b {{ padding: 2px 8px; border-radius: 4px; font-size: 14px }}
</style>
<main><h1>Así se ve la paleta</h1><p class=sec>Texto secundario, con <a href="#uso">un enlace</a> en medio.</p>
<div class=fila id=uso><button class=si>Guardar pedido</button><button>Cancelar</button><input aria-label="Folio" value="A-1042" size=10></div>{avisos}
{''.join(tira(f, range(1, 13)) for f in ('neutro', 'acento'))}{''.join(tira(f, PASOS_ESTADO) for f in ESTADOS)}</main></html>
"""


def main(argv=None):
    a = argparse.ArgumentParser(prog="paleta.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("--tono", type=float, required=True, help="0 a 360: 25 rojo, 90 amarillo, 150 verde, 250 azul, 300 morado")
    a.add_argument("--croma", type=float, default=.14, help="0 (gris) a 0.37"); a.add_argument("--neutro", choices=NEUTROS, default="frio"); a.add_argument("--prefijo", default="ui"); a.add_argument("--ver", nargs="?", const="paleta.html", metavar="ARCHIVO", help="escribe una página de muestra"); a = a.parse_args(argv)
    if not (0 <= a.tono <= 360 and 0 <= a.croma <= .37 and re.fullmatch(r"[a-z][a-z0-9-]*", a.prefijo)): print("paleta: el tono va de 0 a 360, la croma de 0 a 0.37 y el prefijo en minúsculas", file=sys.stderr); return 2
    try: temas = [Tema(o, a.tono, a.croma, a.neutro) for o in (False, True)]; mal = [f"{n}: {x}" for n, t in zip(("claro", "oscuro"), temas) for x in t.fallas()]
    except ValueError as e: mal = [str(e)]
    if mal: print("paleta: no se entrega, hay pares que no pasan:\n  " + "\n  ".join(mal), file=sys.stderr); return 1
    hoja = css(temas, a.prefijo); print(hoja, end="")
    if a.ver: Path(a.ver).write_text(muestra(hoja, a.prefijo), encoding="utf-8")
    cerca = min((d, x, y, v) for t in temas for x, y, v, d in t.parecidos())
    print(f"paleta: {sum(len(t.pares()) for t in temas)} pares comprobados con WCAG y APCA, todos pasan. Los estados más parecidos: {cerca[1]} y {cerca[2]}, a {cerca[0]:.2f} con {cerca[3]} (mínimo 0.08)." + (f" Muestra: {a.ver}" if a.ver else ""), file=sys.stderr); return 0


if __name__ == "__main__": sys.exit(main())
