#!/usr/bin/env python3
"""¿El README de un proyecto sigue diciendo la verdad? Sin modelos y sin cambiar nada.

  documentar.py revisar <carpeta>

Dice qué rutas, guiones y enlaces nombra que ya no existen, y qué se agregó a DECISIONES, CONTINUAR o PENDIENTES después
de la última vez que se tocó. No ejecuta órdenes ni abre enlaces externos. Sale 0 si no halló nada roto, 1 si halló algo y
2 si no pudo revisar."""
import argparse
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
from urllib.parse import unquote

NOTAS = ('DECISIONES.md', 'CONTINUAR.md', 'PENDIENTES.md')
OMITIR = {'node_modules', 'venv', '__pycache__', 'vendor', 'target', 'build', 'dist'}
ORDEN = re.compile(r'^(?:python[\d.]*|bash|sh|node|ruby|npm|pnpm|yarn|bun|make|git|uv|cargo|docker|go|pip3?|pytest|npx)\b|^\./')
GUION = ('.py', '.js', '.sh', '.rb', '.ts')
TITULOS = 5
FUERA = re.compile(r'[\w+-]+:|/|~|\$|[\d.]+$')           # dirección web, ruta de la máquina, variable o un número
MOLDE = re.compile(r'NN|AAAA|YYYY|[*<{]')                # specs/NNN-tema, <carpeta>, *.md: no nombran un archivo


def referencias(texto):
    """(renglón, tipo, lo que nombra): enlaces, órdenes y archivos entre comillas invertidas."""
    bloque = lejos = False
    for i, linea in enumerate(texto.splitlines(), 1):
        if linea.strip().startswith(('```', '~~~')):
            bloque, lejos = not bloque, False
            continue
        lejos = lejos or bloque and bool(re.match(r'\s*(?:\$ )?cd\s+["\']?(?:[~/$]|\.\.)', linea))
        if lejos:
            continue   # lo que sigue corre en otra carpeta
        for enlace in re.findall(r'\]\((<[^>]+>|[^)\s]+)|^\s*\[[^]]+\]:\s*(\S+)|(?:href|src)=["\']([^"\']+)', linea):
            yield i, 'enlace', ''.join(enlace).strip('<>')
        for s in [linea] if bloque else re.findall(r'`([^`]+)`', linea):
            s = s.strip().removeprefix('$ ').strip()
            if (bloque and s and not s.startswith('#')) or (ORDEN.match(s) and (' ' in s or s.startswith('./'))):
                yield i, 'orden', s
            elif not bloque and re.fullmatch(r'[\w./-]+(?:\.[a-zA-Z0-9]{1,8}|/)', s):
                yield i, 'mencion', s


def de_aqui(s, p):
    """Sin enlace no se sabe si habla de este proyecto: un README también nombra lo de otro repositorio y lo que aparece al
    correr algo. Solo cuenta lo que estaría en una carpeta que sí existe aquí, o un `./guion.sh` de la raíz."""
    partes = Path(s).parts
    return (p / partes[0]).is_dir() if len(partes) > 1 else s.startswith('./') and s.endswith(GUION)


def nombres(p):
    """Los archivos del proyecto por su nombre, sin lo oculto ni lo que se instala o se genera."""
    vistos = set()
    for _, dirs, files in os.walk(p):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in OMITIR]
        vistos.update(files)
    return vistos


def git(p, *args):
    try:
        r = subprocess.run(['git', '-c', 'core.fsmonitor=false', '-C', str(p), *args], capture_output=True, text=True, timeout=30,
                           env=dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1'))
    except FileNotFoundError:
        return None   # sin git instalado se compara por fecha de modificación
    return r.stdout.strip() if r.returncode == 0 else None


def rotas(texto, p):
    fallas, hay = [], nombres(p)
    for i, tipo, s in referencias(texto):
        if tipo == 'orden':
            try:
                args = shlex.split(s, comments=True)
            except ValueError:
                continue
            if args[:2] in (['npm', 'run'], ['pnpm', 'run']) and len(args) > 2 and (p / 'package.json').is_file():
                try:
                    trae = json.loads((p / 'package.json').read_text(encoding='utf8'))
                except ValueError:
                    trae = None   # a medio editar: la orden tampoco correría
                if args[2] not in ((trae.get('scripts') or {}) if isinstance(trae, dict) else {}):
                    fallas.append(f'{i}: package.json no trae «{args[2]}»')
                continue
            s = next((a for a in args if a.startswith('./') or a.endswith(GUION)), '')
        s = unquote(re.split('[?#]', s)[0])
        if not s or FUERA.match(s) or MOLDE.search(s) or (p / s).exists():
            continue
        if tipo != 'enlace' and (not de_aqui(s, p) or Path(s).name in hay):
            continue   # lo último: lo nombra con otra carpeta, o la orden hace `cd` antes
        if git(p, 'check-ignore', '--', s, s.rstrip('/') + '/'):
            continue   # git lo ignora a propósito: se genera o se guarda aparte
        fallas.append(f'{i}: no existe {s}')
    return fallas


def revisar(p):
    readme = p / 'README.md'
    if not readme.is_file():
        raise ValueError(f'{p} no tiene README.md')
    fallas = rotas(readme.read_text(encoding='utf8', errors='replace'), p)
    for f in fallas:
        print('README.md:' + f)
    desde = git(p, 'log', '-1', '--format=%H', '--', 'README.md')
    for n in () if desde and git(p, 'status', '--porcelain', '--', 'README.md') else NOTAS:   # si lo están cambiando ahora, no hay «después»
        if desde and git(p, 'ls-files', '--', n):   # una nota que git no sigue se compara por fecha
            nuevos = [x[1:].strip() for x in (git(p, 'diff', '--no-ext-diff', '--no-textconv', '-U0', desde, '--', n) or '').splitlines()
                      if x.startswith('+') and not x.startswith('+++ ') and x[1:].strip()]
            titulos = [x for x in nuevos if x.startswith('#')]
            if nuevos:
                print(f'{n}: {len(nuevos)} renglones posteriores al README' + (f'; los últimos {TITULOS} títulos de {len(titulos)}:' if len(titulos) > TITULOS else ''))
                for x in titulos[-TITULOS:]:
                    print('   ' + x)
        elif (p / n).is_file() and (p / n).stat().st_mtime > readme.stat().st_mtime:
            print(f'{n}: más nuevo que el README')
    print(f'{len(fallas)} referencias rotas. No se corrió ninguna orden ni se abrió ningún enlace externo.')
    return int(bool(fallas))


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('accion', choices=['revisar'])
    a.add_argument('carpeta', type=Path)
    x = a.parse_args(argv)
    try:
        return revisar(x.carpeta.expanduser().resolve(strict=True))
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        print(f'documentar: {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
