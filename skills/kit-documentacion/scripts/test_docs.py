"""python3 -I skills/kit-documentacion/scripts/test_docs.py"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPT = Path(__file__).with_name('docs.py')
BASE = '# Faro\n\nFaro convierte mapas de senderos a texto para excursionistas.\n\n## Uso\nAbre el mapa en el navegador.\n'


class Revision(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / 'con espacios'
        self.escribe('README.md', BASE)

    def escribe(self, ruta, texto=''):
        p = self.repo / ruta
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding='utf-8')
        return p

    def cli(self, *args):
        return subprocess.run([sys.executable, '-I', SCRIPT, 'revisar', self.repo, *args],
                              capture_output=True, text=True, timeout=10)

    def revisa(self, *args):
        p = self.cli('--json', *args)
        self.assertIn(p.returncode, [0, 1], p.stderr)
        self.datos = json.loads(p.stdout)
        self.h = self.datos['hallazgos']
        self.assertEqual(p.returncode, int(any(x['nivel'] == 'FALLA' for x in self.h)))
        self.assertTrue(0 <= self.datos['puntaje'] <= 100)
        return [x['regla'] for x in self.h if x['nivel'] == 'FALLA']

    def test_minimo(self):
        self.assertEqual(self.revisa(), [])
        self.assertEqual(self.datos['puntaje'], 100)
        self.assertIn('100', self.cli('--explica').stdout)
        (self.repo / 'README.md').unlink()
        self.assertEqual(self.revisa(), ['readme'])
        self.escribe('README.md', '# Faro\n\nBienvenido.\n')
        self.assertCountEqual(self.revisa(), ['proposito', 'uso'])

    def test_enlaces(self):
        self.escribe('docs/Guía (dos).md', '# ¡Cómo usar!\n## ¡Cómo usar!\n<a id="e"></a>\n[atrás](../README.md#uso)')
        self.escribe('README.md', BASE + '''[a](docs/Gu%C3%ADa%20(dos).md#c%C3%B3mo-usar-1 "título")
[b](<docs/Guía (dos).md#e>)
[c](#falta) ![d](falta.png)
[ref]: falta.md
[web](https://example.org/otro#no) `[literal](otro.md)`
<!-- [ejemplo](otro.md) -->
~~~~md
```sh
[ejemplo](otro.md)
```
~~~~
''')
        self.assertCountEqual(self.revisa(), ['ancla', 'enlace', 'enlace'])
        self.assertEqual({x['linea'] for x in self.h}, {9, 10})

    def test_ordenes(self):
        self.escribe('package.json', '{"scripts":{"dev":"node app.js"}}')
        self.escribe('scripts/ir.py')
        self.escribe('README.md', BASE + '''## Cómo correr
`python3 scripts/ir.py` o `bash no.sh`
```bash
$ npm run dev
npm run otro
python3 -m unittest
./scripts/falta.sh
```
## Cómo probar
`npm test`
```python
python ajeno.py
```
## En otro proyecto
```bash
python ajeno.py
```
''')
        self.assertCountEqual(self.revisa(), ['orden'] * 4)

    def test_titulos_de_ordenes(self):
        titulos = ('Instalación', '(B) Instalación con git clone', 'Inicio rápido', 'Getting started',
                   'Quick start', 'Installation', 'Setup', 'Usage', 'Desarrollo', 'Pruebas', 'Empezar',
                   'Primeros pasos', 'Instalar en Linux', 'Correr', 'Usar', 'Probar', 'Desarrollar',
                   'Run locally', 'Using the CLI', 'Testing', 'Development')
        self.escribe('README.md', BASE + ''.join(f'## {t}\n```sh\nbash falta.sh\n```\n' for t in titulos))
        self.assertEqual(self.revisa(), ['orden'] * len(titulos))

    def test_make_sin_archivo(self):
        self.escribe('README.md', BASE + '`make` y `make prueba`')
        self.assertEqual(self.revisa(), ['orden', 'orden'])
        self.assertIn('Makefile', self.h[0]['mensaje'])

    def test_metas_de_make(self):
        self.escribe('reglas.mk', 'remota:\n')
        self.escribe('Makefile', 'include reglas.mk\n.PHONY: limpia\nuno dos: tres\nobj/%.o: %.c\n')
        self.escribe('README.md', BASE + '`make` `make uno dos` `make limpia` `make obj/a.o` '
                     '`make remota` `make inexistente` `make tres`')
        self.assertEqual(self.revisa(), ['orden'] * 2)
        self.assertIn('inexistente', self.h[0]['mensaje'])
        self.assertIn('tres', self.h[1]['mensaje'])
        self.escribe('Makefile', '-include pendiente.mk\n')
        self.assertEqual(self.revisa(), [])

    def test_modulos_locales(self):
        self.escribe('mapa/cli.py')
        self.escribe('plano.py')
        self.escribe('README.md', BASE + '`python -m mapa.cli` `python -m ajeno.cli` `python -m plano`\n'
                     '`python3 -I -m mapa.no.existe` `uv run python -m plano.falta`')
        self.assertEqual(self.revisa(), ['orden'] * 2)
        self.assertIn('mapa.no.existe', self.h[0]['mensaje'])
        self.assertIn('plano.falta', self.h[1]['mensaje'])

    def test_modulos_con_opciones(self):
        self.escribe('README.md', BASE + '`python3 -B -W ignore -m unittest`')
        self.assertEqual(self.revisa(), [])

    def test_cobertura(self):
        self.escribe('app.py')
        self.escribe('README.md', BASE + '`python app.py` `bash falta.sh` `python -m externo`\n'
                     '<!-- docs:correr -->\n```sh\nprintf hola\n```\n')
        self.assertEqual(self.revisa(), ['orden'])
        self.assertEqual(self.datos.get('bloques_ejecutados'), 0)
        self.assertEqual(self.revisa('--correr'), ['orden'])
        self.assertEqual(self.datos['ordenes_revisadas'], 2)
        self.assertEqual(self.datos['ordenes_sin_comprobar'], 2)
        self.assertEqual(self.datos['bloques_ejecutados'], 1)
        resumen = '2 órdenes revisadas, 2 que no sé comprobar; 1 bloque ejecutado'
        self.assertEqual(self.datos['cobertura'], resumen)
        self.assertTrue(self.cli('--correr').stdout.rstrip().endswith(resumen))

    def test_correr_sin_marca(self):
        self.escribe('README.md', BASE + '```sh\nexit 7\n```')
        self.assertEqual(self.revisa('--correr'), [])
        self.assertEqual(self.datos['puntaje'], 100)
        for salida in (self.cli('--correr').stdout, self.datos.get('cobertura', '')):
            self.assertIn('0 bloques ejecutados', salida)
            self.assertIn('<!-- docs:correr -->', salida)

    def test_rutas(self):
        self.escribe('src/actual.py')
        self.escribe('README.md', BASE + '''Lee `src/viejo.py:17`.
Ejemplo: `src/demo.py` o `otro-repo/scripts/test.py`.
`src/*.py`, `~/src/xx.py`, `/opt/otro.py`, `src/<id>.py`, `src/{id}.py`, `src/$var.py`.
La salida es `src/datos.json`. [Salida](dist/index.html)
`src/actual.py` → `src/futuro.py`
''')
        self.assertEqual(self.revisa(), ['ruta'])
        self.assertEqual(self.h[0]['linea'], 7)

    def test_git(self):
        def git(*args):
            subprocess.run(['git', '-c', 'user.name=Test', '-c', 'user.email=t@example.org', *args],
                           cwd=self.repo, check=True, capture_output=True)
        git('init', '-q')
        self.escribe('.gitignore', 'src/local.py\n')
        self.escribe('src/app.py')
        self.escribe('viejo.py')
        git('add', '.')
        git('commit', '-qm', 'inicial')
        git('rm', 'viejo.py')
        git('commit', '-qm', 'retira viejo')
        self.escribe('README.md', BASE + 'Lee `viejo.py` y `src/local.py`.')
        self.escribe('CONTINUAR.md', 'Estado al 2001-10-01\n## Siguiente paso\n- [ ] Cerrar la prueba.')
        self.assertEqual(self.revisa(), ['ruta'])
        self.assertEqual({x['regla'] for x in self.h}, {'ruta', 'estado'})

    def test_archivos_solo_locales(self):
        subprocess.run(['git', 'init', '-q'], cwd=self.repo, check=True)
        self.escribe('.gitignore', 'src/local*\n')
        self.escribe('src/seguido.py')
        self.escribe('README.md', BASE + '[uno](src/local.py) y `src/nuevo.py`.\n'
                     '[dos](src/seguido.py) y `src/seguido.py`.\n')
        subprocess.run(['git', 'add', '.'], cwd=self.repo, check=True)
        self.escribe('src/local.py')
        self.escribe('src/nuevo.py')
        self.assertEqual(self.revisa(), [])
        self.assertEqual(self.datos['mirar'], 2)
        for h in self.h:
            self.assertIn('existe aquí, pero no está en git: quien clone no lo tendrá', h['mensaje'])

    def test_ignorados_ausentes_y_salidas(self):
        subprocess.run(['git', 'init', '-q'], cwd=self.repo, check=True)
        self.escribe('.gitignore', 'src/*.py\n')
        self.escribe('src/local.py')
        self.escribe('README.md', BASE + '[uno](src/a.py) y `src/b.py`.\n'
                     'Se crea al correr:\n[local](src/local.py) y `src/c.py`.\n'
                     '`src/d.py` queda en la carpeta de salida.\nOutput:\n[otro](src/e.py)\n')
        self.assertEqual(self.revisa(), [])
        self.assertEqual([(x['linea'], x['nivel'], x['regla']) for x in self.h], [(7, 'mirar', 'enlace')])

    def test_salidas_no_dejan_huerfanos(self):
        self.escribe('docs/uso.md', 'Manual de pruebas.')
        self.escribe('README.md', BASE + '[Manual](docs/uso.md) con la salida esperada.')
        self.assertEqual(self.revisa(), [])
        self.assertEqual(self.h, [])

    def test_no_confunde_extensiones_ni_metadatos_de_git_con_archivos_del_proyecto(self):
        subprocess.run(['git', 'init', '-q'], cwd=self.repo, check=True)
        self.escribe('.gitignore', '*.log\n')
        self.escribe('README.md', BASE + 'La extensión `.log` y los ajustes de `.git/config`.')
        self.assertEqual(self.revisa(), [])
        self.assertEqual(self.datos['mirar'], 0)

    def test_citas_sin_extension_y_relativas(self):
        subprocess.run(['git', 'init', '-q'], cwd=self.repo, check=True)
        self.escribe('.gitignore', '/docs/local.py\n')
        self.escribe('docs/uso.md', 'Lee `local.py` y `bin/hacer`.')
        self.escribe('bin/hacer')
        self.assertEqual(self.revisa(), [])
        self.assertEqual(self.datos['mirar'], 1)          # `local.py`, ignorado y ausente, se crea al usarlo

    def test_ficha(self):
        self.escribe('CLAUDE.md', '@AGENTS.md\n')
        self.escribe('AGENTS.md', '# Faro\nVersión: 1.0.0\nGestor: npm\n## Bitácora\n' + 'a\n' * 41)
        self.escribe('package.json', '{"version":"2.0.0", "packageManager":"pnpm@9"}')
        self.assertCountEqual(self.revisa(), ['version', 'gestor'])
        self.assertTrue({'bitacora', 'ficha'} <= {x['regla'] for x in self.h})
        self.assertIn('tokens', str(self.h))

    def test_marcadores(self):
        self.escribe('CONTINUAR.md', '# Estado\n## Siguiente paso\n')
        self.escribe('AGENTS.md', '# <proyecto>\n')
        self.escribe('README.md', BASE + 'TODO: escribir\nAutor: por definir\nTodo bien.\n```py\n# TODO\n```')
        self.assertCountEqual(self.revisa(), ['marcador'] * 3)
        self.assertTrue({'estado', 'siguiente'} <= {x['regla'] for x in self.h})

    def test_convenciones(self):
        self.escribe('scripts/hacer.py')
        self.escribe('Makefile', '.PHONY: test\ntest:\n\ttrue\n')
        self.escribe('package.json', '{"scripts":{"dev":"x"},"bin":{"faro-cli":"x"}}')
        self.escribe('docs/otra.md', 'palabra ' * 121 + '\n\n## Flujo\n```mermaid\nflowchart LR\n' +
                     ' --> '.join(f'N{i}' for i in range(13)) + '\n```')
        self.assertEqual(self.revisa(), [])
        reglas = [x['regla'] for x in self.h if x['nivel'] == 'aviso']
        self.assertCountEqual(reglas, ['publica'] * 4 + ['huerfano', 'parrafo', 'mermaid', 'mermaid'])

    def test_una_carpeta_vecina_que_no_se_puede_leer_no_detiene_la_revision(self):
        self.escribe('README.md', BASE)
        vecina = self.repo.parent / (self.repo.name + '-cerrada')
        vecina.mkdir(mode=0)
        self.addCleanup(vecina.rmdir)
        self.assertEqual(self.revisa(), [])

    def test_correr_encuentra_programas_instalados_fuera_de_usr_bin(self):
        propio = self.repo.parent / (self.repo.name + '-bin')
        propio.mkdir()
        self.addCleanup(shutil.rmtree, propio)
        (propio / 'saluda').write_text('#!/bin/sh\necho hola\n')
        (propio / 'saluda').chmod(0o755)
        self.escribe('README.md', BASE + '<!-- docs:correr -->\n```sh\nsaluda\n```\n\n```text\nhola\n```')
        with mock.patch.dict(os.environ, PATH=f"{propio}:{os.environ['PATH']}"):
            self.assertEqual(self.revisa('--correr'), [])

    def test_correr(self):
        marca = '<!-- docs:correr -->\n'
        self.escribe('README.md', BASE + '```sh\nexit 8\n```\n' + marca + '''```sh
printf hola > resultado
cat resultado
```
```text
hola
```
```bash
exit 7
```
''')
        self.assertEqual(self.revisa('--correr'), [])
        self.assertFalse((self.repo / 'resultado').exists())
        self.escribe('README.md', BASE + marca + '```sh\necho adiós\n```\n```\nhola\n```\n' +
                     marca + '```bash\nfalse\necho bien\n```\n')
        self.assertEqual(self.revisa(), [])
        self.assertCountEqual(self.revisa('--correr'), ['salida', 'ejecucion'])

    def test_solo_marca_literal_y_bloque_cerrado(self):
        self.escribe('README.md', BASE + '''````markdown
<!-- docs:correr -->
```bash
exit 8
```
````
<!-- docs:correr -->
Párrafo intermedio.
```sh
exit 2
```
<!-- docs:correr -->
```bash
exit 1
''')
        self.assertEqual(self.revisa('--correr'), [])

    def test_sin_heredar_entorno_ni_seguir_enlaces(self):
        externo = self.repo.parent / 'fuera'
        externo.write_text('intacto')
        (self.repo / 'enlace').symlink_to(externo)
        self.escribe('README.md', BASE + '''<!-- docs:correr -->
```sh
test -z "$MARCA_LOCAL"
echo texto > enlace
```
''')
        os.environ['MARCA_LOCAL'] = 'local'
        self.addCleanup(os.environ.pop, 'MARCA_LOCAL')
        self.assertEqual(self.revisa('--correr'), [])
        self.assertEqual(externo.read_text(), 'intacto')

    def test_contexto_no_es_un_marcador(self):
        self.escribe('AGENTS.md', 'Copia TODO el árbol. Evita «por definir».\n')
        self.escribe('scripts/real.py')
        self.escribe('specs/001/plan.md', 'Se creará `scripts/nuevo.py`.')
        self.escribe('README.md', BASE + '## Cómo correr\n`python3 real.py`\n')
        self.assertEqual(self.revisa(), [])
        self.assertGreaterEqual(self.datos['mirar'], 1)

    def test_orden_en_subproyecto(self):
        self.escribe('web/package.json', '{"scripts":{"play":"node cli"}}')
        self.escribe('README.md', BASE + '## Cómo correr\n```sh\ncd web\nnpm run play\n```')
        self.assertEqual(self.revisa(), [])

    @unittest.skipIf(sys.version_info < (3, 11), 'tomllib requiere Python 3.11')
    def test_version_y_cli_python(self):
        self.escribe('pyproject.toml', '[project]\nversion="1.0.1"\n[project.scripts]\nmapa-cli="app:main"')
        self.escribe('CLAUDE.md', '**Versión:** v1.0.0')
        self.assertEqual(self.revisa(), ['version'])
        self.assertTrue(any('mapa-cli' in x['mensaje'] for x in self.h))

    def test_estado_sin_fecha_y_uso_vacio(self):
        self.escribe('README.md', '# Faro\n\nConvierte mapas a texto.\n\n## Uso\n\n## Estado\nActivo\n')
        self.assertEqual(self.revisa(), ['uso'])
        self.assertEqual(self.datos['avisos'], 1)

    def test_salida_desfasada(self):
        self.escribe('README.md', BASE + '<!-- docs:correr -->\n```bash\necho mal\n```\n\n```text\nbien\n```')
        self.assertEqual(self.revisa('--correr'), ['salida'])
        self.assertEqual(self.h[0]['linea'], 12)

    def test_no_confunde_una_lista_con_un_parrafo(self):
        self.escribe('README.md', BASE + '- Otra entrada de la lista.\n' * 30)
        self.assertEqual(self.revisa(), [])
        self.assertEqual(self.datos['avisos'], 0)

    def test_no_omite_script_ausente_ni_confunde_un_ejemplo(self):
        self.escribe('README.md', BASE + '''Revisa `scripts/borrado.py`.
## Cómo probar
```sh
bash scripts/falta.sh
```
## Ejemplos de otro repo
[manual](manual-ajeno.md)
''')
        self.assertCountEqual(self.revisa(), ['ruta', 'orden'])

    def test_reglas_de_compilacion_y_cli(self):
        self.escribe('Makefile', 'informe:\n\ttrue\n')
        self.escribe('bin/consulta')
        self.escribe('README.md', BASE + '## Cómo probar\n`make informe`\n')
        self.assertEqual(self.revisa(), [])
        self.assertEqual([x['archivo'] for x in self.h], ['bin/consulta'])

    def test_marcador_en_lista_y_prosa_normal(self):
        self.escribe('README.md', BASE + '- TODO escribir tutorial\n- Alcance: **por definir**\nSe llevó TODO el material.\n')
        self.assertEqual(self.revisa(), ['marcador'] * 2)

    def test_citas_con_espacios_y_archivos_generados(self):
        self.escribe('scripts/con espacios.py')
        self.escribe('README.md', BASE + '## Cómo correr\n`python3 "scripts/con espacios.py"`\n'
                     'Presente `scripts/falta uno.py`.\nGenera `scripts/datos.json`.\n')
        self.assertEqual(self.revisa(), ['ruta'])
        self.assertIn('falta uno.py', self.h[0]['mensaje'])

    def test_uso_sin_ejecucion_de_bloques_ajenos(self):
        self.escribe('README.md', BASE + '## Cómo probar\n```bash\npython3 -c "print(1)"\n```\n'
                     '```json\n{"x": "script.sh"}\n```\n`npm run faltante`\n')
        self.assertEqual(self.revisa(), ['orden'])
        self.assertIn('faltante', self.h[0]['mensaje'])

    def test_material_ajeno_no_declara_rutas_propias(self):
        self.escribe('docs/tareas/reto.md', 'Corrige `scripts/del-ejercicio.py`.')
        self.escribe('docs/notas.md', '[fuente]: `codigo.py` lanza la aplicación.\nLa fuente `src/plugin/main.cpp` de otro paquete.')
        self.assertEqual(self.revisa(), [])

    def test_plantillas(self):
        subprocess.run(['git', 'init', '-q'], cwd=self.repo, check=True)
        for nombre in ('README', 'ARQUITECTURA', 'ANALISIS', 'REFERENCIA'):
            texto = (SCRIPT.parent.parent / 'plantillas' / (nombre + '.md')).read_text()
            self.escribe(('' if nombre == 'README' else 'docs/') + nombre + '.md', texto)
        subprocess.run(['git', 'add', '.'], cwd=self.repo, check=True)
        self.assertEqual(self.revisa(), ['marcador'] * 4)
        self.assertFalse(any(x['regla'] in ('enlace', 'ancla', 'huerfano') for x in self.h))

    def test_lo_que_cuenta_un_momento_no_es_falla(self):
        for doc in ('memory/proyecto-x.md', 'docs/councils/acta.md', 'docs/informes/ventas.md', 'docs/2026-09-11-auditoria.md', 'docs/backlog.md'):
            self.escribe(doc, 'Se corría con `scripts/viejo.py`.\nTODO: revisar')
        self.assertEqual(self.revisa(), [])
        self.escribe('skills-terceros/ajena/SKILL.md', '[roto](nada.md)')
        self.escribe('scripts/nuevo.py')
        self.escribe('docs/guia.md', 'Se corre con `scripts/viejo.py`.')
        self.assertEqual(self.revisa(), ['ruta'])

    def test_la_ruta_del_proyecto_de_al_lado(self):
        vecino = self.repo.parent / 'otro-proyecto'
        (vecino / 'scripts').mkdir(parents=True)
        (vecino / '.git').mkdir()
        (vecino / 'scripts/x.py').touch()
        self.escribe('docs/guia.md', 'En otro-proyecto está `scripts/x.py`.')
        self.assertEqual(self.revisa(), [])
        self.escribe('scripts/nuevo.py')
        self.escribe('docs/guia.md', 'Aquí está `scripts/x.py`.\nEn otro-proyecto está `scripts/y.py`.')
        self.assertEqual(self.revisa(), ['ruta', 'ruta'])


if __name__ == '__main__':
    unittest.main()
