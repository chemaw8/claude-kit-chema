#!/usr/bin/env bash
# Pruebas aisladas: HOME temporal, PATH cerrado, sin red ni sudo real.
# Uso: bash entorno/test-instalar.sh
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 - "$RAIZ" <<'PY'
import json
import os
from pathlib import Path
import pty
import select
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

RAIZ = Path(sys.argv[1])
ASISTENTE = RAIZ / "entorno/instalar.sh"
BASH = shutil.which("bash")
DISTROS = (
    ("pacman", "pacman", "-T", ("git", "curl", "ca-certificates", "python", "nodejs", "npm", "github-cli", "jq")),
    ("apt-get", "dpkg", "-s", ("git", "curl", "ca-certificates", "python3", "nodejs", "npm", "gh", "jq")),
    ("dnf", "rpm", "-q", ("git", "curl", "ca-certificates", "python3", "nodejs", "npm", "gh", "jq")),
)

# Solo estos comandos del sistema son accesibles; los que instalan o usan la red
# se sustituyen incluso si existen en la máquina que corre la prueba.
MODELO = r'''import json, os, shutil, subprocess, sys
from pathlib import Path
nombre = Path(sys.argv[0]).name
a = sys.argv[1:]
home = Path(os.environ["HOME"])
with open(os.environ["TEST_LOG"], "a") as f:
    f.write(json.dumps([nombre, a]) + "\n")
fallo = os.environ.get("TEST_FALLO", "")
if fallo == nombre:
    sys.exit(9)
def instalar(comando):
    destino = home / ".local/bin" / comando
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(os.environ["TEST_BIN"]) / "modelo", destino)
    destino.chmod(0o755)
def clonar(repo, destino, privado=False):
    destino = Path(destino)
    destino.mkdir(parents=True)
    (destino / ".git").mkdir()
    (destino / ".git/origin").write_text(repo)
    if privado:
        if fallo != "asistente-ausente":
            (destino / "asistente.sh").write_text(
                '#!/bin/bash\nprintf "%s\\n" "$$" > "$HOME/delegado-pid"\n'
                'printf "%s\\0" "$@" > "$HOME/delegado-args"\n'
                'exit "${TEST_PRIVADO_RC:-0}"\n')
    else:
        fuente = Path(os.environ["TEST_FUENTE"])
        for nombre in ("instalar.sh", "CHANGELOG.md", "nucleo", "skills", "agents",
                       "commands", "scripts", "hooks", "contexto"):
            origen = fuente / nombre
            if origen.is_dir(): shutil.copytree(origen, destino / nombre)
            else: shutil.copyfile(origen, destino / nombre)
        if fallo == "kit":
            (destino / "instalar.sh").write_text("exit 8\n")
        elif fallo == "comando-kit":
            with (destino / "instalar.sh").open("a") as f:
                f.write('\nrm -f -- "$HOME/.claude/commands/cierre.md"\n')
        elif fallo == "muletillas":
            (destino / "scripts/muletillas.sh").write_text(
                'printf "%s\\n" "$@" > "$HOME/autotest-args"\nexit 7\n')
if nombre == "sudo":
    if fallo == "sudo": sys.exit(1)     # pide contraseña y nadie puede darla
    if a == ["-n", "true"]: sys.exit(0)
    if a and a[0] == "-n": a = a[1:]
    if not a or a[0] not in ("pacman", "apt-get", "dnf"):
        sys.exit(88)
    sys.exit(subprocess.run(a, stdin=subprocess.DEVNULL).returncode)
elif nombre in ("pacman", "apt-get", "dnf", "dpkg", "rpm"):
    gestor = {"dpkg": "apt-get", "rpm": "dnf"}.get(nombre, nombre)
    registro = home / (".paquetes-" + gestor)
    instalados = set(registro.read_text().splitlines()) if registro.exists() else set()
    consulta = {"pacman": "-T", "dpkg": "-s", "rpm": "-q"}.get(nombre)
    if consulta and a[:1] == [consulta]:
        faltantes = [p for p in a[1:] if p not in instalados]
        if nombre == "dpkg" and (not faltantes or fallo == "dpkg-residual"):
            print("Status: deinstall ok config-files" if faltantes else "Status: install ok installed")
            sys.exit(0)
        if faltantes:
            print("\n".join(faltantes))
            sys.exit(127 if nombre == "pacman" else 1)
    elif nombre == "apt-get" and a == ["update"]:
        pass
    else:
        opciones = {"pacman": ["-Syu", "--needed", "--noconfirm"],
                    "apt-get": ["install", "-y"], "dnf": ["install", "-y"]}.get(nombre)
        if not opciones or a[:len(opciones)] != opciones: sys.exit(89)
        instalados.update(a[len(opciones):])
        registro.write_text("\n".join(sorted(instalados)))
elif nombre == "curl":
    destino = Path(a[a.index("-o") + 1])
    destino.write_text('cp "$TEST_BIN/modelo" "$UV_INSTALL_DIR/uv"\n'
                       'chmod +x "$UV_INSTALL_DIR/uv"\n')
    if fallo == "descarga-parcial":
        destino.write_text(': > "$HOME/descarga-ejecutada"\n')
        sys.exit(22)
elif nombre == "node":
    print(os.environ.get('TEST_NODE_LOCAL', '22.24.0') if (home / '.local/bin/node').exists() else os.environ.get('TEST_NODE', '22.19.0'))
elif nombre == "npm":
    if a == ["--version"]: print("10.0.0")
    elif a == ['i', '-g', '--prefix', str(home / '.local'), '--allow-scripts=node', 'node@22']: instalar('node')
    elif 'node@22' in a: pass          # npm 11+: termina bien y no deja el programa
    elif "@anthropic-ai/claude-code" in a: instalar("claude")
    elif a[:1] == ["rm"] and "@earendil-works/pi-coding-agent" in a:
        if fallo == "npm-rm": sys.exit(1)
        (home / ".local/bin/pi").unlink(missing_ok=True)
    elif "@earendil-works/pi-coding-agent@1.11.0" in a:
        if "--ignore-scripts" not in a: sys.exit(87)
        instalar("pi")
        (home / ".pi-instalado-1.11.0").touch()
    else: sys.exit(86)
elif nombre == "uv":
    print("uv 0.8.0")
elif nombre == "pi":
    if os.environ.get("TEST_PI_ROTO"): sys.exit(1)
    print("1.11.0" if (home / ".pi-instalado-1.11.0").exists() else os.environ.get("TEST_PI_VERSION", "1.11.0"))
elif nombre == "claude":
    if a == ["--version"]: print("2.0.0 (Claude Code)")
    elif a[:2] == ["auth", "status"]:
        bien = os.environ.get("TEST_CLAUDE_AUTH", "si") == "si" or (home / ".claude-login").exists()
        print(json.dumps({"loggedIn": bien}))
        sys.exit(0 if bien else 1)
    elif a[:2] == ["auth", "login"]: (home / ".claude-login").touch()
    else: sys.exit(85)
elif nombre == "git":
    if a[0] == "clone": clonar(a[-2], a[-1])
    elif a[0] == "-C":
        destino = Path(a[1])
        if not (destino / ".git/origin").is_file(): sys.exit(1)
        if a[2:] == ["rev-parse", "--show-toplevel"]: print(destino.resolve())
        elif a[2:] == ["remote", "get-url", "origin"]: print((destino / ".git/origin").read_text())
        elif a[2:5] == ["remote", "set-url", "origin"]: (destino / ".git/origin").write_text(a[5])
        else: sys.exit(84)
    else: sys.exit(83)
elif nombre == "gh":
    if a[:2] == ["auth", "status"]:
        print("MARCA_QUE_NO_DEBE_SALIR")
        sys.exit(0 if os.environ.get("TEST_GH_AUTH", "si") == "si" or (home / ".gh-login").exists() else 1)
    elif a[:2] == ["auth", "login"]: (home / ".gh-login").touch()
    elif a[:2] == ["repo", "clone"]:
        if os.environ.get("GH_PROMPT_DISABLED") != "1": sys.exit(80)
        clonar(a[2], a[3], True)
    else: sys.exit(82)
else:
    sys.exit(81)
'''

