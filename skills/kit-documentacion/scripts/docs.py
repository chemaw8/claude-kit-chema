#!/usr/bin/env python3
"""Revisa documentación Markdown sin instalar el proyecto. Uso: docs.py revisar [carpeta].

--correr ejecuta código del proyecto: úsalo solo en repos de confianza. Una copia
protege de escrituras relativas, NO impide acceder a la red ni a rutas absolutas.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import date
from html import unescape
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import tempfile
from urllib.parse import unquote

try:
    import tomllib
except ImportError:  # No exigir un paquete extra en Python 3.9 y 3.10.
    tomllib = None

EXPLICA = ('De 100 puntos resta 30 si falta el README, 10 por cada otra FALLA '
           'y 2 por aviso. Cada regla descuenta como máximo tres veces para no '
           'dejar que un problema repetido domine la nota. Piso: 0. «mirar» no '
           'descuenta. El código de salida es 1 si hay FALLA, 0 si no, 2 por error.')
OMITIR = set('.git .venv venv __pycache__ node_modules vendor target build dist .next .cache .tox .pytest_cache'.split())
CODIGO = 'py sh bash js ts mjs cjs tsx jsx go rs rb sql html css vue svelte java kt php c cpp h lua fish R swift'.split()
ENTRADAS = {'readme', 'readme.md', 'readme.markdown', 'claude.md', 'agents.md', 'continuar.md', 'decisiones.md', 'changelog.md', 'license.md', 'index.md'}
GENERADO = re.compile(r'(^|/)(dist|build|target|out|output|salidas?|resultados?|generated|node_modules|\.venv)/|\.generated\.', re.I)
EJEMPLO = re.compile(r'\b(ejemplos?|examples?|plantillas?|fictici[oa]|generad[oa]s?|(?:re)?genera|salidas?|se (?:borr|elimin|retir)ó|no existe|otro repo)\b|→|->', re.I)
PLANTILLA = re.compile(r'^(?:[-+#*]+\s*)?(?:\[ \]\s*)?TODO\b(?! OK)|\bTODO\b(?=\s*[:.\]]|\s*$)|'
                       r'(?i:(?:^|[:|])\s*por definir\b|^#*\s*<proyecto>|<una o dos frases|\{\{(?:proyecto|nombre|descripci[oó]n)\}\})')
# Lo que se escribió para contar un momento (actas, memorias, informes con fecha) no promete seguir siendo cierto: sus rutas viejas no son fallas.
CONTEXTO = re.compile(r'(^|/)(?:specs|archivo|ejemplos|examples|commands|skills|diseno|pruebas|evaluacion|casos[^/]*|tareas|investigacion|plans|research'
                      r'|memor(?:y|ias?)|councils?|actas?|historial|informes?|auditorias?|entregables|notas)(?:/|$)|/(?:plan|tasks|backlog|pendientes)\.md$|(?:^|[/_-])\d{4}-\d{2}(?:-\d{2})?[^/]*$', re.I)
MUESTRAS = {'raw', 'fixtures', 'evidencia', 'plantillas', 'templates'}
AJENO = re.compile(r'(^|/)(?:[^/]*terceros|third[-_]?party|externals?)/', re.I)          # documentación de otros: no se juzga
SECCION = re.compile(r'\b(?:instal\w*|inicio|iniciar|empezar|comenzar|primeros pasos|correr|ejecu\w*|uso|usar\w*|pruebas?|probar|verificar|desarroll\w*|'
                     r'set[ -]?up|getting started|quick[ -]?start|start\w*|run(?:ning)?|use|using|usage|test(?:s|ing)?|develop\w*)\b', re.I)
SALIDA = re.compile(r'\b(?:genera(?:d[oa]s?)?|crea|queda en|salidas?|output|build)\b', re.I)
ORDEN = re.compile(r'^(?:\$\s*)?(?:make$|(?:python[\d.]*|bash|sh|node|ruby|npm|pnpm|yarn|bun|make|git|uv|cargo|docker|go|pip3?|pytest|npx)\s+|\./\S+)')
TITULO = re.compile(r'^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$')
INLINE = re.compile(r'(`+)(.+?)\1')
ENLACE = re.compile(r'''(?<!\\)\[[^\]]*\]\(\s*(<[^>]+>|(?:[^()\s]|\([^()]*\))+)(?:\s+["'][^"']*["'])?\s*\)|^ {0,3}\[[^\]]+\]:\s*(<[^>]+>|\S+)|<(?:a|img)\b[^>]*?\b(?:href|src)=["']([^"']+)["']''', re.I)


def git(raiz, *args, entrada=None):
    # Un inventario de solo lectura no debe disparar fsmonitor ni traer objetos.
    try:
        p = subprocess.run(['git', '-c', 'core.fsmonitor=false', '-C', raiz, *args],
                           capture_output=True, text=True, errors='replace', timeout=6, input=entrada,
                           env=dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1'))
        if p.returncode == 0:
            return p.stdout
    except (OSError, subprocess.TimeoutExpired):
        return None


def inventario(raiz):
    nombres = git(raiz, 'ls-files', '-co', '--exclude-standard', '-z')
    if nombres is not None:
        return {Path(n) for n in nombres.split('\0') if n and OMITIR.isdisjoint(n.split('/'))}
    rutas = set()
    for base, dirs, archivos in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in OMITIR]
        rutas.update(Path(base).relative_to(raiz) / a for a in archivos)
    return rutas


@dataclass
class Bloque:
    inicio: int
    fin: int
    lenguaje: str
    texto: str
    marcado: bool


def separar(texto):
    # Conservar renglones incluso al ocultar comentarios, metadatos y código.
    lineas = texto.splitlines()
    prosa, bloques = [''] * len(lineas), []
    i = 0
    if lineas[:1] == ['---'] and '---' in lineas[1:]:
        i = lineas.index('---', 1) + 1
    marca = comentario = False
    while i < len(lineas):
        linea = lineas[i]
        i += 1
        if not comentario and linea.strip() == '<!-- docs:correr -->' and not linea.startswith(('    ', '\t')):
            marca = True
            continue
        m = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)', linea) if not comentario else None
        if m:
            cerca, info = m.groups()
            cierre = re.compile(r' {0,3}' + cerca + cerca[0] + r'*\s*$')
            j = i
            while j < len(lineas) and not cierre.match(lineas[j]):
                j += 1
            if j < len(lineas):
                bloques.append(Bloque(i, j + 1, info.strip().lower(), '\n'.join(lineas[i:j]), marca))
            i, marca = j + 1, False
            continue
        if linea.strip():
            marca = False
        if comentario:
            _, fin, linea = linea.partition('-->')
            comentario = not fin
        linea = re.sub(r'<!--.*?-->', '', linea)
        if '<!--' in linea:
            linea, comentario = linea.split('<!--', 1)[0], True
        if not linea.startswith(('    ', '\t')):
            prosa[i - 1] = linea
    return prosa, bloques


def anclas(lineas):
    resultado = set()
    for i, linea in enumerate(lineas):
        resultado.update(re.findall(r'''<[^>]+\b(?:id|name)=["']([^"']+)["']''', linea))
        m = TITULO.match(linea)
        if m:
            titulo = m[2]
        elif i and re.fullmatch(r'(?:=+|-+)\s*', linea):
            titulo = lineas[i - 1]
        else:
            continue
        titulo = re.sub(r'\[([^\]]+)\]\([^)]+\)|<[^>]+>', r'\1', titulo)
        base = re.sub(r'[^\w -]', '', unescape(titulo).lower()).strip().replace(' ', '-')
        nombre, n = base, 0
        while nombre in resultado:
            n += 1
            nombre = f'{base}-{n}'
        resultado.add(nombre)
    return resultado


def parrafos(lineas):
    inicio, partes = 0, []
    for i, l in enumerate(lineas + [''], 1):
        s = l.strip()
        omitir = not s or s.startswith(('#', '|', '![', '[![', '---', '===', '<')) or re.match(r'\[.*?\]:', s)
        if partes and (omitir or re.match(r'(?:[-+*]|\d+\.)\s', s)):
            yield inicio, ' '.join(partes)
            partes = []
        if not omitir:
            if not partes:
                inicio = i
            partes.append(s.lstrip('> '))


def nodos(texto):
    limpio = re.sub(r'%%[^\n]*|\|[^|\n]*\||\[[^\]]*\]|\([^)]*\)|\{[^}]*\}', '', texto)
    return set(re.findall(r'(?:^|;|-->|---|==>|-\.->|->>|-->>|participant |actor )\s*([\w]+)(?=\s*(?:[-=;:]|$))', limpio, re.M))


def vecinos(raiz):
    """Los repos de al lado. Una carpeta que no se deja leer no detiene la revisión."""
    juntos = []
    try:
        for d in raiz.parent.iterdir():
            try:
                if d != raiz and len(d.name) > 4 and (d / '.git').exists():
                    juntos.append(d)
            except OSError:
                continue
    except OSError:
        pass
    return juntos


def ejecutar(raiz, tareas, fallo):
    with tempfile.TemporaryDirectory() as tmp:
        casa = Path(tmp)
        copia = casa / 'repo'

        def excluir(base, nombres):
            return [n for n in nombres if n in OMITIR or n.startswith('.env') or
                    (Path(base) / n).is_symlink() or (Path(base) / n) == casa]

        shutil.copytree(raiz, copia, ignore=excluir)
        env = {'HOME': tmp, 'TMPDIR': tmp, 'PATH': os.environ.get('PATH') or os.defpath, 'LANG': 'C.UTF-8'}
        for doc, bloque, esperado in tareas:
            shell = 'bash' if bloque.lenguaje == 'bash' else 'sh'
            args = [shell, '-e'] + (['-o', 'pipefail'] if shell == 'bash' else [])
            with tempfile.TemporaryFile() as salida:
                p = subprocess.Popen(args + ['-c', bloque.texto], cwd=copia, env=env,
                                     stdin=subprocess.DEVNULL, stdout=salida, stderr=subprocess.STDOUT,
                                     start_new_session=True)
                try:
                    p.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid, signal.SIGKILL)
                    p.wait()
                    fallo(doc, bloque.inicio, 'ejecucion', 'bloque marcado: excedió 30 s')
                    continue
                if p.returncode:
                    fallo(doc, bloque.inicio, 'ejecucion', f'se esperaba código 0; dio {p.returncode}')
                elif esperado is not None:
                    salida.seek(0)
                    real = salida.read(len(esperado.texto.encode()) + 2).decode(errors='replace')
                    if real.removesuffix('\n') != esperado.texto:
                        # No volcar contenido de un comando que pudo imprimir datos privados.
                        pares = zip(esperado.texto.split('\n'), real.split('\n'))
                        n = next((i for i, (a, b) in enumerate(pares, 1) if a != b), 1)
                        fallo(doc, esperado.inicio, 'salida', f'la salida difiere de la documentada en el renglón {n}')


class Revision:
    def __init__(self, raiz):
        self.raiz = raiz
        self.archivos = inventario(raiz)
        seguidas = git(raiz, 'ls-files', '-z')
        self.seguidas = set(seguidas.split('\0')) if seguidas is not None else None
        self.ordenes = Counter()
        self.hallazgos, self.tareas, self.pendientes = [], [], []
        # Solo si la carpeta es una colección de repos: junto a otra cosa (Descargas, /tmp) los nombres no dicen nada.
        self.vecinos = vecinos(raiz)
        self.renglon = ''
        self.anclas, self.entrantes = {}, set()
        self.paquete = {}
        if Path('package.json') in self.archivos:
            try:
                datos = json.loads(self.leer(Path('package.json')))
                if isinstance(datos, dict):
                    self.paquete = datos
            except ValueError:
                self.anota('package.json', 1, 'manifiesto', 'JSON inválido; verifica los scripts a mano', 'mirar')
        self.scripts = self.paquete.get('scripts') or {}
        if not isinstance(self.scripts, dict):
            self.scripts = {}
            self.anota('package.json', 1, 'manifiesto', 'scripts no es un objeto', 'mirar')
        self.nombres = {p.name for p in self.archivos}
        self.python = {}
        if tomllib and Path('pyproject.toml') in self.archivos:
            try:
                self.python = tomllib.loads(self.leer(Path('pyproject.toml'))).get('project', {})
            except ValueError:
                self.anota('pyproject.toml', 1, 'manifiesto', 'TOML inválido; verifica la versión a mano', 'mirar')
        self.makefile = next((Path(n) for n in ('GNUmakefile', 'makefile', 'Makefile') if (raiz / n).is_file()), None)
        self.metas, self.incompleto = set(), False
        if self.makefile:
            self.leer_metas()

    def leer_metas(self):
        raiz, pendientes, vistos = self.raiz, {self.makefile}, set()
        while pendientes:
            archivo = pendientes.pop()
            vistos.add(archivo)
            try:
                if not (raiz / archivo).is_file() or not (raiz / archivo).resolve().is_relative_to(raiz):
                    self.incompleto = True
                    continue
                reglas = self.leer(archivo).replace('\\\n', ' ')
            except OSError:
                self.incompleto = True
                continue
            for linea in reglas.splitlines():
                l = linea.partition('#')[0].lstrip(' ')
                if re.match(r'(?:-?include|sinclude)\s', l):
                    pendientes.update(Path(n) for n in l.split()[1:] if Path(n) not in vistos)
                elif m := re.match(r'([\w./% -]+?)\s*:(?!=)(.*)', l):
                    self.metas.update((m[2] if m[1] == '.PHONY' else m[1]).split())

    def leer(self, doc):
        p = self.raiz / doc
        if p.is_file() and p.resolve().is_relative_to(self.raiz):
            return p.read_text(encoding='utf-8-sig', errors='replace')
        return ''

    def anota(self, doc, i, regla, mensaje, nivel='FALLA'):
        self.hallazgos.append(dict(nivel=nivel, archivo=str(doc), linea=i, regla=regla, mensaje=mensaje))

    def local(self, doc, i, p, regla):
        ruta = p.relative_to(self.raiz)
        if self.seguidas is not None and str(ruta) not in self.seguidas and p.is_file():
            self.anota(doc, i, regla, f'{ruta}: existe aquí, pero no está en git: quien clone no lo tendrá', 'mirar')

    def enlace(self, doc, i, url, salida):
        if re.match(r'^(?:[a-zA-Z][\w+.-]*:|/|~|\$)', url):
            return
        ruta, _, ancla = url.partition('#')
        ruta = unquote(ruta.split('?')[0])
        if re.search(r'[*{}<>$\x00-\x1f]', ruta) or GENERADO.search(ruta):
            return
        p = (self.raiz / (doc.parent / ruta if ruta else doc)).resolve()
        if not p.is_relative_to(self.raiz):
            return
        destino = p.relative_to(self.raiz)
        if not p.exists():
            if not salida:
                self.pendientes.append((destino, doc, i, 'enlace', f'{ruta}: no existe desde {doc.parent}'))
            return
        if doc != destino:
            self.entrantes.add(destino)
            if not salida:
                self.local(doc, i, p, 'enlace')
        if ancla and destino in self.anclas and unquote(ancla) not in self.anclas[destino]:
            self.anota(doc, i, 'ancla', f'#{ancla}: no hay ese encabezado en {destino}')

    def ruta(self, doc, i, ruta, orden=False):
        ruta = re.sub(r'(?::\d+(?:-\d+)?|#[\w-]+)$', '', ruta)
        if not re.fullmatch(r'[\w./ -]+', ruta) or ruta.startswith(('/', '-')) or GENERADO.search(ruta):
            return
        if '.git' in Path(ruta).parts or (re.fullmatch(r'\.\w+', ruta) and re.search(r'\b(los|extensi[oó]n) `\.', self.renglon, re.I)):
            return
        if not orden and ' ' in ruta and ('/' not in ruta or ' ' in ruta.split('/')[0]):
            return
        if re.search(r'NNN|XXX|YYYY|ejemplo|example|plantilla', ruta, re.I):
            return
        for base in (self.raiz, self.raiz / doc.parent):
            p = (base / ruta).resolve()
            if not p.is_relative_to(self.raiz):
                return
            if p.exists():
                self.local(doc, i, p, 'orden' if orden else 'ruta')
                return True
        # Una cita puede hablar del proyecto de al lado.
        if any((v / ruta).exists() for v in self.vecinos if v.name in self.renglon):
            return
        self.pendientes.append((Path(ruta), doc, i, 'orden' if orden else 'ruta', f'{ruta}: falta el archivo'))
        return True

    def faltantes(self):
        if not self.pendientes:
            return
        rutas = {str(p) for p, *_ in self.pendientes}
        rutas.update(str(doc.parent / p) for p, doc, _, regla, _ in self.pendientes if regla != 'enlace')
        ignoradas = set((git(self.raiz, 'check-ignore', '-z', '--stdin', entrada='\0'.join(rutas) + '\0') or '').split('\0'))
        # Un nombre suelto puede ser un producto, no una fuente: exigir evidencia en Git.
        borradas = None
        for p, doc, i, regla, mensaje in self.pendientes:
            if str(p) in ignoradas or (regla != 'enlace' and str(doc.parent / p) in ignoradas):
                if regla == 'enlace':   # citado entre comillas suele ser algo que se crea al usar el programa (config.toml, un .log)
                    self.anota(doc, i, regla, f'{p}: no existe y git lo ignora: el enlace le sale roto a cualquiera', 'mirar')
                continue
            if regla == 'ruta' and p.suffix[1:] not in CODIGO + ['md', 'toml', 'yaml', 'yml', 'json', 'ipynb']:
                continue
            nivel = 'FALLA'
            if regla != 'enlace':
                if CONTEXTO.search(str(doc)) or p.name in self.nombres:
                    nivel = 'mirar'
                if len(p.parts) == 1 and regla == 'ruta' and p not in self.archivos:
                    if borradas is None:
                        bajas = git(self.raiz, 'log', '--diff-filter=D', '--no-renames', '--name-only', '--format=', '--relative', '-z', '--', '.')
                        borradas = set((bajas or '').split('\0'))
                    if str(p) not in borradas:
                        continue
                elif regla == 'ruta' and len(p.parts) > 1:
                    if not (self.raiz / p.parts[0]).is_dir() and p.parts[0] not in ('src', 'scripts', 'tests', 'docs'):
                        continue
                    if str(doc).lower() not in ENTRADAS and (p.suffix in ('.md', '.json', '.toml', '.yaml', '.yml')
                                                            or doc.parent == Path('.') or not (self.raiz / p.parent).is_dir()):
                        nivel = 'mirar'
            self.anota(doc, i, regla, mensaje, nivel)

    def orden(self, doc, i, s, shell=False):
        s = s.strip().removeprefix('$ ').strip()
        if not s or s.startswith('#') or not (shell or ORDEN.match(s)):
            return
        try:
            a = shlex.split(s, comments=True)
        except ValueError:
            a = []
        if a[:2] == ['uv', 'run']:
            a = a[2:]
        self.ordenes[bool(self.comprobar(doc, i, a))] += 1

    def modulo(self, doc, i, nombre):
        def existe(p):
            return p.exists() or p.with_suffix('.py').is_file()

        partes = nombre.split('.')
        if not existe(self.raiz / partes[0]):
            return
        if not existe(self.raiz.joinpath(*partes)):
            self.anota(doc, i, 'orden', f'python -m {nombre}: no existe el módulo local')
        return True

    def comprobar(self, doc, i, a):
        if not a:
            return
        if a[0] == 'make' and all(re.fullmatch(r'[\w./][\w./-]*', t) for t in a[1:]):
            if not self.makefile:
                self.anota(doc, i, 'orden', 'make: falta el Makefile')
                return True
            comprobada = True
            for t in a[1:]:
                if t in self.metas:
                    continue
                if self.incompleto or any(re.fullmatch(re.escape(m).replace('%', '.+', 1), t if '/' in m else Path(t).name)
                                          for m in self.metas if '%' in m):
                    comprobada = False
                else:
                    self.anota(doc, i, 'orden', f'make {t}: no hay esa meta en {self.makefile}')
            return comprobada
        if a[0].startswith('./'):
            return self.ruta(doc, i, a[0], True)
        if re.fullmatch(r'python[\d.]*|bash|sh|node|ruby', a[0]):
            for j, arg in enumerate(a[1:], 2):
                if a[j-2] in ('-W', '-X') and a[0].startswith('python'):
                    continue
                if arg == '-m' and a[0].startswith('python') and j < len(a) and re.fullmatch(r'\w+(?:\.\w+)*', a[j]):
                    return self.modulo(doc, i, a[j])
                if arg in ('-c', '-m', '-e'):
                    return
                if not arg.startswith('-'):
                    return self.ruta(doc, i, arg, True)
        elif a[0] in ('npm', 'pnpm', 'yarn', 'bun') and len(a) > 1:
            nombre = a[2] if len(a) > 2 and a[1] in ('run', 'run-script') else a[1] if a[1] in ('test', 'start') else ''
            if nombre and re.fullmatch(r'[\w][\w.:-]*', nombre):
                if nombre in self.scripts or (nombre == 'start' and Path('server.js') in self.archivos):
                    return True
                ambiguo = CONTEXTO.search(str(doc)) or any(p.parent != Path('.') and p.name == 'package.json' for p in self.archivos)
                self.anota(doc, i, 'orden', f'{a[0]} {nombre}: no hay ese script en package.json de raíz', 'mirar' if ambiguo else 'FALLA')
                return not ambiguo

    def ficha(self, doc, texto, lineas):
        if len(lineas) > 40 or len(texto) > 6000:
            self.anota(doc, 1, 'ficha', f'{len(lineas)} líneas, {len(texto)} caracteres ≈ {(len(texto)+3)//4} tokens por sesión; máximo 40 líneas y 6000 caracteres', 'aviso')
        version = self.paquete.get('version') or self.python.get('version')
        origen = 'package.json' if self.paquete.get('version') else 'pyproject.toml'
        gestor = str(self.paquete.get('packageManager', '')).split('@')[0]
        locks = {'yarn.lock': 'yarn', 'pnpm-lock.yaml': 'pnpm', 'package-lock.json': 'npm', 'bun.lock': 'bun'}
        presentes = [g for f, g in locks.items() if Path(f) in self.archivos]
        if not gestor and len(presentes) == 1:
            gestor = presentes[0]
        for i, linea in enumerate(lineas, 1):
            l = linea.replace('**', '').replace('`', '').strip(' #-')
            if re.match(r'^(?:bitácora|historial de cambios|diario de sesiones)\b', l, re.I):
                self.anota(doc, i, 'bitacora', 'mueve la historia a docs/bitacora.md', 'aviso')
            m = re.match(r'(?:versi[oó]n(?: del proyecto)?|version)\s*:?\s*v?([\d]+(?:\.\d+){1,3}(?:-[\w.-]+)?)\b', l, re.I)
            if m and version and m[1] != version:
                self.anota(doc, i, 'version', f'dice {m[1]}; {origen} declara {version}')
            m = re.match(r'(?:gestor(?: de paquetes)?|packageManager|usa(?:mos)?)\s*:?\s*(npm|pnpm|yarn|bun)\b', l, re.I)
            if m and gestor and m[1].lower() != gestor:
                self.anota(doc, i, 'gestor', f'dice {m[1]}; el proyecto declara {gestor}')

    def estado(self, doc, lineas):
        texto = '\n'.join(lineas)
        if doc.name.lower() == 'continuar.md':
            if not re.search(r'(?im)^\s*[-*] \[ \] \S|^(?:#+\s*)?(?:siguientes?|próximos?) pasos?\b\s*:?\s*(?:- )?\w', texto):
                self.anota(doc, 1, 'siguiente', 'falta un siguiente paso concreto', 'aviso')
            cabecera = '\n'.join(lineas[:5])
        else:
            estado = re.search(r'(?im)^(?:#+\s*)?\**estado\b[^\n]*(?:\n(?!#)[^\n]*)?', texto)
            if not estado or 'continuar.md' in estado[0].lower():
                return
            cabecera = estado[0]
        m = re.search(r'\b\d{4}-\d\d-\d\d\b', cabecera)
        try:
            fecha = date.fromisoformat(m[0] if m else '')
        except ValueError:
            self.anota(doc, 1, 'estado', 'falta fecha válida del estado (AAAA-MM-DD)', 'aviso')
            return
        ultima = git(self.raiz, 'log', '-1', '--format=%cs', '--', *['*.' + ext for ext in CODIGO])
        if ultima and (date.fromisoformat(ultima.strip()) - fecha).days > 30:
            self.anota(doc, 1, 'estado', f'estado {fecha}; último cambio de código {ultima.strip()}', 'aviso')

    def readme(self, doc, lineas, bloques, parrafos_doc):
        i, primero = next(iter(parrafos_doc), (1, ''))
        if len(re.findall(r'\w+', primero)) < 3 or re.match(r'^(?:bienvenid[oa]|welcome|estado:|versión:|fecha:|para (?:correr|usar|instalar)|ejecuta |instala )', primero, re.I):
            self.anota(doc, i, 'proposito', 'el primer párrafo no identifica qué es el proyecto')
        texto = '\n'.join(lineas)
        uso = any(ORDEN.match(s.strip(' `$')) for b in bloques for s in b.texto.splitlines())
        uso |= any(ORDEN.match(s) for _, s in INLINE.findall(texto))
        if not uso and not re.search(r'\b(?:abre|abrir|ejecuta|instala|corre|consulta|visita|entra|descarga|copia|lee|usa|empieza|open|run|install)\s+\S|(?:uso|cómo usar|instrucciones|quickstart)\s*[:\n]\s*[^#\s]', texto, re.I):
            self.anota(doc, 1, 'uso', 'no se encontró cómo usarlo ni una orden de inicio')

    def documento(self, doc, texto, lineas, bloques):
        nombre = doc.name.lower()
        par = list(parrafos(lineas))
        if doc.parent == Path('.'):
            if nombre in ('readme', 'readme.md', 'readme.markdown'):
                self.readme(doc, lineas, bloques, par)
            elif nombre in ('claude.md', 'agents.md'):
                self.ficha(doc, texto, lineas)
            if nombre in ('continuar.md', 'readme.md', 'claude.md', 'agents.md'):
                self.estado(doc, lineas)
        for i, p in par:
            n = len(INLINE.sub('', p).split())
            if n > 120:
                self.anota(doc, i, 'parrafo', f'{n} palabras; divide el párrafo (máximo 120)', 'aviso')
        for k, b in enumerate(bloques):
            if b.lenguaje == 'mermaid':
                n = len(nodos(b.texto))
                if n > 12:
                    self.anota(doc, b.inicio, 'mermaid', f'{n} nodos; divide el diagrama', 'aviso')
                vecinos = (reversed(lineas[:b.inicio-1]), iter(lineas[b.fin:]))
                cerca = [next((s for s in lado if s.strip()), '') for lado in vecinos]
                if not any(len(s.split()) >= 4 and not s.startswith('#') for s in cerca):
                    self.anota(doc, b.inicio, 'mermaid', 'falta texto que explique el diagrama', 'aviso')
            if b.marcado:
                if b.lenguaje not in ('', 'sh', 'bash', 'shell'):
                    self.anota(doc, b.inicio, 'bloque', 'marca fuera de un bloque de shell; no se ejecuta', 'mirar')
                    continue
                sig = bloques[k+1] if k+1 < len(bloques) else None
                salida = sig and not sig.marcado and sig.lenguaje in ('', 'text', 'txt', 'output', 'salida') and not any(lineas[b.fin:sig.inicio-1])
                self.tareas.append((doc, b, sig if salida else None))
        if texto.startswith('<!-- Plantilla:'):
            self.anota(doc, 1, 'marcador', 'plantilla sin adaptar: sustituye el ejemplo')
        seccion, ejemplos = 0, 0
        por_inicio = {b.inicio: b for b in bloques}
        for i, l in enumerate(lineas, 1):
            self.renglon = l
            m = TITULO.match(l)
            if m:
                nivel = len(m[1])
                if nivel <= seccion or not seccion:
                    seccion = nivel if SECCION.search(m[2]) else 0
                if nivel <= ejemplos or not ejemplos:
                    ejemplos = nivel if EJEMPLO.search(m[2]) else 0
            if i in por_inicio and seccion and not ejemplos:
                b = por_inicio[i]
                if b.lenguaje in ('sh', 'bash', 'shell', 'console', ''):
                    for j, s in enumerate(b.texto.splitlines(), i + 1):
                        self.orden(doc, j, s, b.lenguaje in ('sh', 'bash', 'shell'))
            if not l:
                continue
            sin_codigo = INLINE.sub('<>', l)
            if ejemplos:
                continue
            salida = SALIDA.search(sin_codigo) or (i > 1 and SALIDA.search(INLINE.sub('', lineas[i-2])))
            for enlace in ENLACE.finditer(sin_codigo):
                if not EJEMPLO.search(sin_codigo[:enlace.start()]):
                    self.enlace(doc, i, next(t for t in enlace.groups() if t).strip('<>'), salida)
            if nombre in ('changelog.md', 'decisiones.md', 'bitacora.md'):
                continue
            marcador = PLANTILLA.search(sin_codigo.strip().replace('**', ''))
            if marcador:
                self.anota(doc, i, 'marcador', f'completa «{marcador[0].strip()}»', 'mirar' if CONTEXTO.search(str(doc)) else 'FALLA')
            for c in INLINE.finditer(l):
                if EJEMPLO.search(l[:c.start()]):
                    continue
                if seccion:
                    self.orden(doc, i, c[2])
                if not salida and not (seccion and ORDEN.match(c[2])):
                    self.ruta(doc, i, c[2])

    def publicas(self, texto):
        ordenes = [(str(p), p.name) for p in sorted(self.archivos)
                   if (p.parent == Path('bin') or (p.parent == Path('scripts') and p.suffix[1:] in CODIGO))
                   and not p.name.startswith(('_', 'test_', 'test-')) and (self.raiz / p).is_file()]
        ordenes += [(self.makefile, 'make ' + t) for t in sorted(self.metas) if re.fullmatch(r'[\w-][\w.-]*', t) and not t.startswith('_')]
        ordenes += [('package.json', n) for n in sorted(self.scripts)]
        ordenes += [('pyproject.toml', n) for n in self.python.get('scripts', {})]
        binarios = self.paquete.get('bin', {})
        if isinstance(binarios, str):
            binarios = [self.paquete.get('name', '')]
        if isinstance(binarios, (dict, list)):
            ordenes += [('package.json', n) for n in binarios if isinstance(n, str) and n]
        for archivo, orden in ordenes:
            if orden not in texto or not re.search(r'(?<![\w-])' + re.escape(orden) + r'(?![\w-])', texto):
                self.anota(archivo, 1, 'publica', f'ningún documento menciona {orden}', 'aviso')

    def revisar(self, correr=False) -> dict:
        docs = {}
        for doc in sorted(self.archivos):
            if not MUESTRAS.isdisjoint(doc.parts) or AJENO.search(str(doc)):
                continue
            if doc.suffix.lower() not in ('.md', '.markdown') and doc.name.lower() != 'readme':
                continue
            if not (self.raiz / doc).is_file() or not (self.raiz / doc).resolve().is_relative_to(self.raiz):
                continue
            texto = self.leer(doc)
            lineas, bloques = separar(texto)
            docs[doc] = texto, lineas, bloques
            self.anclas[doc] = anclas(lineas)
        if not any(str(d).lower() in ('readme', 'readme.md', 'readme.markdown') for d in docs):
            self.anota('README.md', 1, 'readme', 'no hay README en la raíz')
        for doc, datos in docs.items():
            self.documento(doc, *datos)
        self.faltantes()
        for doc in sorted(docs.keys() - self.entrantes):
            if str(doc).lower() not in ENTRADAS:
                self.anota(doc, 1, 'huerfano', 'ningún otro documento lo enlaza', 'aviso')
        self.publicas('\n'.join(t for t, _, _ in docs.values()))
        if correr and self.tareas:
            ejecutar(self.raiz, self.tareas, self.anota)
        pesos = {'FALLA': 10, 'aviso': 2, 'mirar': 0}
        self.hallazgos.sort(key=lambda x: (-pesos[x['nivel']], x['archivo'], x['linea']))
        grupos = Counter((h['nivel'], h['regla']) for h in self.hallazgos)
        resta = sum(min(3, n) * (30 if r == 'readme' else pesos[k]) for (k, r), n in grupos.items())
        conteo = Counter(h['nivel'] for h in self.hallazgos)
        n, m, k = self.ordenes[True], self.ordenes[False], len(self.tareas) if correr else 0
        cobertura = ('1 orden revisada' if n == 1 else f'{n} órdenes revisadas') + f', {m} que no sé comprobar; '
        cobertura += '1 bloque ejecutado' if k == 1 else f'{k} bloques ejecutados'
        if correr and not k:
            cobertura += '. No hay bloques de shell marcados: coloca <!-- docs:correr --> arriba del bloque.'
        return dict(puntaje=max(0, 100-resta), fallas=conteo['FALLA'], avisos=conteo['aviso'],
                    mirar=conteo['mirar'], hallazgos=self.hallazgos, cobertura=cobertura,
                    ordenes_revisadas=n, ordenes_sin_comprobar=m, bloques_ejecutados=k)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('accion', nargs='?', choices=['revisar'])
    parser.add_argument('carpeta', type=Path, nargs='?', default=Path.cwd())
    parser.add_argument('--explica', action='store_true', help='muestra la fórmula y termina')
    parser.add_argument('--json', action='store_true', help='incluye todos los hallazgos')
    parser.add_argument('--correr', action='store_true', help='ejecuta solo bloques con <!-- docs:correr --> en una copia; no es un entorno aislado')
    args = parser.parse_args()
    if args.explica:
        print(EXPLICA)
        return 0
    if not args.accion or not args.carpeta.is_dir():
        parser.error('usa revisar [carpeta existente]')
    try:
        resultado = Revision(args.carpeta.resolve()).revisar(args.correr)
    except OSError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(resultado, ensure_ascii=False))
    else:
        print('{puntaje}/100 · {fallas} FALLA · {avisos} aviso · {mirar} mirar'.format(**resultado))
        # Una bitácora con muchos párrafos largos no debe ocultar el resto de reglas.
        vistos = Counter()
        for h in resultado['hallazgos']:
            if sum(vistos.values()) >= 12:
                break
            if h['nivel'] != 'FALLA' and vistos[h['regla']] >= 2:
                continue
            vistos[h['regla']] += 1
            print('{nivel} {archivo}:{linea} · {mensaje}'.format(**h))
        if len(resultado['hallazgos']) > sum(vistos.values()):
            print('… más en --json')
        print(resultado['cobertura'])
    return int(bool(resultado['fallas']))


if __name__ == '__main__':
    raise SystemExit(main())
