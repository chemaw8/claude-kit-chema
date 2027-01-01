"""Aceptación de la spec 002. Ejecutar con python3 scripts/test_cierre_aceptacion.py."""

import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PROGRAMA = Path(os.environ.get("CIERRE_PROGRAMA", SCRIPTS / "cierre.py")).absolute()
ROTAR = SCRIPTS / "rotar-continuar.sh"
SELLO = SCRIPTS / "sello-push.sh"
HOOKS = SCRIPTS.parent / "hooks"
MAIN = "refs/heads/main"
PREFIJO = "refs/respaldo/mesa/"
COPIA = PREFIJO + "main"
BORRADOR = """## Dónde vamos
Se validó la exportación.
## Siguiente paso
Revisar los archivos generados.
## Cómo retomar
Ejecutar `git status`.
## Bloqueadores
Ninguno.
"""
GH = """#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
if not args or args[0] != 'api' or os.getenv('SIN_SESION'):
    sys.exit(1)
ruta = next((a.strip('/') for a in args if a.strip('/').startswith('repos/') or a.strip('/') == 'user'), '')
partes = ruta.split('/')
yo = {'login': 'autor'}
if ruta == 'user':
    dato = yo
elif partes[:2] == ['repos','autor'] and partes[2:] and partes[2] in json.loads(os.environ['REPOS']):
    config = json.loads(os.environ['REPOS'])[partes[2]]
    if partes[3:] == ['collaborators']:
        dato = [yo] + ([{'login':'colega'}] if config['compartido'] else [])
    elif len(partes) == 3:
        dato = {'private':config['privado'], 'permissions':{'push':config['push']}}
    else:
        sys.exit(1)
else:
    sys.exit(1)
for flag in ('--jq', '-q'):
    if flag in args:
        query = args[args.index(flag)+1]
        if query == '.[].login':
            print(*(d['login'] for d in dato), sep='\\n'); sys.exit()
        for key in query.lstrip('.').split('.'):
            dato = dato[key]
        break
print(dato if isinstance(dato, str) else json.dumps(dato))
"""