class Instalador(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="kit-entorno-", dir="/tmp")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "casa con espacios"
        self.home.mkdir()
        self.bin = self.base / "bin"
        self.bin.mkdir()
        for cmd in ("bash", "sh", "python3", "mkdir", "mktemp", "rm", "chmod", "cp", "mv",
                    "dirname", "basename", "grep", "cut", "head", "tail", "awk", "tr", "sort", "cat", "seq", "readlink"):
            (self.bin / cmd).symlink_to(shutil.which(cmd))
        modelo = self.bin / "modelo"
        modelo.write_text(f"#!{sys.executable}\n" + MODELO)
        modelo.chmod(0o755)
        for cmd in ("sudo", "apt-get", "dpkg", "rpm", "curl", "git", "node", "npm", "gh"):
            (self.bin / cmd).symlink_to(modelo)
        self.log = self.base / "llamadas.jsonl"
        self.env = {"HOME": str(self.home), "PATH": str(self.bin), "SHELL": "/bin/bash",
                    "LC_ALL": "C.UTF-8", "TMPDIR": str(self.base), "TEST_BIN": str(self.bin),
                    "TEST_LOG": str(self.log), "TEST_FUENTE": str(RAIZ)}

    def corre(self, *args, rc=0):
        proceso = subprocess.Popen([BASH, str(ASISTENTE), *args], env=self.env,
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, start_new_session=True, text=True)
        try:
            salida, _ = proceso.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(proceso.pid, 9)
            salida, _ = proceso.communicate()
            self.fail("El asistente no terminó en 30 segundos: " + salida)
        self.assertEqual(proceso.returncode, rc, salida)
        self.assertNotIn("MARCA_QUE_NO_DEBE_SALIR", salida)
        for linea in salida.splitlines():
            if linea.startswith("✗"):
                self.assertRegex(linea, r" \| Arreglo: \S+")
        self.salida = salida
        self.pid = proceso.pid
        return salida

    def llamadas(self, comando=None):
        filas = [json.loads(s) for s in self.log.read_text().splitlines()] if self.log.exists() else []
        return [a for n, a in filas if n == comando] if comando else filas

    def usar_gestor(self, gestor):
        for comando in ("pacman", "apt-get", "dnf"):
            (self.bin / comando).unlink(missing_ok=True)
        (self.bin / gestor).symlink_to(self.bin / "modelo")

    def test_01_falta_tty(self):
        """Sin TTY aborta antes de modificar nada y explica --si."""
        self.assertIn("--si", self.corre(rc=2))
        self.assertIn("--si", self.corre("--dry-run", rc=2))
        self.assertEqual(list(self.home.iterdir()), [])
        self.assertEqual(self.llamadas(), [])

    def test_02_argumentos(self):
        """Rechaza flags, perfiles y repos inválidos sin instalar."""
        for args in (("--desconocido",), ("--perfil",), ("--perfil", "otro"), ("--perfil", ""),
                     ("--perfil", "completo"), ("--entorno", "ejemplo/repo"), ("--con-proyectos",),
                     ("--perfil", "completo", "--entorno", "ejemplo/.."),
                     ("--perfil", "completo", "--entorno", "https://github.com/ejemplo/repo"),
                     ("--perfil", "completo", "--entorno", "../repo")):
            self.corre("--si", *args, rc=2)
        self.assertEqual(self.llamadas(), [])
        self.assertEqual(list(self.home.iterdir()), [])

    def test_03_simulacro(self):
        """El simulacro completo no ejecuta comandos ni escribe HOME."""
        salida = self.corre("--si", "--dry-run", "--perfil", "completo", "--entorno", "ejemplo/repo")
        for texto in ("sudo", "uv", "@anthropic-ai/claude-code", "claude-entorno/asistente.sh", "--dry-run"):
            self.assertIn(texto, salida)
        self.assertEqual(self.llamadas(), [])
        self.assertEqual(list(self.home.iterdir()), [])

    def test_04_deteccion(self):
        """Detecta pacman, apt y dnf; rechaza un sistema desconocido."""
        (self.bin / "apt-get").unlink()
        self.corre("--si", "--dry-run", rc=2)
        for gestor, paquete in (("pacman", "github-cli"), ("apt-get", "python3"), ("dnf", "gh")):
            (self.bin / gestor).symlink_to(self.bin / "modelo")
            salida = self.corre("--si", "--dry-run")
            self.assertIn(gestor, salida)
            self.assertIn(paquete, salida)
            (self.bin / gestor).unlink()
        self.assertEqual(self.llamadas(), [])

    def test_05_colega_repetible(self):
        """Instala el kit real, conserva contexto y no duplica PATH ni clones."""
        self.corre("--si", "--perfil", "colega")
        self.assertNotIn("✗", self.salida)
        contexto = self.home / ".claude/contexto/CONTEXTO-EMPRESA.md"
        contexto.write_text("contexto de prueba que se conserva\n")
        ajustes = (self.home / ".claude/settings.json").read_bytes()
        perfil = (self.home / ".profile").read_bytes()
        sudo = self.llamadas("sudo")
        self.assertTrue(sudo)
        self.corre("--si", "--perfil", "colega")
        self.assertEqual(self.llamadas("sudo"), sudo)
        self.assertEqual(contexto.read_text(), "contexto de prueba que se conserva\n")
        self.assertEqual(ajustes, (self.home / ".claude/settings.json").read_bytes())
        self.assertEqual(perfil, (self.home / ".profile").read_bytes())
        self.assertEqual(len([a for a in self.llamadas("git") if a[0] == "clone"]), 1)
        self.assertEqual(len(self.llamadas("curl")), 1)
        npm_i = [a for a in self.llamadas("npm") if a[0] == "i"]
        self.assertEqual(len(npm_i), 1)
        # npm >= 11 bloquea el script de instalación de Claude Code; sin este permiso queda inservible (Arch, 2026-09-30)
        self.assertIn("--allow-scripts=@anthropic-ai/claude-code", npm_i[0])
        self.assertTrue((self.home / ".claude/commands/cierre.md").is_file())
        for a in self.llamadas("sudo"):
            self.assertEqual(a[0], "-n")
            self.assertIn(a[1], ('apt-get', 'true'))
        self.assertFalse((self.home / ".local/bin/pi").exists())

    def test_06_fallas_instalacion(self):
        """Una falla de paquetes, descarga, git o kit corta la cadena; la de npm (Claude Code) deja el kit y termina en rojo."""
        for fallo in ("apt-get", "descarga-parcial", "npm", "git", "kit"):
            with self.subTest(fallo=fallo):
                self.env["TEST_FALLO"] = fallo
                try:
                    self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo", rc=1)
                    self.assertIn("✗", self.salida)
                    self.assertIn("Arreglo", self.salida)
                    self.assertFalse((self.home / "descarga-ejecutada").exists())
                    self.assertFalse((self.home / "delegado-args").exists())
                    self.assertFalse(any(a[:2] == ["repo", "clone"] for a in self.llamadas("gh")))
                    if fallo == "apt-get":
                        self.assertEqual(self.llamadas("curl"), [])
                    if fallo in ("apt-get", "descarga-parcial"):
                        self.assertEqual(self.llamadas("git"), [])
                    if fallo == "npm":
                        # Claude Code no corta el kit: el kit queda instalado y el asistente termina en rojo
                        self.assertTrue((self.home / ".claude/commands/cierre.md").is_file())
                        self.assertIn("Claude Code", self.salida)
                    self.assertEqual(list(self.base.glob("tmp.*")), [])
                finally:
                    shutil.rmtree(self.home)
                    self.home.mkdir()
                    self.log.unlink(missing_ok=True)

    def test_07_destino_ajeno(self):
        """No ejecuta ni sobrescribe una carpeta ajena al kit."""
        destino = self.home / "Trabajo/proyectos/kit-chema"
        destino.mkdir(parents=True)
        propio = destino / "instalar.sh"
        propio.write_text(': > "$HOME/no-debe-ejecutarse"\n')
        self.corre("--si", rc=1)
        self.assertIn("✗", self.salida)
        self.assertFalse((self.home / "no-debe-ejecutarse").exists())
        self.assertEqual(propio.read_text(), ': > "$HOME/no-debe-ejecutarse"\n')

    def test_08_login_pendiente(self):
        """--si no abre logins y devuelve el arreglo del login pendiente."""
        self.env["TEST_CLAUDE_AUTH"] = "no"
        self.corre("--si", rc=1)
        self.assertIn("claude auth login", self.salida)
        self.assertNotIn(["auth", "login"], self.llamadas("claude"))

    def test_09_completo(self):
        """Completo delega con exec, la carpeta fija y los mismos flags."""
        args = ("--si", "--perfil", "completo", "--entorno", "ejemplo/repo", "--con-proyectos")
        self.env["TEST_PRIVADO_RC"] = "7"
        self.corre(*args, rc=7)
        self.assertEqual(int((self.home / "delegado-pid").read_text()), self.pid)
        recibidos = (self.home / "delegado-args").read_bytes().decode().split("\0")[:-1]
        self.assertEqual(recibidos, list(args))
        self.assertTrue((self.home / "Trabajo/proyectos/claude-entorno/asistente.sh").is_file())
        self.assertTrue(any(a[:3] == ["repo", "clone", "https://github.com/ejemplo/repo.git"] for a in self.llamadas("gh")))

    def test_10_github_sin_login(self):
        """Sin autenticación de GitHub no clona ni delega el perfil completo."""
        self.env["TEST_GH_AUTH"] = "no"
        self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo", rc=1)
        self.assertIn("gh auth login", self.salida)
        self.assertFalse((self.home / "delegado-args").exists())
        self.assertFalse(any(a[:2] == ["repo", "clone"] for a in self.llamadas("gh")))
        self.assertFalse(any(a[:2] == ["auth", "login"] for a in self.llamadas("gh")))

    def test_11_privado_incompleto(self):
        """Un clon privado sin asistente no pasa como instalación correcta."""
        self.env["TEST_FALLO"] = "asistente-ausente"
        self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo", rc=1)
        self.assertIn("✗", self.salida)
        self.assertIn("Arreglo", self.salida)
        self.assertFalse((self.home / "delegado-args").exists())

    def pi_propio(self):
        """Siembra el pi que deja este asistente: ~/.local/bin/pi → su node_modules en ~/.local/lib."""
        destino = self.home / ".local/lib/node_modules/@earendil-works/pi-coding-agent/dist/cli.js"
        destino.parent.mkdir(parents=True)
        shutil.copyfile(self.bin / "modelo", destino); destino.chmod(0o755)
        (self.home / ".local/bin").mkdir(parents=True, exist_ok=True)
        (self.home / ".local/bin/pi").symlink_to(destino)

    def corre_tty(self, respuestas, *args, rc=0):
        pid, fd = pty.fork()
        if pid == 0:
            # El script entra por stdin; las respuestas solo existen en el TTY.
            orden = '"$TEST_PYTHON" -c \'import pathlib,sys; sys.stdout.write(pathlib.Path(sys.argv[1]).read_text())\' "$1" | bash -s -- "${@:2}"'
            env = dict(self.env, TEST_PYTHON=sys.executable)
            os.execve(BASH, [BASH, "-c", orden, "prueba", str(ASISTENTE), *args], env)
        salida = b""
        pendientes = [(p.encode(), (r + "\n").encode()) for p, r in respuestas]
        limite = time.monotonic() + 30
        estado = None
        recogido = False
        try:
            while time.monotonic() < limite:
                if select.select([fd], [], [], 0.1)[0]:
                    try: bloque = os.read(fd, 65536)
                    except OSError: break
                    if not bloque: break
                    salida += bloque
                    if pendientes and pendientes[0][0] in salida:
                        os.write(fd, pendientes.pop(0)[1])
                terminado, estado = os.waitpid(pid, os.WNOHANG)
                if terminado:
                    recogido = True
                    break
            else:
                os.killpg(pid, 9)
                self.fail("El asistente se bloqueó leyendo stdin o esperando una pregunta")
        finally:
            os.close(fd)
            if not recogido:
                _, estado = os.waitpid(pid, 0)
        texto = salida.decode(errors="replace")
        self.assertEqual(os.waitstatus_to_exitcode(estado), rc, texto)
        self.assertEqual(pendientes, [], texto)
        self.assertNotIn("MARCA_QUE_NO_DEBE_SALIR", texto)
        return texto

    def test_12_tty_y_pi(self):
        """Lee /dev/tty bajo una tubería e instala pi solo al aceptarlo."""
        self.corre_tty([("Perfil", "colega"), ("pi opcional", "s"), ("Continuar", "s")])
        self.assertTrue((self.home / ".local/bin/pi").is_file())
        self.assertTrue(any("--ignore-scripts" in a for a in self.llamadas("npm")))

    def test_12b_pi_presente_no_se_duplica(self):
        """Con un pi ya en el PATH (otra versión) no instala una segunda copia que lo tape."""
        (self.bin / "pi").symlink_to(self.bin / "modelo")
        self.env["TEST_PI_VERSION"] = "1.0.9"
        salida = self.corre_tty([("Perfil", "colega"), ("pi opcional", "s"), ("Continuar", "s")])
        self.assertNotIn("✗", salida)
        self.assertIn("ya presente", salida)
        self.assertFalse(any("@earendil-works/pi-coding-agent@1.11.0" in a for a in self.llamadas("npm")))
        self.assertFalse((self.home / ".local/bin/pi").exists())

    def test_12c_pi_presente_roto_falla_cerrado(self):
        """Un pi ajeno que no responde --version no se duplica, queda en rojo y el asistente falla cerrado."""
        (self.bin / "pi").symlink_to(self.bin / "modelo")
        self.env["TEST_PI_ROTO"] = "1"
        salida = self.corre_tty([("Perfil", "colega"), ("pi opcional", "s"), ("Continuar", "s")], rc=1)   # falla cerrado
        self.assertIn("no se instala otra copia", salida)
        self.assertIn("✗ | pi presente en", salida)   # no responde: no se duplica, pero tampoco queda en verde
        self.assertIn("no responde a --version", salida)
        self.assertFalse(any("@earendil-works/pi-coding-agent@1.11.0" in a for a in self.llamadas("npm")))

    def test_12d_pi_propio_viejo_se_actualiza(self):
        """El pi que este asistente dejó en ~/.local (versión vieja) sí se lleva a la versión fijada."""
        self.pi_propio()
        self.env["PATH"] = f"{self.home / '.local/bin'}:{self.bin}"
        self.env["TEST_PI_VERSION"] = "0.87.0"
        salida = self.corre_tty([("Perfil", "colega"), ("pi opcional", "s"), ("Continuar", "s")])
        self.assertTrue(any("@earendil-works/pi-coding-agent@1.11.0" in a for a in self.llamadas("npm")))
        self.assertNotIn("ya presente", salida)

    def test_12e_pi_propio_al_dia_no_se_reinstala(self):
        """Un pi propio ya en la versión fijada no se reinstala (un npm caído no tumba una máquina sana)."""
        self.pi_propio()
        self.env["PATH"] = f"{self.home / '.local/bin'}:{self.bin}"
        self.corre_tty([("Perfil", "colega"), ("pi opcional", "s"), ("Continuar", "s")])
        self.assertFalse(any("@earendil-works/pi-coding-agent@1.11.0" in a for a in self.llamadas("npm")))

    def test_12f_node_por_debajo_de_pi(self):
        """Si el reemplazo tampoco cumple el mínimo, no instala pi."""
        self.env['TEST_NODE'] = self.env['TEST_NODE_LOCAL'] = '22.18.0'
        salida = self.corre_tty([("Perfil", "colega"), ("pi opcional", "s"), ("Continuar", "s")], rc=1)
        self.assertIn("22.19.0", salida)
        self.assertFalse(any("@earendil-works/pi-coding-agent" in " ".join(a) for a in self.llamadas("npm")))

    def test_14b_completo_retira_pi_viejo_propio(self):
        """La máquina del incidente: completo con el 0.87.0 que dejó este asistente en ~/.local → se retira."""
        destino = self.home / ".local/lib/node_modules/@earendil-works/pi-coding-agent/dist/cli.js"
        destino.parent.mkdir(parents=True)
        shutil.copyfile(self.bin / "modelo", destino); destino.chmod(0o755)
        (self.home / ".local/bin").mkdir(parents=True)
        (self.home / ".local/bin/pi").symlink_to(destino)
        self.env["TEST_PI_VERSION"] = "0.87.0"
        self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo")
        self.assertIn("Se retirará el pi que este asistente dejó en ~/.local (versión 0.87.0)", self.salida)
        self.assertTrue(any(a[:1] == ["rm"] for a in self.llamadas("npm")))
        self.assertIn("✓ | Sin un pi de este asistente en ~/.local", self.salida)
        self.assertFalse((self.home / ".local/bin/pi").exists())
        self.assertFalse(any("@earendil-works/pi-coding-agent@1.11.0" in a for a in self.llamadas("npm")))

    def test_14d_completo_retira_pi_propio_aunque_este_al_dia(self):
        """En completo el pi propio sobra aunque esté en PI_VERSION: el del entorno no debe depender de esa coincidencia."""
        self.pi_propio()
        self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo")
        self.assertTrue(any(a[:1] == ["rm"] for a in self.llamadas("npm")))
        self.assertFalse((self.home / ".local/bin/pi").exists())

    def test_14e_completo_falla_cerrado_si_no_puede_retirar(self):
        """Si npm rm no quita el pi propio, no delega: el del entorno quedaría tapado."""
        self.pi_propio()
        self.env["TEST_FALLO"] = "npm-rm"
        self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo", rc=1)
        self.assertIn("No pude retirar el pi", self.salida)
        self.assertFalse((self.home / "delegado-args").exists())

    def test_14c_completo_no_toca_pi_ajeno(self):
        """Un pi en ~/.local/bin que NO es el de este asistente (no enlaza a su node_modules) no se retira."""
        ajeno = self.home / ".local/bin/pi"
        ajeno.parent.mkdir(parents=True)
        shutil.copyfile(self.bin / "modelo", ajeno); ajeno.chmod(0o755)
        self.env["TEST_PI_VERSION"] = "0.87.0"
        self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo")
        self.assertFalse(any(a[:1] == ["rm"] for a in self.llamadas("npm")))
        self.assertTrue(ajeno.exists())
        self.assertIn("hay un pi ajeno en ~/.local/bin", self.salida)          # el plan lo avisa
        self.assertIn("✗ | Sin un pi en ~/.local/bin que tape", self.salida)  # y el semáforo lo deja en rojo

    def test_12g_colega_pi_ajeno_en_local_bin_no_se_pisa(self):
        """Un pi en ~/.local/bin que no enlaza al node_modules del asistente es ajeno también en colega: no se pisa."""
        ajeno = self.home / ".local/bin/pi"
        ajeno.parent.mkdir(parents=True)
        shutil.copyfile(self.bin / "modelo", ajeno); ajeno.chmod(0o755)
        self.env["TEST_PI_VERSION"] = "1.0.9"
        salida = self.corre_tty([("Perfil", "colega"), ("pi opcional", "s"), ("Continuar", "s")])
        self.assertIn("no se instala otra copia", salida)
        # ~/.local/bin aún fuera del PATH: el plan lee ese pi por su ruta, no por el PATH (aviso del PR #100)
        self.assertIn("pi: ya hay uno (~/.local/bin/pi, versión 1.0.9)", salida)
        self.assertNotIn("ilegible", salida)
        self.assertFalse(any("@earendil-works/pi-coding-agent@1.11.0" in a for a in self.llamadas("npm")))

    def test_13_cancelacion(self):
        """Cancelar desde el TTY no deja archivos ni llama instaladores."""
        salida = self.corre_tty([("Perfil", ""), ("pi opcional", "n"), ("Continuar", "n")])
        self.assertIn("Cancelado sin cambios", salida)
        self.assertEqual(self.llamadas(), [])
        self.assertEqual(list(self.home.iterdir()), [])

    def test_14_logins_guiados(self):
        """Guía ambos logins por TTY y transmite el repo respondido."""
        self.env.update(TEST_CLAUDE_AUTH="no", TEST_GH_AUTH="no")
        salida = self.corre_tty([("Perfil", "completo"), ("Repositorio", "ejemplo/.entorno"),
                                ("Continuar", "s"),
                                ("¿Abrir el login de Claude", "s"), ("¿Abrir el login de GitHub", "s")])
        self.assertNotIn("✗", salida)
        self.assertNotIn("Instalar pi opcional", salida)  # completo: el pi lo pone el asistente privado
        self.assertIn("pi: lo instala el asistente de tu entorno", salida)
        recibidos = (self.home / "delegado-args").read_bytes().decode().split("\0")[:-1]
        self.assertEqual(recibidos, ["--perfil", "completo", "--entorno", "ejemplo/.entorno"])
        self.assertTrue((self.home / ".claude-login").is_file())
        self.assertTrue((self.home / ".gh-login").is_file())

    def test_15_repositorio_incorrecto(self):
        """Rechaza un origin distinto aunque la carpeta tenga instalador."""
        self.corre("--si")
        origen = self.home / "Trabajo/proyectos/kit-chema/.git/origin"
        origen.write_text("https://github.com/ejemplo/otro.git")
        instalador = origen.parent.parent / "instalar.sh"
        instalador.write_text(': > "$HOME/no-debe-ejecutarse"\n' + instalador.read_text())
        self.log.unlink()
        self.corre("--si", rc=1)
        self.assertIn("origin del clon no corresponde", self.salida)
        self.assertIn("respaldo=$(mktemp", self.salida)
        self.assertNotIn("núcleo:", self.salida)
        self.assertFalse((self.home / "no-debe-ejecutarse").exists())
        self.assertEqual(origen.read_text(), "https://github.com/ejemplo/otro.git")

    def test_15b_nombre_anterior(self):
        """A quien lo tenía como claude-kit-chema se le mueve la carpeta, con lo suyo adentro, y no se baja otra copia; también si ya le había cambiado la dirección."""
        self.corre("--si")
        nuevo = self.home / "Trabajo/proyectos/kit-chema"; viejo = nuevo.with_name("claude-kit-chema")
        for origen in ("https://github.com/chemaw8/claude-kit-chema.git", "git@github.com:chemaw8/claude-kit-chema.git", "https://github.com/chemaw8/kit-chema"):      # quien entra por SSH sigue entrando por SSH
            with self.subTest(origen):
                nuevo.rename(viejo); (viejo / ".git/origin").write_text(origen); (viejo / "nota-mia.txt").write_text("se conserva"); self.log.unlink()
                self.corre("--si")
                self.assertFalse(viejo.exists()); self.assertEqual((nuevo / "nota-mia.txt").read_text(), "se conserva")
                self.assertEqual((nuevo / ".git/origin").read_text().strip(), origen.replace("claude-", ""))
                self.assertEqual([a for a in self.llamadas("git") if a[0] == "clone"], [])

    def test_15c_nombre_anterior_ajeno(self):
        """Una carpeta con el nombre anterior que no es del kit no se toca, y el kit se baja a la suya."""
        self.corre("--si")
        nuevo = self.home / "Trabajo/proyectos/kit-chema"; viejo = nuevo.with_name("claude-kit-chema")
        nuevo.rename(viejo); (viejo / ".git/origin").write_text("https://github.com/ejemplo/claude-kit-chema.git"); self.log.unlink()
        self.corre("--si")
        self.assertEqual((viejo / ".git/origin").read_text(), "https://github.com/ejemplo/claude-kit-chema.git")
        self.assertTrue((nuevo / "instalar.sh").is_file()); self.assertEqual(len([a for a in self.llamadas("git") if a[0] == "clone"]), 1)

    def test_16_completo_repetible(self):
        """Reutiliza el clon privado y permite al asistente privado guiar Claude."""
        args = ("--si", "--perfil", "completo", "--entorno", "ejemplo/repo")
        self.corre(*args)
        self.env["TEST_CLAUDE_AUTH"] = "no"
        self.env['TEST_GH_AUTH'] = 'no'
        (self.bin / 'gh').unlink()
        self.corre(*args)
        self.assertIn("✗ | Login de Claude Code | Arreglo: claude auth login", self.salida)
        self.assertTrue((self.home / "delegado-args").is_file())
        self.assertEqual(len([a for a in self.llamadas("gh") if a[:2] == ["repo", "clone"]]), 1)
        self.assertEqual(int((self.home / "delegado-pid").read_text()), self.pid)

    def test_17_node_insuficiente(self):
        """Actualiza Node para el perfil completo y comprueba el nuevo ejecutable."""
        self.env['TEST_NODE'] = '20.19.2'
        self.corre('--si', '--perfil', 'completo', '--entorno', 'ejemplo/repo')
        self.assertIn('node@22', self.llamadas('npm')[0])
        self.assertEqual(len(self.llamadas('node')), 2)

    def test_18_path_otras_shells(self):
        """Persiste PATH en fish y zsh sin duplicar ni borrar contenido."""
        for shell, ruta in (("fish", ".config/fish/conf.d/kit-chema-entorno.fish"), ("zsh", ".zshrc")):
            self.env["SHELL"] = "/bin/" + shell
            archivo = self.home / ruta
            archivo.parent.mkdir(parents=True, exist_ok=True)
            archivo.write_text("# contenido propio\n")
            self.corre("--si")
            primero = archivo.read_text()
            self.corre("--si")
            self.assertEqual(archivo.read_text(), primero)
            self.assertIn("# contenido propio\n", primero)
            self.assertIn(".local/bin", primero)

    def test_19_paquetes_otras_distros(self):
        """Las instalaciones con pacman y dnf también llegan al semáforo verde."""
        (self.bin / "apt-get").unlink()
        for gestor in ("pacman", "dnf"):
            (self.bin / gestor).symlink_to(self.bin / "modelo")
            self.corre("--si")
            self.assertNotIn("✗", self.salida)
            self.assertTrue(self.llamadas(gestor))
            (self.bin / gestor).unlink()

    def test_20_sudo_ausente(self):
        """Usa herramientas disponibles sin elevar privilegios."""
        (self.bin / 'sudo').unlink()
        self.corre('--si')
        self.assertIn('instalación local', self.salida)
        self.assertFalse(self.llamadas('apt-get'))
        self.assertTrue((self.home / '.claude/commands/cierre.md').exists())

    def test_20b_sudo_con_contrasena(self):
        """--si y un sudo que pide contraseña: con todo a mano sigue sin él; si falta un programa, dice que se autorice sudo."""
        self.env['TEST_FALLO'] = 'sudo'
        self.corre('--si')
        self.assertIn('instalación local', self.salida)
        self.assertFalse(self.llamadas('apt-get'))
        shutil.rmtree(self.home); self.home.mkdir()
        (self.bin / 'curl').unlink()
        self.corre('--si', rc=1)
        self.assertIn('No quedó disponible el comando curl', self.salida)
        self.assertIn('Arreglo: sudo -v &&', self.salida)

    def test_21_comando_kit_ausente(self):
        """La comprobación final detecta un comando borrado después de instalar."""
        self.env["TEST_FALLO"] = "comando-kit"
        self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo", rc=1)
        self.assertIn("Falta un comando del kit.", self.salida)
        self.assertIn("✗ | Comandos del kit instalados | Arreglo:", self.salida)
        self.assertFalse((self.home / ".claude/commands/cierre.md").exists())
        self.assertFalse((self.home / "delegado-args").exists())

    def test_22_autotest_fallido(self):
        """Un autotest fallido se reporta y evita delegar al perfil completo."""
        self.env["TEST_FALLO"] = "muletillas"
        self.corre("--si", "--perfil", "completo", "--entorno", "ejemplo/repo", rc=1)
        self.assertEqual((self.home / "autotest-args").read_text(), "autotest\n")
        self.assertIn("Falló muletillas.sh autotest.", self.salida)
        self.assertIn("✗ | muletillas.sh autotest | Arreglo:", self.salida)
        self.assertFalse((self.home / "delegado-args").exists())

    def test_23_paquetes_instalados(self):
        """--si consulta las tres distros y sigue sin necesitar sudo si ya están."""
        (self.bin / "sudo").unlink()
        for gestor, consulta, opcion, paquetes in DISTROS:
            with self.subTest(gestor=gestor):
                self.usar_gestor(gestor)
                (self.home / (".paquetes-" + gestor)).write_text("\n".join(paquetes))
                self.log.unlink(missing_ok=True)
                self.corre("--si")
                self.assertNotIn("✗", self.salida)
                esperadas = ([[opcion, p] for p in paquetes] if consulta == "dpkg"
                             else [[opcion, *paquetes]])
                self.assertEqual(self.llamadas(consulta), esperadas)
                self.assertEqual(self.llamadas("sudo"), [])
                self.assertEqual(self.llamadas(gestor), esperadas if gestor == consulta else [])

    def test_24_paquetes_parciales(self):
        """Si falta un solo paquete, consulta e instala con sudo -n en cada distro."""
        for gestor, consulta, opcion, paquetes in DISTROS:
            with self.subTest(gestor=gestor):
                self.usar_gestor(gestor)
                (self.home / (".paquetes-" + gestor)).write_text("\n".join(paquetes[:-1]))
                self.log.unlink(missing_ok=True)
                self.corre("--si")
                self.assertNotIn("✗", self.salida)
                esperadas = ([[opcion, p] for p in paquetes] if consulta == "dpkg"
                             else [[opcion, *paquetes]])
                self.assertEqual([a for a in self.llamadas(consulta) if a[0] == opcion], esperadas)
                self.assertTrue(self.llamadas("sudo"))
                for a in self.llamadas("sudo"):
                    self.assertIn(a[:2], (['-n', 'true'], ['-n', gestor]))

    def test_25_dpkg_residual(self):
        """dpkg -s con rc=0 y solo configuración residual no cuenta como instalado."""
        self.env["TEST_FALLO"] = "dpkg-residual"
        self.corre("--si")
        self.assertNotIn("✗", self.salida)
        self.assertTrue(self.llamadas("dpkg"))
        self.assertEqual(self.llamadas("sudo")[-2], ["-n", "apt-get", "update"])
        self.assertIn("install", self.llamadas("sudo")[-1])

suite = unittest.defaultTestLoader.loadTestsFromTestCase(Instalador)
resultado = unittest.TextTestRunner(verbosity=2).run(suite)
print("Pruebas entorno: todo en verde" if resultado.wasSuccessful() else "Pruebas entorno: hay fallas")
sys.exit(0 if resultado.wasSuccessful() else 1)
PY
