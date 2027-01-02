#!/usr/bin/env python3
import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import documentar


class Revisar(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name) / 'proyecto'
        self.p.mkdir()

    def pon(self, ruta, texto=''):
        f = self.p / ruta
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(texto, encoding='utf8')
        return f

    def git(self, *args):
        subprocess.run(['git', '-C', str(self.p), '-c', 'user.name=prueba', '-c', 'user.email=prueba@example.com', *args],
                       check=True, capture_output=True)

    def guarda(self):
        if not (self.p / '.git').exists():
            self.git('init', '-q')
        self.git('add', '-A')
        self.git('commit', '-q', '--no-verify', '-m', 'x')

    def corre(self):
        sale, falla = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(sale), contextlib.redirect_stderr(falla):
            codigo = documentar.main(['revisar', str(self.p)])
        return codigo, sale.getvalue().splitlines(), falla.getvalue()

    def test_dice_que_no_existe_y_en_que_renglon(self):
        for f in ('docs/guia.md', 'scripts/otro.py', 'src/a.toml'):
            self.pon(f)
        self.pon('README.md', '# X\n[guía](docs/guia.md) y [otra](docs/vieja.md#parte)\n\n```bash\n# comentario\npython3 scripts/no_esta.py --todo   # dice listo\n```\nEdita `src/fantasma.toml`.\n')
        codigo, sale, _ = self.corre()
        self.assertEqual(codigo, 1)
        self.assertEqual(sale[:-1], ['README.md:2: no existe docs/vieja.md', 'README.md:6: no existe scripts/no_esta.py',
                                     'README.md:8: no existe src/fantasma.toml'])

    def test_no_marca_lo_que_no_es_un_archivo_de_aqui(self):
        self.pon('README.md', '[web](https://example.com/a.md) [correo](mailto:a@example.com) `~/notas/a.md` `/etc/hosts.conf` '
                              '`specs/NNN-tema/spec.md` `<carpeta>/a.md` `3.14` `git status` [arriba](#x)\n')
        self.assertEqual(self.corre()[0], 0)

    def test_lo_de_otro_repositorio_o_lo_que_se_genera(self):
        """Los 16 primeros avisos en proyectos reales eran de estos, y ninguno era un error."""
        self.pon('docs/a.md')
        self.pon('README.md', 'Lo toma `asistente.sh`, en el otro repositorio (`pruebas/ci.sh`). Deja `reporte.gif` y `./borrar`; no hay `skins/`.\n\n```\n./entorno/pi\nbash pruebas/ci.sh\n```\n')
        self.assertEqual(self.corre()[0], 0)
        self.pon('README.md', '`./instalar.sh` y `docs/b.md` sí serían de aquí.\n')
        self.assertEqual(self.corre()[1][:-1], ['README.md:1: no existe ./instalar.sh', 'README.md:1: no existe docs/b.md'])

    def test_un_bloque_que_se_va_a_otra_carpeta(self):
        self.pon('docs/a.md')
        self.pon('README.md', '```\ncd ~/otro\nbash docs/x.sh\n```\n```\nbash docs/y.sh\n```\n')
        self.assertEqual(self.corre()[1][:-1], ['README.md:6: no existe docs/y.sh'])

    def test_nombrado_sin_su_carpeta(self):
        self.pon('herramientas/util.py')
        self.pon('README.md', '`util.py` y `python3 util.py` se entienden; [util](util.py) no abre.\n')
        codigo, sale, _ = self.corre()
        self.assertEqual((codigo, sale[:-1]), (1, ['README.md:1: no existe util.py']))

    def test_lo_que_git_ignora_se_genera(self):
        self.pon('.gitignore', 'salida/\n')
        self.pon('docs/a.md')
        self.pon('README.md', 'Deja [esto](salida/reporte.html) y `docs/reporte2.html`.\n')
        self.guarda()
        self.assertEqual(self.corre()[1][:-1], ['README.md:1: no existe docs/reporte2.html'])

    def test_guiones_de_npm(self):
        self.pon('package.json', '{"scripts": {"build": "x"}}')
        self.pon('README.md', '`npm run build` y `npm run publicar`\n')
        self.assertEqual(self.corre()[1][:-1], ['README.md:1: package.json no trae «publicar»'])

    def test_decisiones_posteriores(self):
        self.pon('README.md', '# X\n')
        self.pon('DECISIONES.md', '## Vieja\n')
        self.guarda()
        self.assertEqual(len(self.corre()[1]), 1)
        self.pon('DECISIONES.md', '## Vieja\n\n## Nueva\nSe cambió el motor.\n')
        self.guarda()
        codigo, sale, _ = self.corre()
        self.assertEqual(codigo, 0)   # un cambio posterior no prueba que el README esté mal
        self.assertEqual(sale[:-1], ['DECISIONES.md: 2 renglones posteriores al README', '   ## Nueva'])
        self.pon('DECISIONES.md', '## Vieja\n' + ''.join(f'## Nueva {i}\n' for i in range(9)))
        self.assertEqual(self.corre()[1][:-1], ['DECISIONES.md: 9 renglones posteriores al README; los últimos 5 títulos de 9:', *(f'   ## Nueva {i}' for i in range(4, 9))])
        self.pon('README.md', '# X, ya con lo nuevo\n')
        self.assertEqual(len(self.corre()[1]), 1)
        self.guarda()
        self.assertEqual(len(self.corre()[1]), 1)

    def test_sin_git_compara_fechas(self):
        r, n = self.pon('README.md', '# X\n'), self.pon('CONTINUAR.md', 'sigue\n')
        os.utime(r, (1000, 1000))
        os.utime(n, (2000, 2000))
        self.assertEqual(self.corre()[1][:-1], ['CONTINUAR.md: más nuevo que el README'])

    def test_repositorio_sin_commits(self):
        self.pon('README.md', '[a](no.md)\n')
        self.git('init', '-q')
        self.assertEqual(self.corre()[0], 1)

    def test_no_pudo_revisar(self):
        codigo, sale, falla = self.corre()
        self.assertEqual((codigo, sale), (2, []))
        self.assertIn('no tiene README.md', falla)

    def test_no_cambia_nada(self):
        self.pon('README.md', '`a.py` [b](b.md)\n')
        self.guarda()
        antes = {f: f.stat().st_mtime_ns for f in self.p.rglob('*')}
        self.corre()
        self.assertEqual(antes, {f: f.stat().st_mtime_ns for f in self.p.rglob('*')})


    def test_una_nota_que_git_no_sigue(self):
        self.pon('README.md', '# Hola\n')
        self.git('init', '-q')
        self.git('add', 'README.md')
        self.git('commit', '-qm', 'uno')
        os.utime(self.p / 'README.md', (1, 1))
        self.pon('CONTINUAR.md', '# algo nuevo\n')
        dijo = io.StringIO()
        with contextlib.redirect_stdout(dijo):
            self.assertEqual(documentar.main(['revisar', str(self.p)]), 0)
        self.assertIn('CONTINUAR.md: más nuevo que el README', dijo.getvalue())

    def test_un_package_raro_y_una_maquina_sin_git(self):
        self.pon('README.md', '```bash\nnpm run x\n```\n')
        self.pon('package.json', '[]')
        self.pon('DECISIONES.md', '# algo nuevo\n')
        os.utime(self.p / 'README.md', (1, 1))
        dijo = io.StringIO()
        with unittest.mock.patch.dict(os.environ, {'PATH': '/no-existe'}), contextlib.redirect_stdout(dijo):
            self.assertEqual(documentar.main(['revisar', str(self.p)]), 1)
        self.assertIn('no trae «x»', dijo.getvalue())
        self.pon('package.json', '{"scripts": ')
        with contextlib.redirect_stdout(io.StringIO()) as roto:
            self.assertEqual(documentar.main(['revisar', str(self.p)]), 1)
        self.assertIn('no trae «x»', roto.getvalue())
        self.assertIn('DECISIONES.md: más nuevo que el README', dijo.getvalue())

if __name__ == '__main__':
    unittest.main()