class Cierre(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)      # git limpia al fondo y a veces escribe mientras se borra: tiraba el CI
        self.home = Path(tmp).resolve()
        self.bin = self.home / "bin"
        self.bin.mkdir()
        self.remotos = self.home / "remotos"
        (self.remotos / "autor").mkdir(parents=True)
        self.ledger = self.home / "gate.jsonl"
        self.env = {
            "HOME": str(self.home),
            "TMPDIR": str(self.home),
            "LC_ALL": "C.UTF-8",
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "PYTHONDONTWRITEBYTECODE": "1",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CEILING_DIRECTORIES": str(self.home),
            "GIT_EDITOR": "true",
            "KIT_MAQUINA": "mesa",
            "KIT_GATE_LEDGER": str(self.ledger),
            "SELLO_PRUEBAS": "true",
            "SELLO_REVISOR": 'echo \'{"hallazgos":[],"previos":[],"no_verificable":[]}\'',
            "REPOS": "{}",
        }
        self.ejecutable(self.bin / "gh", GH)
        self.ejecutable(self.bin / "claude", "#!/bin/sh\nexit 1\n")
        for key, val in [
            ("user.name", "Autor"),
            ("user.email", "autor@example.invalid"),
            ("init.defaultBranch", "main"),
            ("gc.auto", "0"),
            (f"url.{self.remotos.as_uri()}/.insteadOf", "https://github.com/"),
            ("kit-chema.subir", "true"),  # la spec cambió el 2026-12-28 (RF-3): nada sube sin que la persona lo autorice una vez
        ]:
            self.git(self.home, "config", "--global", key, val)
        self.r = self.repo("uno", "Árbol de prueba")
        self.b = self.bare("uno")
        self.base = self.sha(self.r)
        self.borrador = self.home / "nuevo cierre.md"
        self.borrador.write_text(BORRADOR)

    @staticmethod
    def ejecutable(p, texto):
        p.write_text(texto)
        p.chmod(0o700)

    def ejecutar(self, cwd, *args, check=True, entrada="", timeout=30):
        return subprocess.run(
            args,
            cwd=cwd,
            env=self.env,
            text=True,
            input=entrada,
            capture_output=True,
            check=check,
            timeout=timeout,
        )

    def git(self, r, *args, entrada=""):
        return self.ejecutar(r, "git", *args, entrada=entrada).stdout.rstrip("\n")

    def sha(self, r, ref="HEAD"):
        return self.git(r, "rev-parse", "--verify", ref)

    def refs(self, r, *prefijos):
        lineas = self.git(r, "for-each-ref", "--format=%(refname) %(objectname)", *prefijos)
        return dict(l.split() for l in lineas.splitlines())

    def bare(self, nombre):
        return self.remotos / "autor" / (nombre + ".git")

    def permisos(self, nombre="uno", privado=True, push=True, compartido=False):
        repos = json.loads(self.env["REPOS"])
        repos[nombre] = {"privado": privado, "push": push, "compartido": compartido}
        self.env["REPOS"] = json.dumps(repos)

    def repo(self, nombre, carpeta=None):
        r = self.home / (carpeta or nombre)
        self.permisos(nombre)
        self.git(self.home, "init", "--bare", self.bare(nombre))
        self.git(self.home, "init", r)
        self.commit(r, "base", "inicio")
        self.git(r, "remote", "add", "origin", f"https://github.com/autor/{nombre}.git")
        self.git(r, "push", "-u", "origin", "main")
        return r

    def commit(self, r, archivo="local", texto="trabajo"):
        (r / archivo).write_text(texto + "\n")
        self.git(r, "add", "--", archivo)
        self.git(r, "commit", "-m", "Cambio de " + archivo)
        return self.sha(r)

    def cli(self, *args, rc=None, cwd=None, prohibido=None, timeout=30):
        p = self.ejecutar(cwd or self.r, "python3", PROGRAMA, *args, "--json", check=False, timeout=timeout)
        # Python también sale 2 cuando falta el archivo: nunca aprobar por accidente.
        self.assertTrue(PROGRAMA.is_file(), f"Falta el programa: {PROGRAMA}")
        if prohibido:
            self.assertFalse(prohibido in p.stdout or prohibido in p.stderr, "Valor expuesto")
        if rc is not None:
            self.assertEqual(p.returncode, rc)
        if p.returncode == 2 and not p.stdout.strip():
            return {}
        datos = json.loads(p.stdout)
        self.assertIsInstance(datos, list)
        por_repo = {}
        for d in datos:
            self.assertTrue({"repo", "rama", "estado", "razon", "sha", "sucios", "otras"} <= d.keys())
            self.assertIn(d["estado"], ("github", "respaldo", "revision", "solo-aqui", "sin-comprobar"))
            ruta = Path(d["repo"]).resolve()
            self.assertNotIn(ruta, por_repo)
            por_repo[ruta] = d
        return por_repo

    def terminar(self, *args, proyecto=None, **kw):
        return self.cli("terminar", proyecto or self.r, "--borrador", self.borrador, *args, **kw)

    def comprobar(self, d, estado, r=None, otras=0):
        r = r or self.r
        self.assertEqual(d["estado"], estado)
        self.assertEqual(d["otras"], otras)
        self.assertTrue(d["sha"])
        self.assertTrue(self.sha(r).startswith(d["sha"]))
        self.assertEqual(d["rama"], self.git(r, "branch", "--show-current"))
        if estado == "solo-aqui":
            self.assertTrue(d["razon"])

    def pendientes(self):
        (self.r / "base").write_text("preparado\n")
        self.git(self.r, "add", "base")
        (self.r / "base").write_text("todavía no\n")
        (self.r / "sin añadir").write_text("nuevo\n")

    def trabajo(self):
        return (
            self.git(self.r, "ls-files", "--stage", "--", "base", "sin añadir"),
            (self.r / "base").read_bytes(),
            (self.r / "sin añadir").read_bytes(),
        )

    def test_escenario_bare_y_gh(self):
        sha = self.commit(self.r)
        self.git(self.r, "push", "origin", "HEAD:" + COPIA)
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: sha})
        self.assertIn(sha + "\t" + COPIA, self.git(self.r, "ls-remote", "origin").splitlines())

        def api(ruta):
            return json.loads(self.ejecutar(self.r, "gh", "api", ruta).stdout)

        self.assertEqual(api("user"), {"login": "autor"})
        self.assertEqual(api("repos/autor/uno"), {"private": True, "permissions": {"push": True}})
        self.permisos(privado=False, compartido=True, push=False)
        self.assertEqual(api("repos/autor/uno"), {"private": False, "permissions": {"push": False}})
        self.assertEqual(api("repos/autor/uno/collaborators"), [{"login": "autor"}, {"login": "colega"}])

    def test_escenario_contrato_y_secreto(self):
        self.proyecto_anterior(self.r)
        self.borrador.write_text(self.encabezado(self.r) + "\n" + BORRADOR)
        self.ejecutar(self.r, "bash", ROTAR, "rotar", self.r, self.borrador)
        self.ejecutar(self.r, "bash", ROTAR, "contrato", self.r)
        self.assertIn("Pendiente histórico", (self.r / "docs/bitacora.md").read_text())
        (self.r / "clave").write_text("ToKeN: " + self.sintetico())
        self.git(self.r, "add", "clave")
        p = self.ejecutar(
            self.r,
            "bash",
            HOOKS / "anti-secretos.sh",
            check=False,
            entrada=json.dumps({"tool_input": {"command": "git commit"}}),
        )
        self.assertEqual(p.returncode, 2)

    def test_escenario_sello_real(self):
        self.gate()
        sha = self.commit(self.r)
        entrada = json.dumps(
            {"tool_name": "Bash", "cwd": str(self.r), "tool_input": {"command": "git push origin main"}}
        )
        for esperado in (2, 0):
            if esperado == 0:
                self.ejecutar(self.r, "bash", SELLO, "revisar", self.r)
            p = self.ejecutar(self.r, "bash", HOOKS / "sello-push.sh", entrada=entrada, check=False)
            self.assertEqual(p.returncode, esperado)
        self.assertIn(("permitido", sha), self.eventos())
        self.env["SELLO_PRUEBAS"] = "false"
        bloqueado = self.commit(self.r, "otro")
        p = self.ejecutar(self.r, "bash", SELLO, "revisar", self.r, check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn(("revision", bloqueado), self.eventos())
        p = self.ejecutar(self.r, "bash", HOOKS / "sello-push.sh", entrada=entrada, check=False)
        self.assertEqual(p.returncode, 2)

    def test_rf01_estado_no_escribe_ni_refresca_indice(self):
        self.pendientes()
        self.git(self.b, "update-ref", COPIA, self.base)

        def foto():
            return {p: p.read_bytes() for raiz in (self.r, self.b) for p in raiz.rglob("*") if p.is_file()}

        antes = foto()
        d = self.cli("estado", rc=0)[self.r]
        self.assertEqual(antes, foto())
        self.comprobar(d, "github")
        self.assertTrue(d["sucios"])

    def test_rf02_todas_las_ramas_y_trabajo_parcial(self):
        self.git(self.r, "switch", "-c", "a/b/c")
        rama = self.commit(self.r)
        self.git(self.r, "switch", "main")
        main = self.commit(self.r, "otro")
        self.pendientes()
        antes = self.trabajo(), self.refs(self.r, "refs/heads"), self.git(self.r, "ls-files", "-s")
        self.comprobar(self.cli("estado", rc=1)[self.r], "solo-aqui", otras=1)
        self.comprobar(self.cli("respaldar", rc=0)[self.r], "respaldo")
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: main, PREFIJO + "a--b--c": rama})
        self.assertEqual(
            antes, (self.trabajo(), self.refs(self.r, "refs/heads"), self.git(self.r, "ls-files", "-s"))
        )
        self.assertEqual((self.r / "otro").read_text(), "trabajo\n")

    def test_rf02_suelto(self):
        self.git(self.r, "switch", "--detach")
        sha = self.commit(self.r)
        self.assertEqual(self.cli("respaldar", rc=0)[self.r]["estado"], "respaldo")
        self.assertEqual(self.refs(self.b), {MAIN: self.base, PREFIJO + "suelto-" + sha[:7]: sha})
        self.assertEqual(self.git(self.r, "branch", "--show-current"), "")
        self.assertEqual(self.sha(self.r), sha)

    def test_rf02_150_ramas(self):
        arbol = self.sha(self.r, "HEAD^{tree}")
        ramas = {
            f"r{i}": self.git(self.r, "commit-tree", arbol, "-p", self.base, "-m", str(i))
            for i in range(149)
        }
        self.git(
            self.r,
            "update-ref",
            "--stdin",
            entrada="".join(f"create refs/heads/{n} {s}\n" for n, s in ramas.items()),
        )
        self.comprobar(self.cli("estado", rc=1)[self.r], "github", otras=149)
        self.comprobar(self.cli("respaldar", rc=0, timeout=60)[self.r], "github")
        self.assertEqual(self.refs(self.b), {MAIN: self.base, **{PREFIJO + n: s for n, s in ramas.items()}})

    def test_rf02_worktrees_separados(self):
        otro = self.home / "otra copia"
        self.git(self.r, "worktree", "add", "-b", "lado", otro)
        sha = self.commit(otro)
        datos = self.cli("respaldar", "--repo", self.r, "--repo", otro, rc=0)
        self.comprobar(datos[self.r], "github")
        self.comprobar(datos[otro], "respaldo", otro)
        self.assertEqual(self.refs(self.b), {MAIN: self.base, PREFIJO + "lado": sha})

    def test_rf02_maquina_archivo(self):
        del self.env["KIT_MAQUINA"]
        p = self.home / ".claude/kit-chema/maquina"
        p.parent.mkdir(parents=True)
        p.write_text("portatil\notra\n")
        sha = self.commit(self.r)
        self.cli("respaldar", rc=0)
        self.assertEqual(self.refs(self.b), {MAIN: self.base, "refs/respaldo/portatil/main": sha})

    def denegado(self, rc=1):
        self.commit(self.r)
        d = self.cli("respaldar", rc=rc)[self.r]
        self.assertEqual(self.refs(self.b), {MAIN: self.base})
        self.assertTrue(d["razon"])
        if rc == 1:
            self.comprobar(d, "solo-aqui")

    def test_rf03_publico_incluso_con_permiso_expreso(self):
        self.permisos(privado=False)
        self.git(self.r, "config", "kit-chema.respaldo", "true")
        self.denegado()

    def test_rf03_sin_permiso_de_escritura(self):
        self.permisos(push=False)
        self.denegado()

    def test_rf03_compartido_requiere_permiso_expreso(self):
        self.permisos(compartido=True)
        self.denegado()
        self.git(self.r, "config", "kit-chema.respaldo", "true")
        self.cli("respaldar", rc=0)
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: self.sha(self.r)})

    def test_rf03_solo_local_prevalece(self):
        self.git(self.r, "config", "kit-chema.respaldo", "true")
        self.git(self.r, "config", "kit-chema.solo-local", "true")
        self.denegado()

    def test_rf03_respaldo_desactivado(self):
        self.git(self.r, "config", "kit-chema.respaldo", "false")
        self.denegado()

    def test_rf03_gh_ausente(self):
        # Al quitar el doble tampoco debe quedar accesible un gh del sistema.
        (self.bin / "gh").unlink()
        herramientas = (
            "python3", "git", "sh", "bash", "env", "grep", "sed", "awk", "cat", "tr", "cut",
            "dirname", "basename", "hostname", "date",
        )
        for nombre in herramientas:
            ruta = shutil.which(nombre, path=self.env["PATH"])
            if ruta:
                (self.bin / nombre).symlink_to(ruta)
        self.env["PATH"] = str(self.bin)
        self.assertIsNone(shutil.which("gh", path=self.env["PATH"]))
        self.git(self.r, "ls-remote", "origin")
        self.denegado(rc=None)

    def test_rf03_gh_sin_sesion(self):
        self.env["SIN_SESION"] = "1"
        self.denegado(rc=None)

    def test_rf03_fuera_de_github(self):
        self.git(self.r, "remote", "set-url", "origin", self.b.as_uri())
        self.denegado()
        self.git(self.r, "config", "kit-chema.respaldo", "true")
        self.cli("respaldar", rc=0)
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: self.sha(self.r)})

    @staticmethod
    def sintetico():
        return "SoloPrueba" * 3

    def test_rf04_secreto_borrado_en_commit_posterior(self):
        self.git(self.r, "switch", "-c", "limpia")
        limpio = self.commit(self.r, "normal", "risk-assessment-" + "a" * 25)
        self.git(self.r, "switch", "main")
        valor = self.sintetico()
        peligro = self.commit(self.r, "dato", "ToKeN: " + valor)
        self.commit(self.r, "dato", "corregido")
        self.comprobar(self.cli("respaldar", rc=1, prohibido=valor)[self.r], "solo-aqui")
        self.assertEqual(self.refs(self.b), {MAIN: self.base, PREFIJO + "limpia": limpio})
        self.assertNotEqual(
            self.ejecutar(self.b, "git", "cat-file", "-e", peligro, check=False).returncode, 0
        )

    def test_rf04_formato_sin_asignacion(self):
        valor = "ghp_" + self.sintetico()
        self.commit(self.r, "dato", valor)
        self.comprobar(self.cli("respaldar", rc=1, prohibido=valor)[self.r], "solo-aqui")
        self.assertEqual(self.refs(self.b), {MAIN: self.base})

    def test_rf04_no_bloquea_lineas_eliminadas(self):
        self.commit(self.r, "dato", "ToKeN: " + self.sintetico())
        self.git(self.r, "push")
        sha = self.commit(self.r, "dato", "limpio")
        self.cli("respaldar", rc=0)
        self.assertEqual(self.sha(self.b, COPIA), sha)

    def test_rf05_amend_no_pisa_respaldo(self):
        viejo = self.commit(self.r)
        self.git(self.r, "push", "origin", "HEAD:" + COPIA)
        self.git(self.r, "commit", "--amend", "-m", "reescrito")
        nuevo = self.sha(self.r)
        self.comprobar(self.cli("respaldar", rc=0)[self.r], "respaldo")
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: viejo, COPIA + "." + nuevo[:7]: nuevo})

    def test_rf05_reset_a_un_ancestro_aun_no_publicado(self):
        nuevo = self.commit(self.r)
        viejo = self.commit(self.r, "posterior")
        self.git(self.r, "push", "origin", "HEAD:" + COPIA)
        self.git(self.r, "reset", "--keep", nuevo)
        self.cli("respaldar", rc=0)
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: viejo, COPIA + "." + nuevo[:7]: nuevo})

    def test_rf06_limpia_solo_ancestros_publicados_de_esta_maquina(self):
        viejo = self.commit(self.r)
        self.git(self.r, "push", "origin", "HEAD:" + COPIA, "HEAD:refs/respaldo/otra/main")
        nuevo = self.commit(self.r, "nuevo")
        self.git(self.r, "push")
        pendiente = self.git(
            self.r, "commit-tree", self.sha(self.r, "HEAD^{tree}"), "-p", nuevo, "-m", "sin publicar"
        )
        self.git(self.r, "push", "origin", pendiente + ":" + PREFIJO + "aislado")
        self.cli("respaldar", rc=0)
        self.assertEqual(
            self.refs(self.b),
            {MAIN: nuevo, "refs/respaldo/otra/main": viejo, PREFIJO + "aislado": pendiente},
        )

    def test_rf07_push_rechazado_no_es_respaldo(self):
        self.commit(self.r)
        self.ejecutable(self.b / "hooks/pre-receive", "#!/bin/sh\nexit 1\n")
        self.comprobar(self.cli("respaldar", rc=1)[self.r], "solo-aqui")
        self.assertEqual(self.refs(self.b), {MAIN: self.base})

    def test_rf07_tag_no_es_rama(self):
        sha = self.commit(self.r)
        self.git(self.r, "push", "origin", "HEAD:refs/tags/solo-tag")
        self.comprobar(self.cli("estado", rc=1)[self.r], "solo-aqui")
        self.cli("respaldar", rc=0)
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: sha, "refs/tags/solo-tag": sha})

    def test_rf07_servidor_sin_respuesta_con_cache_positiva(self):
        self.b.rename(self.home / "apagado")
        self.assertEqual(self.cli("estado", rc=3)[self.r]["estado"], "sin-comprobar")

    def test_rf07_rama_borrada_en_servidor(self):
        self.git(self.b, "update-ref", "-d", MAIN)
        self.comprobar(self.cli("estado", rc=1)[self.r], "solo-aqui")
        self.comprobar(self.cli("respaldar", rc=0)[self.r], "respaldo")
        self.assertEqual(self.refs(self.b), {COPIA: self.base})

    def test_rf07_otra_rama_contiene_commit_no_solo_punta(self):
        local = self.commit(self.r)
        punta = self.git(self.r, "commit-tree", self.sha(self.r, "HEAD^{tree}"), "-p", local, "-m", "extra")
        self.git(self.r, "push", "origin", punta + ":refs/heads/otra")
        self.git(self.r, "update-ref", "-d", "refs/remotes/origin/otra")
        self.comprobar(self.cli("estado", rc=0)[self.r], "github")
        self.cli("respaldar", rc=0)
        self.assertEqual(self.refs(self.b), {MAIN: self.base, "refs/heads/otra": punta})

    def test_rf07_consulta_nueva_incluso_si_el_respaldo_desaparece(self):
        self.commit(self.r)
        self.git(self.r, "push", "origin", "HEAD:" + COPIA)
        for i, estado in enumerate(("respaldo", "solo-aqui")):
            trace = self.home / f"trace{i}"
            self.env["GIT_TRACE2_EVENT"] = str(trace)
            self.comprobar(self.cli("estado", rc=i)[self.r], estado)
            self.assertTrue(
                any("ls-remote" in json.loads(l).get("argv", []) for l in trace.read_text().splitlines())
            )
            self.git(self.b, "update-ref", "-d", COPIA)

    def encabezado(self, p):
        return self.ejecutar(p, "bash", ROTAR, "anclar", p).stdout.rstrip("\n")

    def proyecto_anterior(self, p):
        p.mkdir(exist_ok=True)
        (p / "CONTINUAR.md").write_text("# CONTINUAR\nPendiente histórico\n")
        (p / "docs").mkdir()
        (p / "docs/bitacora.md").write_text("# Bitácora\nRegistro inicial\n")
        self.git(p, "add", ".")
        self.git(p, "commit", "-m", "Historia")

    def test_rf08_rotacion_subcarpeta_indice_parcial(self):
        p = self.r / "mi proyecto"
        self.proyecto_anterior(p)
        previo = self.sha(self.r)
        self.pendientes()
        antes = self.trabajo()
        (self.r / "CLAUDE.md").write_text("ajeno")
        self.git(self.r, "add", "CLAUDE.md")
        for f in ("CLAUDE.md", "AGENTS.md", "DECISIONES.md"):
            (p / f).write_text("actualizado")
        cabecera = self.encabezado(p)
        self.terminar(proyecto=p, rc=0)
        self.assertEqual(self.sha(self.r, "HEAD^"), previo)
        self.assertEqual(self.trabajo(), antes)
        self.assertEqual(self.git(self.r, "show", ":CLAUDE.md"), "ajeno")
        archivos = set(self.git(self.r, "diff", "--name-only", previo, "HEAD").splitlines())
        self.assertEqual(
            archivos,
            {
                "mi proyecto/" + f
                for f in ("CONTINUAR.md", "docs/bitacora.md", "CLAUDE.md", "AGENTS.md", "DECISIONES.md")
            },
        )
        texto = self.git(p, "show", "HEAD:./CONTINUAR.md")
        self.assertEqual(texto.splitlines()[0], cabecera)
        self.assertIn(BORRADOR.strip(), texto)
        historia = self.git(p, "show", "HEAD:./docs/bitacora.md")
        for linea in ("Registro inicial", "Pendiente histórico"):
            self.assertIn(linea, historia)
        self.ejecutar(p, "bash", ROTAR, "contrato", p)

    def test_rf08_contrato_invalido_no_commit_ni_push(self):
        self.proyecto_anterior(self.r)
        previo = self.sha(self.r)
        self.borrador.write_text(BORRADOR.replace("Revisar los archivos generados.", ""))
        self.terminar(rc=2)
        self.assertEqual(self.sha(self.r), previo)
        self.assertEqual(self.refs(self.b), {MAIN: self.base})

    def avanzar(self, archivo):
        otro = self.home / "clon"
        self.git(self.home, "clone", "https://github.com/autor/uno.git", otro)
        sha = self.commit(otro, archivo, "remoto")
        self.git(otro, "push")
        return sha

    # La spec cambió el 2026-12-28 (RF-9): antes pedía integrar con rebase lo que no chocara. Cuatro ataques prosperaron por ahí y se quitó.
    def test_rf09_si_el_servidor_avanzo_no_integra(self):
        local = self.commit(self.r)
        remoto = self.avanzar("externo")
        d = self.terminar(rc=0)[self.r]
        self.comprobar(d, "respaldo")
        self.assertTrue(d["razon"])
        self.assertEqual(self.sha(self.b, MAIN), remoto)
        self.git(self.r, "merge-base", "--is-ancestor", local, "HEAD")

    def no_rebase(self, archivo, sucio=False):
        local = self.commit(self.r)
        remoto = self.avanzar(archivo)
        if sucio:
            self.pendientes()
            antes = self.trabajo()
        d = self.terminar()[self.r]
        self.assertTrue(d["razon"])
        self.assertEqual(self.sha(self.b, MAIN), remoto)
        self.git(self.r, "merge-base", "--is-ancestor", local, "HEAD")
        self.assertEqual(self.git(self.r, "branch", "--show-current"), "main")
        self.assertEqual((self.r / "local").read_text(), "trabajo\n")
        self.assertEqual(self.git(self.r, "ls-files", "-u"), "")
        if sucio:
            self.assertEqual(self.trabajo(), antes)

    def test_rf09_mismo_archivo_aunque_git_podria_fusionar(self):
        lineas = [f"original {i}" for i in range(20)]
        self.commit(self.r, "local", "\n".join(lineas))
        self.git(self.r, "push")
        local = self.commit(self.r, "local", "\n".join(["mi inicio", *lineas[1:]]))
        otro = self.home / "clon"
        self.git(self.home, "clone", "https://github.com/autor/uno.git", otro)
        remoto = self.commit(otro, "local", "\n".join([*lineas[:-1], "su final"]))
        self.git(otro, "push")
        self.assertTrue(self.terminar()[self.r]["razon"])
        self.assertEqual(self.sha(self.b, MAIN), remoto)
        self.git(self.r, "merge-base", "--is-ancestor", local, "HEAD")

    def test_rf09_mismo_archivo_no_fuerza(self):
        self.no_rebase("local")

    def test_rf09_sucio_no_rebase_ni_stash_perdido(self):
        self.no_rebase("externo", sucio=True)

    def test_rf09_publico_no_sube(self):
        self.permisos(privado=False)
        self.commit(self.r)
        self.comprobar(self.terminar(rc=1)[self.r], "solo-aqui")
        self.assertEqual(self.refs(self.b), {MAIN: self.base})

    def test_rf09_no_recrea_rama_eliminada(self):
        self.git(self.b, "update-ref", "-d", MAIN)
        self.commit(self.r)
        self.terminar()
        self.assertEqual(self.refs(self.b, "refs/heads"), {})
        self.assertIn(BORRADOR.strip(), self.git(self.r, "show", "HEAD:CONTINUAR.md"))

    def gate(self):
        self.git(self.r, "config", "kit-chema.gate", "true")

    def eventos(self):
        if not self.ledger.exists():
            return []
        return [(e["evento"], e.get("head")) for e in map(json.loads, self.ledger.read_text().splitlines())]

    def test_rf10_sello_vigente_de_otro_repo(self):
        otro = self.repo("dos")
        self.git(otro, "config", "kit-chema.gate", "true")
        sha = self.commit(otro)
        self.ejecutar(otro, "bash", SELLO, "revisar", otro)
        self.env["SELLO_PRUEBAS"] = "false"
        datos = self.terminar("--repo", self.r, "--repo", otro, rc=0)
        self.comprobar(datos[otro], "github", otro)
        self.assertEqual(self.sha(self.bare("dos"), MAIN), sha)
        self.assertIn(("permitido", sha), self.eventos())
        self.assertEqual(self.eventos().count(("revision", sha)), 1)

    def test_rf10_esperar_sello_y_hook_para_sha_final(self):
        self.gate()
        self.comprobar(self.terminar("--esperar", rc=0)[self.r], "github")
        sha = self.sha(self.r)
        self.assertNotEqual(sha, self.base)
        self.assertEqual(self.sha(self.b, MAIN), sha)
        eventos = self.eventos()
        self.assertIn(("revision", sha), eventos)
        self.assertIn(("permitido", sha), eventos)
        self.assertLess(eventos.index(("revision", sha)), eventos.index(("permitido", sha)))

    def test_rf10_sello_anterior_no_autoriza_y_bloqueo_conserva_respaldo(self):
        self.gate()
        self.commit(self.r)
        self.ejecutar(self.r, "bash", SELLO, "revisar", self.r)
        self.env["SELLO_PRUEBAS"] = "false"
        d = self.terminar("--esperar", rc=0)[self.r]
        self.comprobar(d, "respaldo")
        self.assertTrue(d["razon"])
        self.assertIn(("revision", self.sha(self.r)), self.eventos())
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: self.sha(self.r)})

    def test_rf10_retorna_mientras_revision_sigue_viva(self):
        self.gate()
        # La prueba inyectada solo termina después de recibir la respuesta del CLI.
        self.env["SELLO_PRUEBAS"] = 'until test -f "$HOME/soltar"; do sleep 0.05; done; exit 1'
        self.env["SELLO_PRUEBAS_SEG"] = "10"
        try:
            d = self.terminar(rc=0, timeout=6)[self.r]
            self.comprobar(d, "revision")
            self.assertEqual(self.sha(self.b, MAIN), self.base)
            self.assertNotIn(("revision", self.sha(self.r)), self.eventos())
        finally:
            (self.home / "soltar").touch()
        fin = time.monotonic() + 6
        esperado = ("revision", self.sha(self.r))
        while esperado not in self.eventos() and time.monotonic() < fin:
            time.sleep(0.05)
        self.assertIn(esperado, self.eventos())
        self.assertEqual(self.sha(self.b, MAIN), self.base)

    def vault(self):
        v = self.repo("notas", "mi bóveda")
        self.env["KIT_VAULT"] = str(v)
        return v

    def test_rf11_solo_notas_pedidas_y_tras_notas(self):
        v = self.vault()
        hoy = time.strftime("%Y-%m-%d")
        nombres = ["uno.md", "otra nota.md"]
        args = []
        for n in nombres:
            (v / n).write_text(f"# {n}\nEstado al {hoy}: vigente\n\n{hoy} cambio de {n}\n")
            args.extend(["--nota", n])
        (v / "ajena.md").write_text("ajena")
        self.git(v, "add", "ajena.md")
        self.git(v, "config", "kit-chema.tras-notas", 'git rev-parse HEAD > "$HOME/tras"')
        self.terminar(*args, rc=0)
        b = self.bare("notas")
        self.assertEqual(self.sha(b, MAIN), self.sha(v))
        self.assertEqual((self.home / "tras").read_text().strip(), self.sha(v))
        self.assertEqual(
            set(self.git(b, "ls-tree", "-r", "--name-only", MAIN).splitlines()), {"base", *nombres}
        )
        for n in nombres:
            self.assertEqual(self.git(b, "show", MAIN + ":" + n), (v / n).read_text().strip())
        self.assertEqual(self.git(v, "show", ":ajena.md"), "ajena")

    def test_rf11_nota_encadenada(self):
        v = self.vault()
        hoy = time.strftime("%Y-%m-%d")
        (v / "n.md").write_text(f"Estado al {hoy}: vigente. Antes: borrador. Antes: idea.\n")
        self.nota_invalida(v)

    def test_rf11_nota_ausente(self):
        self.nota_invalida(self.vault())

    def test_rf11_nota_vieja_sin_cambios(self):
        v = self.vault()
        self.env.update(GIT_AUTHOR_DATE="2001-01-01T12:00:00Z", GIT_COMMITTER_DATE="2001-01-01T12:00:00Z")
        self.commit(v, "n.md", "Estado al 2001-01-01: inicial")
        del self.env["GIT_AUTHOR_DATE"], self.env["GIT_COMMITTER_DATE"]
        self.git(v, "push")
        os.utime(v / "n.md", (978350400, 978350400))
        self.nota_invalida(v)

    def nota_invalida(self, v):
        antes = self.sha(v), self.refs(self.bare("notas"))
        self.terminar("--nota", "n.md", rc=2)
        self.assertEqual(antes, (self.sha(v), self.refs(self.bare("notas"))))
        self.assertEqual(self.sha(self.r), self.base)
        self.assertEqual(self.refs(self.b), {MAIN: self.base})

    def repetir(self, operacion):
        self.commit(self.r)
        contador = self.home / "envios"
        self.ejecutable(self.b / "hooks/post-receive", '#!/bin/sh\ncat >> "$HOME/envios"\n')
        primero = operacion()[self.r]
        antes = self.sha(self.r), self.refs(self.b), contador.read_bytes()
        # La rotación puede consumir el archivo. Repetir con los mismos bytes.
        self.borrador.write_text(BORRADOR)
        segundo = operacion()[self.r]
        self.assertEqual(antes, (self.sha(self.r), self.refs(self.b), contador.read_bytes()))
        for k in ("estado", "sha", "rama", "otras", "sucios"):
            self.assertEqual(primero[k], segundo[k])

    def test_rf12_repetir_respaldo(self):
        self.repetir(lambda: self.cli("respaldar", rc=0))

    def test_rf12_repetir_terminar(self):
        self.repetir(lambda: self.terminar(rc=0))

    def test_rf12_respaldos_simultaneos_no_pierden_trabajo(self):
        sha = self.commit(self.r)
        self.pendientes()
        antes = self.trabajo()
        with ThreadPoolExecutor(max_workers=2) as pool:
            procesos = [pool.submit(self.cli, "respaldar") for _ in range(2)]
            for proceso in procesos:
                proceso.result()
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: sha})
        self.assertEqual(self.sha(self.r), sha)
        self.assertEqual(self.trabajo(), antes)

    def test_rf13_sin_commits_y_sin_remoto_no_impiden_respaldo(self):
        vacio = self.home / "vacio"
        self.git(self.home, "init", vacio)
        sin_remoto = self.home / "sin remoto"
        self.git(self.home, "init", sin_remoto)
        pendiente = self.commit(sin_remoto)
        sha = self.commit(self.r)
        datos = self.cli("respaldar", "--repo", vacio, "--repo", sin_remoto, "--repo", self.r)
        self.comprobar(datos[self.r], "respaldo")
        self.assertEqual(self.refs(self.b), {MAIN: self.base, COPIA: sha})
        self.assertEqual(self.refs(vacio), {})
        self.assertEqual(self.sha(sin_remoto), pendiente)
        self.assertEqual(self.git(sin_remoto, "remote"), "")

    def test_rf13_fallo_de_servidor_no_impide_segundo_respaldo(self):
        otro = self.repo("dos")
        sha = self.commit(otro)
        self.b.rename(self.home / "apagado")
        datos = self.cli("respaldar", "--repo", self.r, "--repo", otro, rc=3)
        self.assertEqual(datos[self.r]["estado"], "sin-comprobar")
        self.comprobar(datos[otro], "respaldo", otro)
        self.assertEqual(self.sha(self.bare("dos"), COPIA), sha)

    def test_rf13_sesion_pi_claude_lineas_rotas_y_repo_explicito(self):
        otro = self.repo("dos")
        tercero = self.repo("tres")
        for tipo, r in [("pi", self.r), ("claude", otro)]:
            ruta = str(r / "base")
            if tipo == "pi":
                llamada = {"type": "toolCall", "id": "a", "name": "read", "arguments": {"path": ruta}}
            else:
                llamada = {"type": "tool_use", "id": "b", "name": "Read", "input": {"file_path": ruta}}
            linea = {
                "type": "message" if tipo == "pi" else "assistant",
                "message": {"role": "assistant", "content": [llamada]},
            }
            f = self.home / (tipo + ".jsonl")
            f.write_text("{rota\n" + json.dumps(linea) + "\n{")
            self.assertEqual(set(self.cli("estado", "--sesion", f, "--repo", tercero, rc=0)), {r, tercero})
            self.env["PI_SESSION_FILE"] = str(f)
            self.assertEqual(set(self.cli("estado", rc=0, cwd=tercero)), {r})
            self.assertEqual(set(self.cli("estado", "--repo", tercero, rc=0)), {tercero})
            del self.env["PI_SESSION_FILE"]


if __name__ == "__main__":
    unittest.main()
