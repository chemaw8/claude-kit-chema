import json
import os
import sys
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import documentar as d


def hecho(i):
    return dict(tema=str(i % 4), pregunta=f'Pregunta {i}?', hecho=f'Respuesta {i}',
                archivo='guia.txt', cita=f'Evidencia {i}.', si_no_lo_sabe='elige mal', dano='alto')


class Flujo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.p = self.base / 'repo'
        self.p.mkdir()
        self.r = self.p / 'README.md'
        self.r.write_text('Antes')
        (self.p / 'guia.txt').write_text('\n'.join(hecho(i)['cita'] for i in range(24)))
        self.calls = []
        self.v2 = 'Mejora'
        self.peor = True
        self.grave = False
        for mock in (patch.object(d, 'BASE', self.base / 'estado'), patch.object(d, 'modelo', self.modelo)):
            mock.start()
            self.addCleanup(mock.stop)

    def modelo(self, rol, tarea, datos):
        self.calls.append((rol, tarea, datos))
        if tarea == 'hechos':
            j = dict(hechos=[hecho(i) for i in range(25)], preguntas=[])
        elif tarea in ('escribir', 'arreglar', 'corregir', 'generico'):
            j = dict(readme='Base' if tarea == 'escribir' else self.v2, rechazos=[], preguntas=[])
        elif tarea == 'contrastar':
            j = dict(fallas=[dict(archivo='guia.txt', cita='Evidencia 1.', gravedad='alta',
                                  motivo='error')] if self.grave else [])
        elif tarea == 'leer':
            cita = datos['documentos']['README.md']
            j = [dict(respuesta=cita, cita=cita) for _ in datos['preguntas']]
        else:
            falla = self.en_a(datos) or (self.peor and datos['documentos']['README.md'] == 'Mejora')
            j = ['no lo dice' if falla else 'acierta' for _ in datos['hechos']]
        return j, 0.1, 'doble'

    def en_a(self, datos):
        return datos['hechos'] == json.loads((self.estado / 'A.json').read_text())

    def ejecutar(self, **kw):
        copia = d.preparar(self.p)
        self.estado = copia.estado
        return d.generar(copia, autorizar=copia.huella, experimental=True, **kw)

    def test_reserva_y_reanuda(self):
        r = self.ejecutar(medir=True)
        a, b = [json.loads((self.estado / f'{x}.json').read_text()) for x in 'AB']
        self.assertEqual((len(a), len(b)), (12, 12))
        self.assertFalse({x['cita'] for x in a} & {x['cita'] for x in b})
        self.assertNotIn(hecho(24)['cita'], str(a + b))
        for rol, tarea, datos in self.calls:
            if rol == 'autor':
                for x in (a + b if tarea == 'escribir' else b):
                    self.assertNotIn(x['pregunta'], str(datos))
            if tarea == 'leer':
                self.assertNotIn('guia.txt', datos['documentos'])
        self.assertEqual(sum(t == 'arreglar' for _, t, _ in self.calls), 1)
        self.assertEqual(r['entrega'], 'v1')
        self.assertEqual(len(r['B']['antes']), 2)
        n = len(self.calls)
        self.ejecutar(medir=True)
        self.assertEqual(len(self.calls), n)
        self.assertEqual(self.r.read_text(), 'Antes')

    def test_empate_y_tope(self):
        self.peor = False
        self.assertEqual(self.ejecutar()['entrega'], 'v2')
        self.v2 = 'larga\n' * 10
        (self.p / 'extra.md').write_text('Cambio')
        self.assertEqual(self.ejecutar()['entrega'], 'v1')

    def test_contraste_repetido(self):
        self.grave = True
        with self.assertRaises(ValueError):
            self.ejecutar()
        self.assertEqual(sum(t == 'contrastar' for _, t, _ in self.calls), 3)
        with self.assertRaises(ValueError):
            d.aplicar(self.p, True)

    def test_no_pisa(self):
        self.ejecutar()
        self.r.write_text('Otra edición')
        with self.assertRaises(ValueError):
            d.aplicar(self.p, True)
        self.assertEqual(self.r.read_text(), 'Otra edición')

    def test_git(self):
        subprocess.run(['git', 'init', '-q', str(self.p)], check=True)
        self.ejecutar()
        with self.assertRaises(ValueError):
            d.aplicar(self.p, True)

    def test_aprobar_y_aplicar(self):
        (self.p / '.env').write_text('omitido')
        (self.p / 'link.md').symlink_to(self.p / '.env')
        (self.p / 'otro.md').write_text('correo: ejemplo@example.org')
        c = d.preparar(self.p)
        self.assertNotIn('omitido', str(c.archivos))
        self.assertNotIn('@example.org', str(c.archivos))
        with self.assertRaises(ValueError):
            d.generar(c, autorizar='otra')
        self.assertFalse(self.calls)
        d.generar(c, autorizar=c.huella)
        self.assertEqual([t for _, t, _ in self.calls], ['escribir', 'contrastar'])
        with patch('builtins.input', return_value='no'):
            d.aplicar(self.p, False)
        self.assertEqual(self.r.read_text(), 'Antes')
        for args in (['init', '-q'], ['add', 'README.md'], ['-c', 'user.name=test', '-c', 'user.email=test@example.org', 'commit', '-qm', 'base']):
            subprocess.run(['git', '-C', str(self.p), *args], check=True)
        d.aplicar(self.p, True)
        self.assertEqual(self.r.read_text().strip(), 'Base')

    def test_brazos(self):
        j = self.ejecutar(comparar=True)
        self.assertEqual(set(j['B']), {'v1', 'v2', 'generica'})
        self.assertTrue(all(len(x) == 2 for x in j['B'].values()))
        brazos = [datos for _, t, datos in self.calls if t in ('arreglar', 'generico')]
        self.assertEqual([b['readme'] for b in brazos], ['Antes', 'Antes'])
        self.assertNotIn('fallos', brazos[1])
        with self.assertRaises(ValueError):
            d.aplicar(self.p, True)

    def test_exclusion_comun(self):
        self.assertEqual(d.puntajes({'a': [{'1': 'examen malo', '2': 'acierta'}],
                                      'b': [{'1': 'acierta', '2': 'no lo dice'}]}), {'a': 100, 'b': 0})

    def test_interrupcion(self):
        def cortar(rol, tarea, datos):
            if tarea == 'arreglar':
                raise RuntimeError('interrupción')
            return self.modelo(rol, tarea, datos)
        with patch.object(d, 'modelo', cortar), self.assertRaises(RuntimeError):
            self.ejecutar()
        self.ejecutar()
        self.assertEqual(sum(t == 'escribir' for _, t, _ in self.calls), 1)

    def test_cli_aislado(self):
        # Los ejecutables reciben el JSON por stdin, sin acceso por herramientas.
        env = dict(os.environ, HOME=str(self.base), PATH=str(self.base) + os.pathsep + os.environ['PATH'])
        pi = self.base / 'pi'
        pi.write_text('''#!/usr/bin/env python3
import json, sys
assert '--no-tools' in sys.argv and '--no-session' in sys.argv
texto = sys.stdin.read()
r = {'readme': 'Base'} if 'Escribe README.md' in texto else {'fallas': []}
m = {'role': 'assistant', 'content': [{'type': 'text', 'text': json.dumps(r)}],
     'usage': {'cost': {'total': 0.1}}}
print(json.dumps({'type': 'message_end', 'message': m}))
''')
        pi.chmod(0o700)
        cmd = [sys.executable, '-I', d.__file__, str(self.p), '--barato']
        primera = subprocess.run(cmd, capture_output=True, env=env, text=True)
        self.assertIn('--autorizar', primera.stderr)
        huella = primera.stderr.split()[-1]
        lista = subprocess.run(cmd + ['--autorizar', huella], capture_output=True, env=env, text=True)
        self.assertEqual(lista.returncode, 0, lista.stderr)
        self.assertIn('0.20 USD', lista.stdout)
        self.assertEqual(self.r.read_text(), 'Antes')

    def test_sin_cita_no_acierta(self):
        c = d.preparar(self.p)
        run = d.Corrida(c)
        with patch.object(run, 'pedir', side_effect=[[{'respuesta': 'sí', 'cita': 'inventada'}], ['acierta']]):
            notas = run.examinar('B', 'Base', [dict(hecho(1), id='h01')])
        self.assertEqual(notas, {'h01': 'no lo dice'})

    def test_sin_evidencia(self):
        (self.p / 'guia.txt').write_text('Nada que citar')
        with self.assertRaisesRegex(ValueError, 'Menos de 16'):
            self.ejecutar()
        self.assertEqual([t for _, t, _ in self.calls], ['hechos'] * 3)

    def test_cambio_durante_confirmacion(self):
        self.ejecutar()
        def editar(_):
            self.r.write_text('Edición')
            return 'sí'
        with patch('builtins.input', editar), self.assertRaises(ValueError):
            d.aplicar(self.p)
        self.assertEqual(self.r.read_text(), 'Edición')

    def test_ordenes_sin_ejecucion(self):
        c = d.preparar(self.p)
        run = d.Corrida(c)
        texto = run.contrastar('v1', '`git status`', 70)
        self.assertIn('sin probar: ejecución no autorizada', texto)

    def test_revisar(self):
        self.r.write_text('`ruta/no.md` [ver](otro.md)\n```bash\npython3 falta.py\n```')
        self.assertEqual(len(d.rotas(self.r.read_text(), {'README.md'})), 3)


if __name__ == '__main__':
    unittest.main()
