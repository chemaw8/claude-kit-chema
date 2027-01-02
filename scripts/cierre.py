#!/usr/bin/env python3
"""cierre.py — la parte de /cierre que no puede depender de que alguien se acuerde (specs/002-cierre-comprobado).

  estado                          qué está en el servidor, qué está solo respaldado y qué vive solo en este disco
  respaldar                       sube lo que falte a refs/respaldo/<máquina>/<rama>, sin tocar ninguna rama
  terminar PROYECTO --borrador F  rota CONTINUAR.md, guarda papeleo y notas, respalda, sube y dice qué quedó dónde
  entregas                        cuántas de las últimas entregas salieron bien a la primera y qué hizo repetir las demás
  salir --sesion F                para el arnés, al terminar una sesión: respalda, y avisa en el escritorio si algo que se podía no quedó a salvo

Nada sale de la máquina hasta que la persona lo autoriza una vez: git config --global kit-chema.subir true. Sin eso, dice qué falta por subir.
Opciones: --sesion F (registro .jsonl de pi o Claude Code; por omisión, el de la sesión que llama) · --repo R (repetible) · --json
En `terminar`, a su rama van el proyecto, el vault si hubo nota y cada --repo; lo demás que tocó la sesión solo se respalda.
          terminar: --nota N (repetible, relativa al vault) · --esperar (no deja la revisión en segundo plano) · --borrador - (entrada)
Salida: 0 = todo a salvo · 1 = algo vive solo aquí o pide atención · 2 = uso o condición previa · 3 = no se pudo comprobar con el servidor

Tres cosas distintas que antes iban juntas: a salvo (respaldo, segundos), revisado (la compuerta de siempre, sin esperar) y
contado (lo que escribe el modelo). No copia reglas de nadie: si algo parece clave lo dice hooks/anti-secretos.sh, y si un
push a una rama con compuerta puede pasar lo dice hooks/sello-push.sh. No integra, no fuerza y no crea ramas: ante la duda, lo dice.
"""
import argparse, concurrent.futures, datetime, fcntl, functools, glob, json, os, re, select, shlex, shutil, signal, socket, subprocess, sys, tempfile, threading, time

AQUI = os.path.dirname(os.path.realpath(__file__))
HOOKS = os.path.join(os.path.dirname(AQUI), "hooks")
ROTAR = os.path.join(AQUI, "rotar-continuar.sh")
SELLO = os.path.join(AQUI, "sello-push.sh")
PAPELEO = ("CONTINUAR.md", "CLAUDE.md", "AGENTS.md", "DECISIONES.md", "docs/bitacora.md")
ESTADO_LOCAL = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "kit-chema")
RETIRADO = "trae commits que el servidor tuvo y ya no tiene (¿una purga, un rebase?): si pueden volver, sube tú esa rama (git push); si no, quítalos del historial"
ARCHIVADO = "está archivado en GitHub y ya no acepta cambios: desarchívalo o muévelo"
DUDA = "no pude comprobar"
PESADO = "trae un archivo de más de 100 MB y GitHub no lo acepta: quítalo del historial o usa LFS"
# De las variables GIT_* de quien llama solo pasa lo que identifica o conecta: GIT_DIR cambiaría de repo y GIT_EXTERNAL_DIFF dejaría ciego al buscador de claves.
HEREDA = ("GIT_AUTHOR_", "GIT_COMMITTER_", "GIT_CONFIG", "GIT_SSH", "GIT_HTTP", "GIT_SSL", "GIT_PROXY", "GIT_EXEC_PATH", "GIT_TRACE")
# Consultar no toca el índice; se mira lo que de verdad se sube y no lo que `git replace` enseña; y nadie pregunta contraseñas: no hay quien conteste.
ENTORNO = {"GIT_OPTIONAL_LOCKS": "0", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0", "SSH_ASKPASS_REQUIRE": "force", "SSH_ASKPASS": shutil.which("false") or "/bin/false"}


class Alto(RuntimeError):
    """Condición previa que no se cumple: se explica y se sale con 2."""


def entorno(extra=None):
    return {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k.startswith(HEREDA)}, **ENTORNO, **(extra or {})}


def esperar_a(p, plazo):
    """p.wait(plazo) pregunta cada 50 ms y aquí corren cientos de órdenes cortas: donde se puede (Linux), que avise el sistema."""
    try: fd = os.pidfd_open(p.pid)
    except (AttributeError, OSError): return p.wait(plazo)
    try:
        ojo = select.poll(); ojo.register(fd, select.POLLIN)
        if not ojo.poll(plazo * 1000): raise subprocess.TimeoutExpired(p.args, plazo)
    finally: os.close(fd)
    p.wait()


def correr(args, cwd=None, entrada=None, plazo=180, env=None):
    """Va por archivos y espera al PROCESO, no a que se cierren sus tuberías: un gancho que deja algo corriendo las hereda, y el cierre se quedaba ahí."""
    with tempfile.TemporaryFile() as dentro, tempfile.TemporaryFile() as fuera, tempfile.TemporaryFile() as mal:
        if entrada is not None: dentro.write(entrada.encode("utf-8", "surrogateescape")); dentro.seek(0)
        try: p = subprocess.Popen(args, cwd=cwd, stdin=subprocess.DEVNULL if entrada is None else dentro, stdout=fuera, stderr=mal, env=entorno(env))
        except OSError as e: return subprocess.CompletedProcess(args, 127, "", str(e))
        try: esperar_a(p, plazo)
        except subprocess.TimeoutExpired:
            p.terminate()                                          # por las buenas primero: así git quita sus candados
            try: p.wait(10)
            except subprocess.TimeoutExpired: p.kill(); p.wait()
            return subprocess.CompletedProcess(args, 124, "", f"{args[0]} no contestó en {plazo} s")
        fuera.seek(0); mal.seek(0)
        return subprocess.CompletedProcess(args, p.returncode, *(f.read().decode("utf-8", "surrogateescape") for f in (fuera, mal)))


def en_git(ruta, *a, **k):
    """git con las rutas al pie de la letra: «[x].md» es ese archivo, no un patrón (check-ignore no admite la opción)."""
    return correr(["git", "-c", "log.showSignature=false", *([] if "check-ignore" in a else ["--literal-pathspecs"]), "-C", ruta, *a], **k)


def git(ruta, *a, **k):
    """Salida de git, o None si falló."""
    p = en_git(ruta, *a, **k)
    return p.stdout.rstrip("\n") if p.returncode == 0 else None


def renglones(s): return [l for l in (s or "").split("\n") if l]     # splitlines() también parte en U+2028, que cabe en el nombre de una rama


def sin_credencial(t): return re.sub(r"://[^@/\s]*@", "://", t)      # una dirección puede traer usuario y token


def identidad(u):
    """Qué repositorio es, sin su contraseña. En https el usuario solo dice con qué cuenta se entra; en ssh, de quién es la carpeta: ana@servidor y luis@servidor no son el mismo."""
    return sin_credencial(u) if re.match(r"https?://", u, re.I) else re.sub(r"(://[^:@/\s]*):[^@/\s]*@", r"\1@", u)


def que_dijo(p):
    """El renglón que explica una falla: lo que contestó el servidor, si contestó; si no, el primero que diga qué pasó; si no, el último."""
    l = [x.strip() for x in renglones(p.stderr or p.stdout) if x.strip()]
    remoto = [x.removeprefix("remote:").strip() for x in l if re.match(r"remote:.*(error|reject|denied|exceed|limit|protect)", x, re.I)]
    claro = [x for x in l if re.match(r"(fatal|error|ssh): ", x)]
    return sin_credencial((remoto or claro or l[-1:] or [f"código {p.returncode}"])[0])[:200]


# ── qué repos tocó la sesión ──────────────────────────────────────────────
CLAVES_RUTA = {"path", "file_path", "notebook_path", "cwd", "ruta", "archivo", "carpeta"}
RUTA_SUELTA = re.compile(r"(?:~|\$HOME|\$\{HOME\})?/[^\s\"'`;|&<>(){}\\,]+")


def expandir(p):
    return re.sub(r"^(~|\$HOME|\$\{HOME\})(?=/|$)", os.path.expanduser("~"), p)


def rutas_de_texto(texto, cwd):
    """Rutas que nombra un comando o un código. Sigue los `cd` y los `-C`, que es donde van las relativas."""
    try: trozos = shlex.split(texto, comments=False)
    except ValueError: trozos = texto.split()
    base = cwd
    for previo, t in zip([""] + trozos, trozos):
        if previo in ("cd", "pushd", "-C"):
            destino = os.path.normpath(os.path.join(base, expandir(t.rstrip(";"))))
            if previo != "-C": base = destino
            yield destino
        elif "/" in t:
            for parte in re.split(r"[=:]", t): yield os.path.join(base, expandir(parte))
    yield from (expandir(m) for m in RUTA_SUELTA.findall(texto))


def rutas_de_sesion(archivo):
    cwd = os.path.expanduser("~")
    with open(archivo, encoding="utf-8", errors="replace") as f:
        for linea in f:
            if '"cwd"' not in linea and '"toolCall"' not in linea and '"tool_use"' not in linea: continue
            try: d = json.loads(linea)
            except ValueError: continue                            # una línea rota no invalida las demás
            if not isinstance(d, dict): continue
            if isinstance(d.get("cwd"), str): cwd = d["cwd"]
            m = d.get("message")
            for c in (m.get("content") if isinstance(m, dict) else None) or []:
                if not (isinstance(c, dict) and c.get("type") in ("toolCall", "tool_use")): continue
                yield cwd                                          # «git commit -am x» no nombra ninguna ruta: la carpeta es la de la sesión
                pila = [("", c.get("arguments") or c.get("input") or {})]
                while pila:
                    clave, v = pila.pop()
                    if isinstance(v, dict): pila.extend(v.items())
                    elif isinstance(v, list): pila.extend((clave, x) for x in v)
                    elif isinstance(v, str):
                        if clave in CLAVES_RUTA: yield os.path.join(cwd, expandir(v))
                        else: yield from rutas_de_texto(v, cwd)


def copia_de(ruta, vistas={}):
    """Raíz de la copia de trabajo que contiene la ruta, o None. Una ruta inventada no arrastra al repo de más arriba."""
    ruta = os.path.normpath(ruta)
    if "\0" in ruta or not (os.path.exists(ruta) or os.path.isdir(os.path.dirname(ruta))): return None
    d = ruta if os.path.isdir(ruta) else os.path.dirname(ruta)
    if d not in vistas:
        es_repo = lambda x: os.path.isfile(os.path.join(x, ".git")) or os.path.exists(os.path.join(x, ".git", "HEAD"))   # una carpeta .git vacía no es un repo
        a = d
        while not es_repo(a) and a != os.path.dirname(a): a = os.path.dirname(a)
        # Si git no puede leerlo se devuelve igual: sale como «sin comprobar» en su fila, sin detener a los demás.
        vistas[d] = (git(a, "rev-parse", "--show-toplevel") or a) if es_repo(a) else None
    return vistas[d]


def sesion_actual():
    """El registro de la sesión que llama, o None. No se adivina: con dos sesiones abiertas, el más reciente puede ser el de la otra."""
    if os.environ.get("PI_SESSION_FILE"): return os.environ["PI_SESSION_FILE"]
    ident, base = os.environ.get("CLAUDE_CODE_SESSION_ID"), os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    return next(iter(glob.glob(os.path.join(glob.escape(base), "projects", "*", glob.escape(ident) + ".jsonl"))), None) if ident else None


def elegir_copias(args, extra=()):
    """(copias, las que pueden ir a su rama). A su rama va solo lo que se nombra: el proyecto, el vault y cada --repo. Lo demás que tocó la sesión
    se respalda y se dice: adivinar en cuáles trabajó publicaba lo que otra sesión había dejado a medias."""
    nombradas = []
    for r in [os.path.abspath(os.path.expanduser(r)) for r in [*extra, *args.repo]]:
        c = copia_de(r)
        if c is None and r not in extra: raise Alto(f"{r} no está dentro de un repositorio git")
        if c: nombradas.append(c)
    copias = list(nombradas)
    if args.sesion and not os.path.isfile(args.sesion): raise Alto(f"no existe el registro de sesión {args.sesion}")
    sesion = args.sesion or (None if args.repo and not extra else sesion_actual())
    if sesion and os.path.isfile(sesion): copias += [c for c in map(copia_de, dict.fromkeys(rutas_de_sesion(sesion))) if c]
    elif extra or not args.repo:
        print("aviso: no encontré el registro de esta sesión: solo miro lo que me digas (--repo por cada repositorio que tocó)", file=sys.stderr)
        if not extra:
            c = copia_de(os.getcwd())
            if c is None: raise Alto("aquí no hay un repositorio git; usa --repo o --sesion")
            copias.append(c)
    return list(dict.fromkeys(copias)), set(nombradas)


# ── a quién se le pregunta ────────────────────────────────────────────────
@functools.lru_cache(None)
def gh(ruta):
    p = correr(["gh", "api", ruta], plazo=30)
    try: return json.loads(p.stdout) if p.returncode == 0 else None
    except ValueError: return None


@functools.lru_cache(None)
def anfitrion(alias, ssh):
    """A qué servidor lleva un alias de ssh, preguntándole al mismo ssh que usaría git en ese repo (sin tocar la red)."""
    m = re.search(r"^hostname (\S+)$", correr(["sh", "-c", f'{ssh or "ssh"} -G "$1"', "sh", alias], plazo=5).stdout or "", re.M)
    return m[1] if m else alias


def de_github(url, ssh=""):
    """dueño/repo si la dirección es de GitHub, también por un alias de ssh; None si no."""
    m = re.match(r"(?:https?://(?:[^@/]*@)?([^/:]+)(?::443)?/|ssh://(?:[^@/]*@)?([^/:]+)(?::(?:22|443))?/|(?:[^@/:]*@)?([^/:@]+):(?!//))/*([^/]+/[^/]+?)(?:\.git)?/?$", url.strip())
    if not m: return None                                          # con otro puerto es otro servidor, aunque el nombre coincida
    return m[4].lower() if re.fullmatch(r"(?:www\.|ssh\.)?github\.com\.?", m[1] or anfitrion(m[2] or m[3], ssh), re.I) else None


def juzgar(hook, comando, cwd, env=None):
    """Pregunta a un hook del kit como si el comando lo fuera a correr el agente. (código, mensaje)."""
    ruta = os.path.join(HOOKS, hook)
    if not os.path.isfile(ruta): return 127, f"no encuentro {hook}"
    p = correr(["bash", ruta], cwd=cwd, env=env, entrada=json.dumps({"tool_name": "Bash", "cwd": cwd, "tool_input": {"command": comando, "run_in_background": True}}))
    return p.returncode, (p.stderr or "").strip()


# ── claves ────────────────────────────────────────────────────────────────
# Lo que se revisa va por trozos: git da por binario, y no enseña, un archivo de más de 512 MB. Más de TOPE no sube sin que alguien lo mire.
TOPE, TROZO, PASO = 1_000_000_000, 50_000_000, 8_000_000
PLAZO, ESPERA = 600, 900                                           # segundos para leer los objetos de un repo, y para esperar a otro cierre
PARAR = threading.Event()                                          # llegó una señal: quien espera un candado deja de esperar


def _claves(escribir):
    """Pone en un repo vacío lo que `escribir(linea)` mande y le pregunta a anti-secretos. Su código (0 limpio, 2 hay algo) o una razón, si no se pudo."""
    with tempfile.TemporaryDirectory(prefix="cierre-sec-") as t:
        # Nada de la configuración de la persona: un `color.ui=always` o un «* -diff» en sus atributos dejarían ciego al hook.
        casa = os.path.join(t, ".git", "casa")
        env = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_COUNT": "0", "GIT_CONFIG_PARAMETERS": "", "GIT_ATTR_NOSYSTEM": "1", "HOME": casa, "XDG_CONFIG_HOME": casa}
        escrito, trozos = 0, []

        def linea(l):
            nonlocal escrito
            escrito += len(l)
            if escrito > TOPE: return False
            for i in range(0, len(l), PASO):                       # con traslape: una clave no se escapa por caer en el corte
                if not trozos or trozos[-1].tell() > TROZO: trozos.append(open(os.path.join(t, f"lineas-{len(trozos)}"), "wb"))
                x = l[i:i + PASO + 400]
                # Un NUL vuelve binario el archivo entero para grep: se parte ahí y, por si es UTF-16, también se prueba sin ellos.
                trozos[-1].write(x.replace(b"\0", b"\n") + b"\n" + (x.replace(b"\0", b"") + b"\n" if b"\0" in x else b""))
            return True
        try: escribir(linea)
        finally:
            for f in trozos: f.close()
        if escrito > TOPE: return "son demasiados datos para buscar claves: súbelo a mano"
        if not trozos: return 0
        pasos = (["git", "init", "-q", t], ["git", "-C", t, "-c", "core.compression=0", "add", *(os.path.basename(f.name) for f in trozos)])
        if any(correr(c, env=env).returncode for c in pasos): return "no pude preparar la búsqueda de claves"
        return juzgar("anti-secretos.sh", f"git -C {shlex.quote(t)} commit -m x", t, env)[0]


@functools.lru_cache(None)
def _detector_sirve():
    """Dos llaves de mentira tienen que saltar, una de ellas pegada a un byte que no es UTF-8. Si no, algo dejó ciego al hook, y no se confía en su «limpio»."""
    return all(_claves(lambda linea, x=x: linea(x)) == 2 for x in (b"ghp_" + b"0" * 36, b"\x93sk-" + b"a1" * 12))


def buscar_claves(escribir):
    """Razón para no subir, o None. Ante la duda, razón."""
    if not _detector_sirve(): return "el buscador de claves no funciona aquí (falta anti-secretos.sh, o algo lo deja ciego)"
    r = _claves(escribir)
    return None if r == 0 else "parece traer una clave o contraseña: revísalo antes de subir" if r == 2 else r if isinstance(r, str) else "no pude buscar claves"


def secretos(dep, puntas, nombres=()):
    """Razón para no subir esos commits, o None. Mira cada objeto que viajaría, completo y tal como viaja (commits, nombres y contenido), no el parche
    que git decida mostrar: un NUL, un «-diff» en .gitattributes o una fusión escondían la clave. Lo comprimido o cifrado no se ve: es su límite."""
    try:
        if not dep.fuera(puntas): return None
        objetos = dep.objetos(puntas)

        def volcar(ya_publicado):
            def escribir(linea):
                for n in nombres: linea(n.encode("utf-8", "surrogateescape"))
                for l in dep.contenido([h for h, _ in objetos]):
                    if l not in ya_publicado and not linea(l): return
            return escribir
        razon = buscar_claves(volcar(frozenset()))
        # Código normal ya publicado puede parecer una clave (leer un token de localStorage) y no puede bloquear cada cambio de su archivo: se vuelve a mirar
        # sin los renglones que el servidor ya tiene ahí.
        return razon and buscar_claves(volcar(dep.publicado({r for _, r in objetos if r})))
    except RuntimeError as e: return str(e)


# ── un repositorio y su servidor ──────────────────────────────────────────
def maquina():
    nombre = os.environ.get("KIT_MAQUINA", "")
    if not nombre:
        try:
            with open(os.path.expanduser("~/.claude/kit-chema/maquina"), encoding="utf-8") as f: nombre = f.readline()
        except OSError: nombre = socket.gethostname().split(".")[0]
    return re.sub(r"[^A-Za-z0-9_-]", "-", nombre.strip()) or "maquina"


class candado:
    """Dos cierres a la vez sobre el mismo repo van en fila. No se toma durante la revisión, que dura minutos."""
    mios = set()                                                   # ya tomados por este proceso: cerrar el propio vault pide dos veces el mismo
    def __init__(self, comun, nombre="cierre"): self.ruta, self.f = os.path.join(comun, "kit-chema", f"{nombre}.lock"), None
    def __enter__(self):
        if self.ruta in self.mios: return
        os.makedirs(os.path.dirname(self.ruta), exist_ok=True)
        f, limite = open(self.ruta, "w"), time.monotonic() + ESPERA
        while True:
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); break
            except OSError:
                if PARAR.wait(0.2) or time.monotonic() > limite: f.close(); raise Alto("otro cierre tiene tomado este repositorio y no lo suelta") from None
        self.f = f; self.mios.add(self.ruta)
    def __exit__(self, *_):
        if self.f: self.mios.discard(self.ruta); self.f.close()


class Deposito:
    """Lo que comparten las copias de trabajo de un repo: ramas, servidor y respaldos."""

    def __init__(self, ruta):
        self.ruta = ruta
        self.comun = git(ruta, "rev-parse", "--path-format=absolute", "--git-common-dir") or ""
        if not self.comun: raise RuntimeError("git no puede leer este repositorio")
        remotos = renglones(git(ruta, "remote"))
        self.remoto = "origin" if "origin" in remotos else (remotos[0] if remotos else None)
        self.prefijo = f"refs/respaldo/{maquina()}/"
        self.refs, self.fallo = None, None
        self.motivo, self.motivos = None, {}                       # por qué no se respaldó: el repo entero, o solo una rama
        self._tmp, self._cabezas = None, (None, set(), set())
        self.compuerta = any(self.marcas("kit-chema.gate"))

    def config(self, clave):
        return git(self.ruta, "config", "--get", clave) or ""

    def marcas(self, clave, ilegible=True):
        """Esa bandera en cada copia de trabajo: con extensions.worktreeConfig puede vivir en una sola. La que se borró a mano no opina."""
        rutas = [r for r, _ in self.copias() if os.path.isdir(r)] if self.bandera("extensions.worktreeConfig") else []
        return [self.bandera(clave, ilegible, r) for r in rutas or [self.ruta]]

    def bandera(self, clave, ilegible=True, ruta=None):
        """Sí/no como lo entiende git (yes, on, 1); None si no está. Un valor que git no entiende cuenta como `ilegible`: del lado que protege."""
        p = correr(["git", "-C", ruta or self.ruta, "config", "--type=bool", "--get", clave])
        return None if p.returncode == 1 else p.stdout.strip() == "true" if p.returncode == 0 else ilegible

    def preguntar(self):
        """Refs del servidor AHORA. La copia local (refs/remotes) no sirve de prueba: puede tener meses."""
        if not self.remoto: self.refs = {}; return
        p = correr(["git", "-C", self.ruta, "ls-remote", self.remoto], plazo=60)
        if p.returncode != 0: self.refs, self.fallo = None, f"el servidor no contestó ({que_dijo(p)})"; return
        self.refs, self.fallo = {r: h for h, r in (l.split("\t", 1) for l in renglones(p.stdout) if "\t" in l)}, None

    def empujar(self, *refs, opciones=()):
        """Un push que lleva SOLO esas refs: ni etiquetas ni submódulos, aunque la configuración de la persona lo pida. Nunca fuerza."""
        if refs and all(r.rpartition(":")[2].startswith("refs/respaldo/") for r in refs) and not self._lfs:   # un respaldo no es el push que su pre-push
            opciones = ["--no-verify", *opciones]                                                           # vigila: ahí corren suites y formateadores
        return correr(["git", "-C", self.ruta, "push", "-q", "--no-follow-tags", "--recurse-submodules=no", *opciones, self.remoto, *refs], plazo=600)

    @functools.cached_property
    def _lfs(self):
        """El gancho pre-push de LFS sube los archivos grandes: sin él, el servidor rechaza el respaldo o se queda solo con los apuntadores.
        Cuenta como LFS si HEAD lo pide en cualquier carpeta, o si aquí hay archivos suyos guardados, sean de la rama que sean."""
        guardados = os.path.join(self.comun, "lfs", "objects")
        return bool(os.path.isdir(guardados) and os.listdir(guardados)
                    or git(self.ruta, "config", "--get-regexp", r"^filter\.lfs\.") and correr(["git", "-C", self.ruta, "grep", "-qE", "filter=lfs", "HEAD", "--", "*.gitattributes"]).returncode == 0)   # aquí sí es un patrón

    # Las ramas del servidor pueden traer commits que esta máquina no conoce. Se bajan a un almacén temporal, que se
    # suma al del repo solo durante la consulta: `estado` no puede escribir nada en el repo.
    def _almacen(self):
        if self._tmp is None: self._tmp = tempfile.TemporaryDirectory(prefix="cierre-")
        return {"GIT_OBJECT_DIRECTORY": self._tmp.name, "GIT_ALTERNATE_OBJECT_DIRECTORIES": os.path.join(self.comun, "objects")}

    def conocidos(self, hashes):
        """Los que esta máquina tiene (o ya bajó al almacén temporal)."""
        if not hashes: return set()
        return {l.split()[0] for l in renglones(git(self.ruta, "cat-file", "--batch-check", entrada="\n".join(hashes) + "\n", env=self._almacen())) if not l.endswith(" missing")}

    def fuera(self, puntas):
        """Commits alcanzables desde `puntas` que no están en ninguna rama del servidor (del más nuevo al más viejo)."""
        if not puntas: return []
        if self._cabezas[0] is not self.refs:
            todas = {h for r, h in (self.refs or {}).items() if r.startswith("refs/heads/")}
            self._cabezas = (self.refs, self.conocidos(sorted(todas)), todas)
        _, vistas, todas = self._cabezas
        s = self._lista(puntas, "--topo-order")
        # Lo que el servidor tiene y esta máquina no conoce solo se baja si hace falta para decidir: primero las ramas donde,
        # según la copia local, ese commit ya estaba; las demás, solo si sigue sin aparecer.
        for buscar in (self._pistas, lambda _: todas):
            nuevas = (buscar(set(puntas) & set(s)) & todas) - vistas if s else set()
            if not nuevas: continue
            p = correr(["git", "-C", self.ruta, "fetch", "-q", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head", "--no-auto-maintenance",
                        "--refmap=", self.remoto, *sorted(nuevas)], env=self._almacen())
            if p.returncode != 0: raise RuntimeError(f"no pude leer las ramas del servidor ({que_dijo(p)})")
            vistas |= nuevas
            s = self._lista(puntas, "--topo-order")
        return s

    def _pistas(self, puntas):
        base = f"refs/remotes/{self.remoto}/"
        s = git(self.ruta, "for-each-ref", "--format=%(refname)", *(x for h in puntas for x in ("--contains", h)), base) if puntas else ""
        return {(self.refs or {}).get("refs/heads/" + r.removeprefix(base), "") for r in renglones(s)}

    def _lista(self, puntas, modo):
        s = git(self.ruta, "rev-list", modo, "--stdin", entrada="\n".join([*puntas, *("^" + h for h in sorted(self._cabezas[1]))]) + "\n", env=self._almacen(), plazo=600)
        if s is None: raise RuntimeError("git no pudo comparar el historial con el servidor")
        return renglones(s)

    def objetos(self, puntas):
        """[(hash, ruta)] de todo lo que un push de esas puntas mandaría y el servidor no tiene en sus ramas."""
        return [l.partition(" ")[::2] for l in self._lista(puntas, "--objects")]

    def contenido(self, hashes):
        """Los renglones de esos objetos, en bytes y tal como están guardados."""
        with tempfile.TemporaryFile() as entrada:
            entrada.write(("\n".join(hashes) + "\n").encode()); entrada.seek(0)
            with subprocess.Popen(["git", "-C", self.ruta, "cat-file", "--batch"], stdin=entrada, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=entorno(self._almacen())) as p:
                alarma = threading.Timer(PLAZO, p.kill); alarma.daemon = True; alarma.start()   # un disco que no contesta no detiene a los demás repos
                try:
                    for l in p.stdout or (): yield l.rstrip(b"\n")
                    if p.wait() != 0: raise RuntimeError("no pude leer los commits para buscar claves")
                finally:
                    alarma.cancel()
                    if p.poll() is None: p.kill()

    def publicado(self, rutas):
        """Renglones que las ramas del servidor ya tienen en esos mismos archivos: volver a mandarlos no enseña nada nuevo."""
        hashes = set()
        for cabeza in self._cabezas[1]:
            for e in (git(self.ruta, "ls-tree", "-r", "-z", cabeza, env=self._almacen()) or "").split("\0"):
                meta, _, ruta = e.partition("\t")
                if ruta in rutas: hashes.add(meta.split()[2])
        return frozenset(self.contenido(sorted(hashes))) if hashes else frozenset()

    @functools.cached_property
    def principal(self):
        de_git = (git(self.ruta, "symbolic-ref", "-q", f"refs/remotes/{self.remoto}/HEAD") or "").removeprefix(f"refs/remotes/{self.remoto}/")
        return (self._github or {}).get("default_branch") or de_git or ("master" if "refs/heads/master" in (self.refs or {}) and "refs/heads/main" not in (self.refs or {}) else "main")

    def retirados(self, fuera, *ramas):
        """Commits que el servidor tuvo en la rama principal (o en `ramas`) y ya no tiene: alguien los quitó, y no se devuelven solos.
        Se sabe por lo último que esta máquina vio de esa rama y por su registro. En las demás ramas reescribir es lo normal: ahí no se detiene el respaldo."""
        vistos = set()
        for rama in {self.principal, *ramas}:
            if f"refs/heads/{rama}" not in (self.refs or {}): continue   # si la rama entera ya no existe allá, nadie quitó un commit: se respalda
            ref = f"refs/remotes/{self.remoto}/{rama}"
            vistos.add(git(self.ruta, "rev-parse", "-q", "--verify", ref) or "")
            try:
                with open(os.path.join(self.comun, "logs", *ref.split("/")), encoding="utf-8", errors="replace") as f:
                    for l in f: vistos.update(l.split(" ", 2)[:2])     # antes y después de cada movimiento
            except OSError: vistos.update(renglones(git(self.ruta, "reflog", "show", "--format=%H", ref)))
        vistos = self.conocidos(sorted(h for h in vistos if h.strip("0")))
        # Lo que se quitó no son solo las puntas vistas, también lo que venía debajo: de tres commits subidos juntos, del segundo no hay registro.
        return set(self._lista(sorted(vistos), "--topo-order")) & set(fuera) if vistos else set()

    def pesados(self, puntas):
        """¿Viaja algún archivo de más de 100 MB? GitHub lo rechaza, pero después de recibirlo: sin mirar antes, se mandaba completo en cada cierre."""
        s = git(self.ruta, "cat-file", "--batch-check=%(objecttype) %(objectsize)", entrada="\n".join(h for h, _ in self.objetos(puntas)) + "\n", env=self._almacen(), plazo=600)
        return any(int(t) > 100_000_000 for tipo, t in (l.split() for l in renglones(s)) if tipo == "blob")

    def copias(self):
        """[(ruta, HEAD si está suelto)] de cada copia de trabajo."""
        r = []
        for bloque in (git(self.ruta, "worktree", "list", "--porcelain") or "").split("\n\n"):
            ruta, h = (re.search(p, bloque, re.M) for p in (r"^worktree (.+)$", r"^HEAD ([0-9a-f]+)$"))
            if ruta: r.append((ruta[1], h[1] if h and "\ndetached" in bloque and set(h[1]) != {"0"} else None))
        return r

    def puntas(self):
        """{nombre: sha} de cada rama local, más los HEAD sueltos de las copias de trabajo."""
        p = {n: h for h, n in (l.split(" ", 1) for l in renglones(git(self.ruta, "for-each-ref", "--format=%(objectname) %(refname:lstrip=2)", "refs/heads")))}
        for _, h in self.copias():
            if h and h not in p.values(): p[f"suelto-{h[:7]}"] = h
        return p

    def respaldados(self, todos=True):
        base = "refs/respaldo/" if todos else self.prefijo
        return {r: h for r, h in (self.refs or {}).items() if r.startswith(base)}

    # ── permisos: None si se puede; si no, la razón. Ante la duda, no ──
    @functools.cached_property
    def _donde(self):
        """(dueño/repo de GitHub o None, ¿se desvía?). Git admite varios pushurl y reescribe direcciones (insteadOf, pushInsteadOf): se le
        pregunta por las que usaría de verdad, y todas tienen que ser el mismo lugar que se consulta."""
        consulta, ssh = (git(self.ruta, "remote", "get-url", self.remoto) or "").strip(), os.environ.get("GIT_SSH_COMMAND") or self.config("core.sshCommand") or shlex.quote(os.environ.get("GIT_SSH") or "ssh")
        destinos = {de_github(u, ssh) or u for u in renglones(git(self.ruta, "remote", "get-url", "--push", "--all", self.remoto))}
        if not consulta or destinos != {de_github(consulta, ssh) or consulta}: return None, True
        # Reescrita a una carpeta de este disco, nada sale de la máquina: vale lo que diga la dirección configurada.
        return de_github(consulta, ssh) or (de_github(self.config(f"remote.{self.remoto}.url")) if consulta.startswith(("file://", "/")) else None), False

    @functools.cached_property
    def _github(self):
        """Datos del repo en GitHub; None si no es de GitHub, False si GitHub no contestó."""
        d = gh(f"repos/{self._donde[0]}") if self._donde[0] else None
        return d if isinstance(d, dict) and isinstance(d.get("private"), bool) else (False if self._donde[0] else None)

    @functools.cached_property
    def _acepta(self):
        m = self.marcas("kit-chema.respaldo", ilegible=False)
        return False if False in m else all(m) or None

    @property
    def publico(self): return bool(self.remoto and self._github and not self._github["private"])

    @functools.cached_property
    def a_la_vista(self):
        """Quién más ve hoy unos respaldos que se subieron cuando solo los veía la persona: "" si nadie, None si no se pudo saber.
        No depende de que esta máquina tenga permiso de subir: lo que está a la vista lo está igual."""
        if not self.respaldados() or self._github is None: return ""
        if self._github is False: return None
        if self.publico: return "es PÚBLICO"
        if self._acepta: return ""
        return None if self._otros is None else f"se comparte con {self._otros} persona(s)" if self._otros else ""

    @functools.cached_property
    def apagado(self):
        """¿Aquí nunca se iba a subir nada? Que su servidor no conteste no es noticia."""
        return not self.remoto or any(self.marcas("kit-chema.solo-local")) or not all(self.marcas("kit-chema.subir", ilegible=False)) or self._acepta is False

    @functools.cached_property
    def veto(self):
        """Lo que impide subir CUALQUIER cosa desde aquí."""
        if any(self.marcas("kit-chema.solo-local")): return "está marcado como solo local"
        if not self.remoto: return "no tiene repositorio en GitHub"
        if not all(self.marcas("kit-chema.subir", ilegible=False)): return "no me has autorizado a subir (git config --global kit-chema.subir true)"
        if self._donde[1]: return "empuja a un lugar distinto del que consulta (pushurl o insteadOf): no sé quién lo vería"
        if self._github is None: return None if self._acepta else "su servidor no es GitHub y no sé si es público (si es privado: git config kit-chema.respaldo true)"
        if self._github is False: return f"{DUDA} en GitHub que sea privado"
        if self.publico: return "es público: se sube con un PR"
        if self._github.get("archived"): return ARCHIVADO
        if not (self._github.get("permissions") or {}).get("push"): return "no tienes permiso de escritura"
        return "usa LFS, y el contenido de esos archivos no lo puedo revisar antes de subir (git config kit-chema.respaldo true lo acepta)" if self._lfs and not self._acepta else None

    @functools.cached_property
    def _otros(self):
        """Cuántas personas más ven el repositorio; None si no se pudo saber."""
        yo, gente = gh("user"), gh(f"repos/{self._donde[0]}/collaborators")
        if not isinstance(yo, dict) or not yo.get("login") or not isinstance(gente, list): return None
        return len({str(g.get("login")).lower() for g in gente} - {yo["login"].lower()})

    @functools.cached_property
    def veto_respaldo(self):
        """Lo no revisado, además, solo va donde nadie más lo ve."""
        if self._acepta is False: return "el respaldo está apagado en este repositorio"
        if self.veto or self._acepta: return self.veto
        if self._otros is None: return f"{DUDA} con quién se comparte"
        return f"se comparte con {self._otros} persona(s) (git config kit-chema.respaldo true lo acepta)" if self._otros else None

    # ── respaldo ──
    def respaldar(self):
        with candado(self.comun): self._respaldar()

    def _respaldar(self):
        self.motivo, self.motivos = None, {}
        todas, mios = self.puntas(), self.respaldados(todos=False)
        conocidos = self.conocidos(list(mios.values()))
        fuera = set(self.fuera([*todas.values(), *conocidos]))
        ya = set(self.respaldados().values())
        faltan = {n: h for n, h in todas.items() if h in fuera and h not in ya}
        sobran = [r for r, h in mios.items() if h in conocidos and h not in fuera]
        if not faltan and not sobran: return
        self.motivo = self.veto_respaldo
        if self.motivo: return
        retirados = self.retirados(fuera)
        for n, h in list(faltan.items()) if retirados else ():
            if retirados & set(self.fuera([h])): self.motivos[n] = RETIRADO; del faltan[n]
        for n, h in list(faltan.items()) if faltan and self.pesados(list(faltan.values())) else ():
            if self.pesados([h]): self.motivos[n] = PESADO; del faltan[n]
        if faltan and secretos(self, list(faltan.values()), faltan):   # solo si algo salió se busca en qué ramas
            for n, h in list(faltan.items()):
                razon = secretos(self, [h], [n])
                if razon: self.motivos[n] = razon; del faltan[n]
        destinos = {}
        for n, h in faltan.items():
            ref = self._destino(n, h)
            destinos[f"{ref}.{h[:7]}" if ref in destinos else ref] = (n, h)   # «a/b» y «a--b» dan el mismo nombre
        if destinos: self._subir(destinos)
        sobran = [r for r in sobran if r not in destinos]          # si la rama avanzó, ese nombre acaba de recibir lo nuevo: ya no sobra
        if sobran and self.refs is not None:                       # ya están en una rama. Se borran solo si siguen como se vieron: otro clon pudo usar ese nombre
            p = self.empujar(*(f":{r}" for r in sobran), opciones=[f"--force-with-lease={r}:{mios[r]}" for r in sobran])
            if p.returncode != 0: print(f"aviso: no pude retirar respaldos viejos de {self.ruta} ({que_dijo(p)})", file=sys.stderr)
        self.preguntar()

    def _subir(self, destinos):
        """{ref: (rama, commit)}. El servidor rechaza el envío entero por una sola rama (un archivo de más de 100 MB): se parte hasta aislarla."""
        p = self.empujar(*(f"{h}:{ref}" for ref, (_, h) in destinos.items()))
        if p.returncode == 0: return
        self.preguntar()
        if self.refs is None: return                               # no es la rama: no hay servidor
        faltan = [(ref, x) for ref, x in destinos.items() if self.refs.get(ref) != x[1]]
        if len(faltan) == 1 == len(destinos): self.motivos[faltan[0][1][0]] = f"el servidor no aceptó el respaldo ({que_dijo(p)})"
        elif faltan:
            for mitad in (faltan[:(len(faltan) + 1) // 2], faltan[(len(faltan) + 1) // 2:]):
                if mitad: self._subir(dict(mitad))

    def _destino(self, nombre, h):
        """Nunca se pisa un respaldo: si la rama se reescribió, el nuevo va aparte y el anterior se queda."""
        ref = self.prefijo + nombre.replace("/", "--")
        viejo = (self.refs or {}).get(ref)
        return ref if viejo is None or self.desciende(h, viejo) else f"{ref}.{h[:7]}"

    def desciende(self, h, de):
        """None si no se puede saber: aquí no se conoce uno de los dos. Cuenta también lo que ya se bajó al almacén temporal."""
        return {0: True, 1: False}.get(correr(["git", "-C", self.ruta, "merge-base", "--is-ancestor", de, h], env=self._almacen()).returncode)


# ── una copia de trabajo ──────────────────────────────────────────────────
class Copia:
    def __init__(self, ruta, dep):
        self.ruta, self.dep = ruta, dep
        self.rama = rama_de(ruta)                                  # "": HEAD suelto
        self.razon = None                                          # por qué no subió a su rama, si se intentó
        self.nombrada = True                                       # ¿pidió la persona que esta fuera a su rama?
        self.cerrado = None                                        # (rama, commit) que se cerró, si esto corre después: lo de más adelante no se sube

    @property
    def sha(self): return git(self.ruta, "rev-parse", "-q", "--verify", "HEAD^{commit}") or ""

    @property
    def nombre(self): return self.rama or f"suelto-{self.sha[:7]}"

    def sucios(self):
        s = git(self.ruta, "status", "--porcelain", "-z", "--untracked-files=all")
        if s is None: return None
        partes, n = s.split("\0"), 0
        while partes:
            e = partes.pop(0)
            if not e: continue
            n += 1
            if e[0] in "RC" and partes: partes.pop(0)              # el segundo campo de un renombre no es otro archivo
        return n

    def submodulos_sueltos(self):
        """Submódulos cuyo commit no está en su servidor, según lo último que se supo de él: quien clone no podrá traerlos."""
        if not os.path.exists(os.path.join(self.ruta, ".gitmodules")): return []
        filas = (l.partition("\t")[::2] for l in (git(self.ruta, "ls-files", "-s", "-z") or "").split("\0") if l.startswith("160000 "))
        return [r for meta, r in filas if os.path.exists(os.path.join(self.ruta, r, ".git")) and git(os.path.join(self.ruta, r), "branch", "-r", "--contains", meta.split()[1]) == ""]

    def otro_remoto(self):
        """Nombre del remoto donde la persona sube esta rama, si no es el que aquí se consulta."""
        claves = (f"branch.{self.rama}.pushRemote", "remote.pushDefault", f"branch.{self.rama}.remote")
        return next((r for r in map(self.dep.config, claves) if r not in ("", ".", self.dep.remoto)), None) if self.rama else None

    def destino(self):
        """Rama del servidor que le toca a esta: la del MISMO nombre, y ninguna otra. Una rama creada desde origin/main queda ligada a main,
        y lo que está a medias acabaría ahí."""
        ref = f"refs/heads/{self.rama}"
        return ref if self.rama and self.dep.remoto and not self.otro_remoto() and ref in (self.dep.refs or {}) else None

    def informe(self):
        d, sha = self.dep, self.sha
        r = {"repo": self.ruta, "rama": self.rama, "estado": "solo-aqui", "razon": "", "sha": sha, "sucios": self.sucios(), "otras": 0, "razon_otras": "", "atender": False, "ignorados": sin_git(self.ruta, PAPELEO), "duda": False,
             "stash": int(git(self.ruta, "rev-list", "--walk-reflogs", "--count", "refs/stash", "--") or 0)}
        suya = (d.refs or {}).get(f"refs/heads/{self.rama}")
        r["en_rama"] = bool(sha and suya) and (suya == sha or d.desciende(suya, sha))   # «en GitHub» es que está en alguna rama. None: esa rama trae commits que aquí no se conocen
        r["url"] = identidad(d.config(f"remote.{d.remoto}.url")) if d.remoto else ""   # sale en --json
        r["servidor"] = "GitHub" if not d.remoto or d._donde[0] else (re.search(r"(?:@|//)([\w.-]+\.\w+)", sin_credencial(r["url"])) or [0, "otro servidor"])[1]
        if d.refs is None: return {**r, "estado": "sin-comprobar", "razon": d.fallo or "el servidor no contestó", "duda": not d.apagado}
        if r["sucios"] is None: return {**r, "estado": "sin-comprobar", "razon": "git no pudo leer el estado de la carpeta (¿índice dañado?)"}
        todas, ya = d.puntas(), set(d.respaldados().values())
        fuera = set(d.fuera([*todas.values(), *([sha] if sha else [])]))
        solos = {n for n, h in todas.items() if h in fuera and h not in ya}
        r["otras"] = len(solos - {self.nombre})
        r["razon_otras"] = next(iter([d.motivos[n] for n in solos - {self.nombre} if n in d.motivos]), d.motivo or d.veto_respaldo or "sin subir") if r["otras"] else ""
        # Vive solo aquí aunque se podía respaldar (una clave, un rechazo): eso sí pide a la persona. Un repo público, no.
        r["atender"] = bool(solos) and d.veto_respaldo in (None, ARCHIVADO)
        r["duda"] = bool(solos) and (d.veto_respaldo or "").startswith(DUDA) or d.a_la_vista is None   # se iba a respaldar y no se supo si se podía
        if d.a_la_vista is None:                                   # el respaldo está, pero no se sabe quién lo ve hoy
            return {**r, "estado": "sin-comprobar", "razon": f"GitHub no me dijo quién ve este repositorio, y ahí hay {len(d.respaldados())} respaldo(s) sin revisar"}
        if d.a_la_vista:                                           # se respaldó siendo solo suyo, y luego se abrió o se compartió
            return {**r, "estado": "respaldo" if sha in ya else "github" if sha and sha not in fuera else "solo-aqui", "atender": True,
                    "razon": f"{d.a_la_vista}, y hay {len(d.respaldados())} respaldo(s) sin revisar a la vista: "
                             + ("" if d.publico else "si está bien, git config kit-chema.respaldo true; si no, ") + "que la persona decida si se borran (pueden ser la única copia)"}
        if not sha: return {**r, "razon": "todavía no tiene commits"}
        sueltos = self.submodulos_sueltos()
        if sueltos: r.update(atender=True, razon=f"el submódulo {', '.join(sueltos[:3])} apunta a un commit que no está en su servidor")
        if sha not in fuera: return {**r, "estado": "github"}
        porque = self.razon or d.motivos.get(self.nombre) or d.motivo
        if self.en_revision(sha):                                  # «en revisión» solo es estar a salvo si además hay respaldo
            return {**r, "estado": "revision", "razon": "si la revisión la aprueba, sube sola"} if sha in ya else {**r, "razon": "la revisión corre en segundo plano; mientras, vive solo aquí"}
        if sha in ya:
            otro = self.otro_remoto()
            falta = f"esta rama se sube a «{sin_credencial(otro)}»: súbela tú" if otro else "esa rama no existe en GitHub" if not self.destino() else "falta subirla a su rama" if self.nombrada else "para subirla a su rama, nómbrala con --repo"
            return {**r, "estado": "respaldo", "razon": r["razon"] or porque or falta}
        return {**r, "razon": porque or d.veto_respaldo or "sin subir"}

    # ── subir a su rama ──
    def subir(self, esperar):
        """Solo `terminar` llega aquí. Deja en self.razon por qué no subió."""
        d, ref, sha = self.dep, self.destino(), self.sha           # de aquí en adelante se trata de ESTE commit, aunque entre otro mientras
        if self.cerrado and self.cerrado != (self.rama, sha):
            self.razon = "hubo un commit o un cambio de rama después del cierre: vuelve a cerrar para subirlo"; return
        fuera = set(d.fuera([sha])) if d.refs is not None and sha and ref else set()
        if not ref or not fuera: return
        self.razon = d.veto or (RETIRADO if d.retirados(fuera, self.rama) else None) or self.no_encaja(ref, sha) or (PESADO if d.pesados([sha]) else None) or secretos(d, [sha])
        if self.razon: return
        if d.compuerta:
            if not esperar and not self.sellado(sha):
                if not self.en_revision(sha): self.lanzar_revision(sha)
                return
            self.razon = self.revisar(ref, sha)
            if self.razon: return
        with candado(d.comun):
            p = d.empujar(f"{sha}:{ref}")
            if p.returncode != 0: self.razon = f"el servidor no aceptó la rama ({que_dijo(p)})"
            d.preguntar()

    def no_encaja(self, ref, sha):
        """Integrar lo de otra máquina o de otra persona es una decisión: aquí solo se dice."""
        d = self.dep
        if not d.desciende(sha, (d.refs or {})[ref]): return "el servidor tiene commits que aquí no están: intégralos (git pull --rebase) y vuelve a cerrar"
        if d.veto_respaldo and d.config(f"branch.{self.rama}.merge") != ref: return "se comparte, y la rama del servidor con ese nombre no está ligada a esta: súbela tú"
        return None

    def sellado(self, sha): return os.path.isfile(os.path.join(self.dep.comun, "kit-chema", "sellos", sha))

    def _marca(self, sha): return os.path.join(self.dep.comun, "kit-chema", f"cierre-revision-{sha}")

    def en_revision(self, sha):
        """¿Hay una revisión de este commit corriendo ahora? La marca guarda el proceso, y se mira que sea ese: los números se reciclan."""
        try:
            with open(self._marca(sha)) as f: pid = int(f.read())
        except (OSError, ValueError): return False
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f: orden = os.fsdecode(f.read()).replace("\0", " ")
        except OSError: orden = correr(["ps", "-ww", "-o", "args=", "-p", str(pid)], plazo=5).stdout
        return pid != os.getpid() and f"revisar-y-subir {self.ruta} {self.rama} {sha}" in orden

    def lanzar_revision(self, sha):
        os.makedirs(ESTADO_LOCAL, exist_ok=True)
        with open(os.path.join(ESTADO_LOCAL, "cierre.log"), "a") as f:
            p = subprocess.Popen([sys.executable, os.path.realpath(__file__), "revisar-y-subir", self.ruta, self.rama, sha], stdin=subprocess.DEVNULL,
                                 stdout=f, stderr=f, start_new_session=True, cwd=self.ruta)
        with open(self._marca(sha), "w") as f: f.write(str(p.pid))

    def revisar(self, ref, sha):
        if not self.sellado(sha):
            p = correr(["bash", SELLO, "revisar", self.ruta], cwd=self.ruta, plazo=1800)
            if p.returncode == 3: return "el revisor no está disponible; se intenta en el próximo cierre"
            if p.returncode == 4 or self.sha != sha: return "hubo un commit nuevo durante la revisión; vuelve a cerrar"
            if p.returncode not in (0, 1): return f"la revisión no pudo correr ({que_dijo(p)})"
            if p.returncode == 1: return f"la revisión no la dejó pasar (bash {SELLO} estado {self.ruta})"
        rc, msg = juzgar("sello-push.sh", f"git -C {shlex.quote(self.ruta)} push {self.dep.remoto} {shlex.quote(f'refs/heads/{self.rama}:{ref}')}", self.ruta)
        if rc == 0: return None
        return f"la revisión no la dejó pasar (bash {SELLO} estado {self.ruta})" if rc == 2 else f"no pude consultar la compuerta ({msg})"


def rama_de(ruta): return (git(ruta, "symbolic-ref", "-q", "HEAD") or "").removeprefix("refs/heads/")   # --short cambia el nombre si hay una etiqueta igual


# ── papeleo y notas ───────────────────────────────────────────────────────
def sin_git(raiz, archivos):
    """De esos archivos, los que git no guarda aunque cambien (ignorados, detrás de un enlace o marcados con skip-worktree): viven solo en este disco."""
    hay = [a for a in archivos if os.path.exists(os.path.join(raiz, a))]
    dentro = [a for a in hay if os.path.realpath(os.path.join(raiz, a)) == os.path.join(os.path.realpath(raiz), a)]   # por un enlace git guarda el enlace, no lo escrito
    if dentro:
        no = set((git(raiz, "check-ignore", "-z", "--stdin", entrada="\0".join(dentro)) or "").split("\0"))
        no |= {e[2:] for e in (git(raiz, "ls-files", "-v", "-z", "--", *dentro) or "").split("\0") if e[:1] == "S" or e[:1].islower()}
        dentro = [a for a in dentro if a not in no]
    return [a for a in hay if a not in dentro]


def a_medias(ruta, archivos):
    """Papeleo con una versión preparada en el índice y otra distinta en el archivo: el commit se quedaría con una y la otra se perdería."""
    return [a for a in archivos if re.match(r"[^ ?!][^ ]", git(ruta, "status", "--porcelain", "--", a) or "")]


def guardar(ruta, archivos, mensaje):
    """Commit SOLO de esos archivos; lo demás, aunque esté preparado, se queda como estaba. True si hizo commit."""
    estados = {a: git(ruta, "status", "--porcelain", "--untracked-files=all", "--", a) for a in archivos}
    ilegibles = [a for a, s in estados.items() if s is None]
    if ilegibles: raise Alto(f"git no pudo leer {', '.join(ilegibles)} en {ruta} (¿está detrás de un enlace?)")
    vivos = [a for a, s in estados.items() if s]                   # lo ignorado no sale
    if not vivos: return False
    nuevos = [a for a in vivos if git(ruta, "ls-files", "--error-unmatch", "--", a) is None]

    def escribir(linea):                                           # este commit no pasa por el hook del agente: se le pregunta aquí
        for a in vivos:
            p = None if a in nuevos else en_git(ruta, "diff", "HEAD", "--text", "--unified=0", "--no-color", "--no-ext-diff", "--no-textconv", "--", a)
            if p and p.returncode == 0: lineas = [l[1:] for l in p.stdout.split("\n") if l.startswith("+")]
            elif os.path.isfile(os.path.join(ruta, a)):
                with open(os.path.join(ruta, a), encoding="utf-8", errors="surrogateescape") as f: lineas = f.read().split("\n")
            else: lineas = []
            for l in lineas: linea(l.encode("utf-8", "surrogateescape"))
    razon = buscar_claves(escribir)
    if razon: raise Alto(f"{', '.join(vivos)}: {razon}")
    if nuevos: en_git(ruta, "add", "--", *nuevos)
    antes = git(ruta, "rev-parse", "-q", "--verify", "HEAD")
    for _ in range(20):                                            # otra sesión puede tener el índice tomado un momento
        p = en_git(ruta, "commit", "-q", "--only", "-m", mensaje, "--", *vivos, plazo=600)
        if p.returncode == 0 or "index.lock" not in p.stderr: break
        time.sleep(0.25)
    # Un hook de commit de la persona puede hacer `git add -A`. Se mira y se deshace SOLO el commit propio: otra sesión pudo hacer el suyo enseguida.
    propio = next((l.split(" ")[0] for l in reversed(renglones(git(ruta, "log", "--format=%H %s", f"{antes}..HEAD" if antes else "HEAD"))) if l.split(" ", 1)[1] == mensaje), None)
    if p.returncode != 0 and not propio:                           # si el commit sí quedó y lo que falló vino después, decir que no se guardó sería falso
        if nuevos: en_git(ruta, "reset", "-q", "--", *nuevos)
        raise Alto(f"no pude hacer el commit en {ruta}: {que_dijo(p)}")
    colados = set((git(ruta, "show", "--format=", "--name-only", "--no-renames", "-z", propio) or "").split("\0")) - {"", *vivos} if propio else set()
    if colados:
        if antes and git(ruta, "rev-parse", "HEAD") == propio:
            en_git(ruta, "reset", "-q", "--soft", antes); en_git(ruta, "reset", "-q", "--", *vivos, *colados)
        raise Alto(f"un hook de commit de {ruta} agrega otros archivos ({', '.join(sorted(colados)[:3])}): haz tú el commit")
    return True


LINEA_VAULT = re.compile(r"\s*[-*]?\s*\**vault\**\s*:\s*(.*)", re.I)


def con_linea_vault(borrador, notas):
    """Qué notas cambiaron ya lo sabe el programa: la línea «Vault:» solo la escribe el modelo cuando no hubo nota (y dice por qué)."""
    lineas = borrador.split("\n")
    corte = lineas.index("---") if "---" in lineas else len(lineas)
    dicho = [m[1] for m in map(LINEA_VAULT.match, lineas[:corte]) if m]
    if dicho:
        faltan = set(re.findall(r"`([^`]+\.md)`", dicho[-1])) - set(notas) if dicho[-1].lower().startswith("actualizad") else set()
        if faltan: raise Alto(f"el borrador dice que actualizaste {', '.join(sorted(faltan))}: pásala con --nota para guardarla y comprobarla")
        return borrador
    if not notas: return borrador
    return "\n".join(["\n".join(lineas[:corte]).rstrip("\n"), "", "Vault: actualizado " + ", ".join(f"`{n}`" for n in notas), "", *lineas[corte:]])


# ── ¿salió a la primera? ───────────────────────────────────────────────────
# Lo que dice si el trabajo sirve no son los casos de prueba: es si la persona tuvo que pedir que se corrigiera. No se le pregunta; quien cierra lo lee en la
# conversación, lo escribe en el borrador y ella lo corrige si no fue así.
COMO = ("a la primera", "con ajustes", "se rehízo", "sin respuesta")
def libro(): return os.path.join(ESTADO_LOCAL, "entregas.jsonl")


def sacar_entregas(borrador):
    """La sección «## Entregas» no es estado: se quita del borrador y se guarda aparte. Renglón: «- qué · tipo · cómo salió · causa». Una igual dentro de un bloque de código es un ejemplo."""
    quedan, filas, cerca, dentro, visto = [], [], "", False, False
    for l in borrador.split("\n"):
        m = re.match(r" {0,3}(```+|~~~+)", l)
        if m: cerca = "" if cerca and m[1].startswith(cerca) else cerca or m[1]
        if not cerca and not m:
            if re.fullmatch(r"## +Entregas:?\s*", l, re.I):
                if visto: raise Alto("el borrador trae dos secciones «## Entregas»: júntalas en una")
                dentro = visto = True; continue
            if dentro and (re.match(r"#{1,6} |---\s*$|Vault:", l)): dentro = False
        if not dentro: quedan.append(l); continue
        if not l.strip() or " · " not in l and re.match(r"\W*(ningun[oa]|no hubo)\b", l, re.I): continue
        p = [x.strip() for x in l.strip().lstrip("-*").split(" · ")]
        if len(p) < 3 or p[2].lower() not in COMO: raise Alto(f"en «## Entregas», este renglón no se entiende: {l.strip()}\nVa así: - <qué se entregó> · <tipo> · {' | '.join(COMO)} · <causa, si no fue a la primera>")
        if p[2].lower() in COMO[1:3] and len(p) < 4: raise Alto(f"en «## Entregas» falta la causa de «{p[0]}»: qué tuvo que corregir la persona, en pocas palabras")
        if p[0].lower() in {f["que"].lower() for f in filas}: raise Alto(f"en «## Entregas» hay dos que se llaman «{p[0]}»: dales nombres que las distingan")
        filas.append({"que": p[0][:120], "tipo": p[1].lower()[:30], "como": p[2].lower(), "causa": " · ".join(p[3:])[:200]})
    return "\n".join(quedan) if visto else borrador, filas


def leer_entregas():
    """La última palabra de cada entrega, con la fecha de la primera vez: cerrar otra vez la misma conversación corrige, no duplica ni rejuvenece."""
    r = {}
    try:
        with open(libro(), encoding="utf-8") as f:
            for l in f:
                try: d = {c: str(json.loads(l)[c]) for c in ("ts", "sesion", "proyecto", "que", "tipo", "como", "causa")}
                except (ValueError, KeyError, TypeError): continue                # un renglón a medias no tira la cuenta
                k = d["sesion"], d["proyecto"], d["que"].lower(); r[k] = {**d, "ts": r[k]["ts"] if k in r else d["ts"]}
    except FileNotFoundError: pass
    return list(r.values())


def anotar_entregas(filas, proyecto, sesion):
    """El cierre ya está hecho y falta respaldar: contarlo no puede tumbarlo."""
    if not filas: return
    base = {"ts": datetime.datetime.now().isoformat(timespec="seconds"), "proyecto": os.path.basename(proyecto), "sesion": os.path.basename(sesion or "") or datetime.date.today().isoformat()}
    try:
        os.makedirs(ESTADO_LOCAL, exist_ok=True)
        with open(libro(), "a", encoding="utf-8") as f: f.writelines(json.dumps({**base, **x}, ensure_ascii=False) + "\n" for x in filas)
    except OSError as e: print(f"(no pude anotar las entregas: {e})", file=sys.stderr)


def contar_entregas(dias=30):
    desde = (datetime.datetime.now() - datetime.timedelta(days=dias)).isoformat()
    try: todas = [d for d in leer_entregas() if d["ts"] >= desde]
    except OSError as e: return f"No pude leer {libro()}: {e}"
    if not todas: return f"Sin entregas anotadas en {dias} días en esta computadora: se anotan solas al cerrar con /cierre."
    v = [d for d in todas if d["como"] != "sin respuesta"]; n = {c: sum(d["como"] == c for d in v) for c in COMO}; malas = [d for d in v if d["como"] != COMO[0]]
    r = [f"{n[COMO[0]]} de {len(v)} entregas salieron a la primera en {dias} días, en esta computadora · {n[COMO[1]]} con ajustes · {n[COMO[2]]} se rehicieron" + (f" · {len(todas) - len(v)} sin respuesta" if len(todas) > len(v) else "")]
    for t in sorted({d["tipo"] for d in v}): x = [d for d in v if d["tipo"] == t]; r.append(f"  {t}: {sum(d['como'] == COMO[0] for d in x)} de {len(x)}")
    return "\n".join([*r, *(["Qué hizo repetir:"] if malas else []), *(f"  {d['ts'][:10]} {d['proyecto']}, {d['que']}: {d['causa']}" for d in malas[-8:])])


def revisar_notas(vault, notas):
    if not notas: return
    if not os.path.isdir(os.path.join(vault, ".git")): raise Alto(f"no hay un vault con git en {vault}")
    hoy = datetime.date.today().isoformat()
    for n in notas:
        ruta = os.path.join(vault, n)
        if not os.path.realpath(ruta).startswith(os.path.realpath(vault) + os.sep): raise Alto(f"la nota {n} está fuera del vault")
        if not os.path.isfile(ruta): raise Alto(f"la nota {n} no existe en {vault}")
        if not git(vault, "status", "--porcelain", "--", n) and git(vault, "log", "-1", "--date=format-local:%Y-%m-%d", "--format=%cd", "--", n) != hoy:
            raise Alto(f"la nota {n} no cambió hoy: actualízala o quita --nota")
        with open(ruta, encoding="utf-8", errors="replace") as f:
            estado = next((l for l in f if re.search(r"Estado al \d{4}-\d{2}-\d{2}", l)), "")
        if re.search(r"\bAntes\b|\bantes\b[^.]{0,20}\d{4}-\d{2}-\d{2}", estado):   # «Antes…» abre otra frase: es historia, no estado
            raise Alto(f"la primera línea de {n} arrastra estados viejos («Antes…»): deja solo el de hoy. Los anteriores ya están en git")


def guardar_notas(vault, notas, mensaje):
    """[(nota, líneas agregadas)]. Después corre lo que el vault pida (sellar fechas, alias)."""
    if not notas: return []
    with candado(git(vault, "rev-parse", "--path-format=absolute", "--git-common-dir") or vault, "papeleo"):
        antes = git(vault, "rev-parse", "-q", "--verify", "HEAD")
        # La que ya tenía commit (hay vaults que se guardan solos) se enseña desde que empezó el día: «+0 líneas» no dice qué se anotó.
        ayer = git(vault, "log", "-1", "--format=%H", f"--before={datetime.date.today().isoformat()} 00:00:00") or antes
        desde = {n: antes if git(vault, "status", "--porcelain", "--", n) else ayer for n in notas}
        tras = git(vault, "config", "--get", "kit-chema.tras-notas")
        if guardar(vault, notas, mensaje) and tras:
            p = correr(["bash", "-c", tras], cwd=vault, plazo=120)
            if p.returncode != 0: print(f"aviso: kit-chema.tras-notas falló ({que_dijo(p)})", file=sys.stderr)
    def nuevas(n):
        s = git(vault, "diff", "--unified=0", "--no-color", "--no-ext-diff", desde[n], "--", n) if desde[n] else ""
        return [l[1:].strip() for l in renglones(s) if l.startswith("+") and not l.startswith("+++ ") and l[1:].strip() and "actualizado:" not in l]
    return [(n, nuevas(n)) for n in notas]


def sin_trabajo_nuevo(proyecto, viejo, nuevo):
    """¿Entre los dos encabezados solo se movió el papeleo del propio cierre?"""
    limpio = lambda e: e.rsplit("cierre limpio:", 1)[-1].strip()
    ancla = re.search(r"commit ([0-9a-f]{7,})", viejo)
    if limpio(viejo) != limpio(nuevo): return False
    if not ancla: return "commit " not in nuevo
    s = git(proyecto, "diff", "--name-only", "--no-renames", "--relative", "-z", f"{ancla[1]}..HEAD", "--", ".")
    return s is not None and set(s.split("\0")) - {""} <= set(PAPELEO)


def poner_estado(proyecto, borrador, con_notas):
    """CONTINUAR.md nuevo, con encabezado real y sin perder el viejo. Si no cumple, todo vuelve a como estaba. Devuelve cómo deshacerlo."""
    def rotar(*a): return correr(["bash", ROTAR, *a])
    cont, bit = os.path.join(proyecto, "CONTINUAR.md"), os.path.join(proyecto, "docs", "bitacora.md")
    cuerpo = borrador.lstrip("\n").split("\n")
    if cuerpo[0].startswith("# "): cuerpo = cuerpo[1:]
    antes = {}
    for f in (cont, bit):
        try:
            with open(f, "rb") as h: antes[f] = h.read()
        except FileNotFoundError: antes[f] = None
    habia_docs = os.path.isdir(os.path.dirname(bit))

    def deshacer():
        for f, b in antes.items():
            if b is not None:
                with open(f, "wb") as h: h.write(b)
            elif os.path.exists(f): os.remove(f)
        if not habia_docs and os.path.isdir(os.path.dirname(bit)): os.rmdir(os.path.dirname(bit))

    viejo = (antes[cont] or b"").decode("utf-8", "replace").split("\n")
    encabezado = rotar("anclar", proyecto).stdout.rstrip("\n")
    if viejo[1:] == cuerpo and sin_trabajo_nuevo(proyecto, viejo[0], encabezado): return lambda: None   # el mismo cierre otra vez
    tmp = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False)
    try:
        with tmp: tmp.write("\n".join([encabezado, *cuerpo]))
        # Con notas, la línea «Vault:» ya se comprobó: `rotar vault` exige el commit de la nota, que todavía no se hace.
        for paso in (("rotar", proyecto, tmp.name), ("contrato", proyecto), *([] if con_notas else [("vault", proyecto)])):
            p = rotar(*paso)
            if p.returncode == 0 or (paso[0] == "vault" and p.returncode != 1): continue   # 2 y 3: no hay vault que comprobar
            deshacer()
            raise Alto("el borrador no pasa; no se escribió nada:\n" + (p.stderr or p.stdout).strip())
    finally:
        if os.path.exists(tmp.name): os.remove(tmp.name)
    return deshacer


def resumen(borrador):
    m = re.search(r"^## +Dónde vamos\s*\n+(.+)$", borrador, re.M)
    texto = re.sub(r"[*`#]", "", m[1]).strip(" -") if m else ""     # el guion bajo se queda: casi siempre es parte de un nombre
    return texto if len(texto) <= 70 else texto[:70].rsplit(" ", 1)[0] + "…"


# ── correr y contar ───────────────────────────────────────────────────────
def fila_suelta(ruta, estado, razon):
    return {"repo": ruta, "rama": rama_de(ruta), "estado": estado, "razon": razon, "sha": git(ruta, "rev-parse", "HEAD") or "", "sucios": None, "otras": 0, "razon_otras": "", "atender": False, "ignorados": [], "duda": estado == "sin-comprobar", "stash": 0}


def atender(copias, respaldar=False, subir=(), esperar=False, cerrado=None):
    """Un hilo por repositorio; el que falla lo dice y no estorba a los demás. `subir`: las copias que pueden ir a su rama; `cerrado`: solo si siguen ahí."""
    grupos = {}
    for c in copias: grupos.setdefault(git(c, "rev-parse", "--path-format=absolute", "--git-common-dir") or c, []).append(c)

    def uno(rutas):
        try:
            dep = Deposito(rutas[0]); dep.preguntar()
            hijas = [Copia(r, dep) for r in rutas]
            if respaldar and dep.refs is not None:
                for h in hijas: h.nombrada, h.cerrado = not subir or h.ruta in subir, cerrado
                mias = [h for h in hijas if h.ruta in subir]
                if mias and not dep.compuerta:                     # sin compuerta la rama es lo más rápido; se respalda lo que quede
                    for h in mias: h.subir(esperar)
                dep.respaldar()
                if mias and dep.compuerta:                         # con compuerta, primero a salvo y luego a revisión
                    for h in mias: h.subir(esperar)
                    dep.respaldar()
            return [h.informe() for h in hijas]
        except Exception as e:                                     # aislar el repo, nunca callarlo
            return [fila_suelta(r, "sin-comprobar", str(e) if isinstance(e, RuntimeError) else f"{type(e).__name__}: {e}") for r in rutas]

    with concurrent.futures.ThreadPoolExecutor(8) as hilos:
        por_ruta = {f["repo"]: f for filas in hilos.map(uno, grupos.values()) for f in filas}
    return [por_ruta[c] for c in copias]


def codigo(filas):
    if any(f["estado"] == "solo-aqui" or f["otras"] or f["atender"] for f in filas): return 1
    return 3 if any(f["estado"] == "sin-comprobar" for f in filas) else 0


LETRERO = {"github": "en GitHub", "respaldo": "respaldado, sin revisar", "revision": "en revisión", "solo-aqui": "SOLO AQUÍ", "sin-comprobar": "SIN COMPROBAR"}


def pintar(filas, notas=()):
    if not filas: print("No encontré repositorios que comprobar en esta sesión."); return
    corto = lambda p: p.replace(os.path.expanduser("~"), "~", 1)
    malas = [f for f in filas if codigo([f])]
    quietas = [f for f in filas if f["estado"] == "github" and not f["sucios"] and not f["stash"] and f not in malas] if len(filas) > 6 else []
    a, b = (max([len(x(f)) for f in filas] or [0]) for x in (lambda f: corto(f["repo"]), lambda f: f["rama"] or "(suelto)"))
    for f in filas:
        if f in quietas: continue
        extra = [f["razon"]] if f["razon"] else []
        if f["sucios"]: extra.append(f"{f['sucios']} archivo(s) sin commit")
        if f["stash"]: extra.append(f"{f['stash']} cambio(s) en stash, solo aquí")
        if f["ignorados"]: extra.append(f"{', '.join(f['ignorados'])}: git no lo guarda, vive solo en este disco")
        if f["otras"]: extra.append(f"{f['otras']} rama(s) más viven solo aquí" + (f": {f['razon_otras']}" if f["razon_otras"] != f["razon"] else ""))
        print(f"  {corto(f['repo']):<{a}}  {f['rama'] or '(suelto)':<{b}}  {LETRERO[f['estado']]}{' (' + f['sha'][:7] + ')' if f['sha'] else ''}{' · ' + ' · '.join(extra) if extra else ''}")
    if quietas: print(f"  y {len(quietas)} más, en GitHub y sin cambios pendientes")
    for n, l in notas:
        print(f"  nota {n}: +{len(l)} línea(s)")
        for x in l[:3]: print(f"      {x[:160]}")
    sueltos = [f"{n} {que}" for n, que in ((sum(f["sucios"] or 0 for f in filas), "archivo(s) sin commit"), (sum(f["stash"] for f in filas), "cambio(s) en stash"),
                                           (sum(len(f["ignorados"]) for f in filas), "archivo(s) de papeleo que git no guarda")) if n]
    print(f"\n{'Falta poner a salvo' if malas else 'Lo que tiene commit está a salvo' if sueltos else 'Todo a salvo'}: {len(filas) - len(malas)} de {len(filas)} comprobados contra el servidor."
          + (f" Solo en este disco: {', '.join(sueltos)}." if sueltos else ""))


def terminar(args):
    """Primero se valida todo; después se escribe. Lo que no cumple sale con 2 y deja las cosas como estaban."""
    proyecto = os.path.realpath(os.path.expanduser(args.proyecto))   # por un enlace, git no reconoce la ruta como suya y no guardaba nada
    if not os.path.isdir(proyecto): raise Alto(f"no existe {proyecto}")
    try:
        with (sys.stdin if args.borrador == "-" else open(os.path.expanduser(args.borrador), encoding="utf-8")) as f: borrador = f.read()
    except (OSError, UnicodeDecodeError) as e: raise Alto(f"no pude leer el borrador: {e}")
    if not borrador.strip(): raise Alto("el borrador está vacío")
    vault = os.path.abspath(os.path.expanduser(os.environ.get("KIT_VAULT") or "~/vault"))
    copias, pedidas = elegir_copias(args, extra=[proyecto, *([vault] if args.nota else [])])
    revisar_notas(vault, args.nota)
    borrador, args.entregas = sacar_entregas(borrador)
    borrador = con_linea_vault(borrador, args.nota)
    hoy, raiz = datetime.date.today().isoformat(), copia_de(proyecto)
    papeleo = [os.path.normpath(os.path.join(os.path.relpath(proyecto, raiz), p)) for p in PAPELEO] if raiz else []
    if raiz and not rama_de(raiz): raise Alto(f"{raiz} no está en ninguna rama (HEAD suelto o un rebase a medias) y el cierre quedaría colgando: git switch <rama>, o git switch -c <nueva>, y repite")
    faltan = [p for p in papeleo if not os.path.lexists(os.path.join(raiz, p)) and git(raiz, "cat-file", "-e", f"HEAD:{p}") is not None]
    if faltan: raise Alto(f"{', '.join(faltan)}: está en el último commit y ya no en el disco. Recupéralo (git checkout -- <archivo>) o, si lo borraste a propósito, haz tú ese commit antes de cerrar")
    dudas = [*(a_medias(raiz, papeleo) if raiz else []), *(a_medias(vault, args.nota) if args.nota else [])]
    if dudas: raise Alto(f"{', '.join(dudas)}: hay una versión preparada (git add) y otra distinta en el archivo; prepara o descarta una antes de cerrar")
    comun = (git(raiz, "rev-parse", "--path-format=absolute", "--git-common-dir") if raiz else None) or os.path.join(ESTADO_LOCAL, "sin-git")
    with candado(comun, "papeleo"):                                # dos cierres del mismo proyecto a la vez se pisarían CONTINUAR.md
        deshacer = poner_estado(proyecto, borrador, bool(args.nota))
        with open(os.path.join(proyecto, "CONTINUAR.md"), encoding="utf-8") as f: nombre = f.readline().partition(" — ")[2].partition("  ·")[0]
        try: notas = guardar_notas(vault, args.nota, f"{nombre}: notas del cierre {hoy}")
        except Alto: deshacer(); raise
        if raiz:
            try: guardar(raiz, papeleo, f"Cierre {hoy}: {resumen(borrador)}".rstrip(": "))
            except Alto as e: deshacer(); raise Alto(f"{e}\nCONTINUAR.md quedó como estaba" + ("; las notas del vault sí se guardaron" if notas else ""))
    anotar_entregas(args.entregas, proyecto, args.sesion or sesion_actual())
    filas = atender(copias, respaldar=True, subir=pedidas, esperar=args.esperar)
    fuera = sin_git(raiz, papeleo) if raiz else []
    for f in filas:                                                # si el estado o la bitácora recién escritos no viajan, decir «a salvo» sería falso
        if fuera and f["repo"] == raiz: f.update(atender=f["atender"] or bool({papeleo[PAPELEO.index(p)] for p in ("CONTINUAR.md", "docs/bitacora.md")} & set(fuera)), ignorados=fuera)
    if not raiz: filas.insert(0, fila_suelta(proyecto, "solo-aqui", "no es un repositorio git"))
    return filas, notas


# ── lo que la persona pregunta después de cerrar ───────────────────────────
EN_SU_CASA = '"$HOME"'                                             # la casa de quien reciba el guion, no la de aquí


def desde_casa(ruta, casa="~"):
    """La ruta lista para pegarse en una terminal: `~` solo se expande fuera de las comillas. La casa puede ser un enlace a otro disco."""
    mia = os.path.expanduser("~")
    r = next((x for x in (os.path.relpath(ruta, mia), os.path.relpath(ruta, os.path.realpath(mia))) if x != ".." and not x.startswith(".." + os.sep)), None)
    return shlex.quote(ruta) if r is None else casa if r == "." else f"{casa}/{shlex.quote(r)}"


def de_la_sesion(archivo):
    """(USD anotados o None, orden que reabre esa conversación o None). pi anota lo que costó cada respuesta, también las de sus subagentes; Claude Code no."""
    usd, hay, volver = 0.0, False, None
    with open(archivo, encoding="utf-8", errors="replace") as f:
        for l in f:
            if volver and '"usage"' not in l: continue
            try: d = json.loads(l)
            except ValueError: continue
            if not isinstance(d, dict): continue
            if not volver and d.get("cwd"):                        # desde otra carpeta, ninguno de los dos la encuentra
                orden = ["pi", "--session", d.get("id")] if d.get("type") == "session" else ["claude", "--resume", d.get("sessionId")]
                otro_perfil = f"CLAUDE_CONFIG_DIR={shlex.quote(os.environ['CLAUDE_CONFIG_DIR'])} " if orden[0] == "claude" and os.environ.get("CLAUDE_CONFIG_DIR") else ""
                if orden[2]: volver = f"cd {desde_casa(d['cwd'])} && {otro_perfil}{shlex.join(orden)}"
            m = d.get("message") if isinstance(d.get("message"), dict) else {}
            hijos = m["details"].get("results") if isinstance(m.get("details"), dict) else None
            for u in [d.get("usage"), m.get("usage"), *(h.get("usage") for h in (hijos if isinstance(hijos, list) else []) if isinstance(h, dict))]:
                c = u.get("cost") if isinstance(u, dict) else None
                c = c.get("total") if isinstance(c, dict) else c
                if isinstance(c, (int, float)): usd += c; hay = True
    return usd if hay else None, volver


def cuantos(n, uno, varios): return f"{n} {uno if int(n) == 1 else varios}"


def en_la_otra(f):
    """(nombre, cómo está allá el proyecto, ¿basta un pull para ponerla al día?), si la persona dijo cuál es: git config --global kit-chema.otra <nombre de ssh>."""
    otra, c = correr(["git", "config", "--global", "--get", "kit-chema.otra"]).stdout.strip(), f["repo"]
    if not otra or otra.startswith("-"): return "", "", False
    guion = f"""cd {desde_casa(c, EN_SU_CASA)} 2>/dev/null && p=$(git rev-parse --show-prefix 2>/dev/null) && [ -z "$p" ] && h=$(git rev-parse -q --verify HEAD) || {{ echo nada; exit; }}
u=$(git rev-parse -q --abbrev-ref '@{{u}}' 2>/dev/null)
echo "$h $(git status --porcelain | wc -l) $(git symbolic-ref -q --short HEAD || echo -) ${{u:--}} $(git config --get "remote.${{u%%/*}}.url")"
"""                                                                # una carpeta suelta dentro de otro repo no es el proyecto
    p = correr(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=4", otra, "sh", "-s"], entrada=guion, plazo=20)
    h, n, rama, sigue, url = [*p.stdout.split(), "", "", "", "", ""][:5]
    if p.returncode or not h: return otra, "no contestó", False
    if h == "nada": return otra, f"no encontré el proyecto en {desde_casa(c)}", False
    suelto = f", con {cuantos(n, 'archivo', 'archivos')} sin guardar allá" if n not in ("", "0") else ""
    if rama != (f["rama"] or "-"): return otra, f"lo tiene en otra rama ({'ninguna' if rama == '-' else rama}){suelto}", False   # un pull allá traería la de allá
    atras = git(c, "rev-list", "--count", f"{h}..HEAD") if git(c, "merge-base", "--is-ancestor", h, "HEAD") is not None else None
    como = "lo tiene igual" if atras == "0" else f"va {cuantos(atras, 'cambio', 'cambios')} atrás" if atras else "tiene cambios que aquí no están"
    mismo = lambda u: de_github(u) or identidad(u)
    # Un pull trae lo que allá se sigue: tiene que ser esta rama y de este mismo repositorio (no de un fork).
    trae = sigue.partition("/")[2] == rama and bool(url) and mismo(url) == mismo(f.get("url") or "")
    return otra, como + suelto, atras not in (None, "0") and not suelto and f["estado"] == "github" and f.get("en_rama") is True and trae


def donde_quedo(f):
    """La fila del proyecto, en llano. «Subido» a secas solo si no se quedó nada."""
    sitio, e, r = f.get("servidor") or "GitHub", f["estado"], f["razon"]
    if e == "solo-aqui":
        crear = "no tiene repositorio" in r or "no es un repositorio" in r
        return f"NO, vive solo en esta computadora: {r}" + ("" if not crear else ". ¿Lo creo privado? Contesta sí" if isinstance(gh("user"), dict) else ". Para crearlo hace falta GitHub CLI con tu cuenta: gh auth login")
    dice = {"github": "subido; aquí no estás en ninguna rama" if not f["rama"] else {True: f"subido, rama {f['rama']}", None: f"subido; no pude ver si ya está en la rama «{f['rama']}»"}.get(f.get("en_rama"), f"está en {sitio}, pero no en la rama «{f['rama']}»"), "revision": "a salvo, en revisión: si pasa, sube sola", "respaldo": f"a salvo, sin subir a su rama: {r}",
            "sin-comprobar": f"sin comprobar: {r}"}[e]
    falta = [cuantos(n, *x) for n, *x in ((f["sucios"], "archivo sin commit", "archivos sin commit"), (f["stash"], "cambio en stash", "cambios en stash"), (f["otras"], "rama más que vive solo aquí", "ramas más que viven solo aquí")) if n]
    falta += [f"git no guarda {', '.join(f['ignorados'])}"] * bool(f["ignorados"]) + [r] * (e == "github" and bool(r))
    return dice + (f" (a {sitio}, no a GitHub)" if sitio != "GitHub" else "") + (f". Falta: {'; '.join(falta)}" if falta else "")


def para_el_reporte(args, filas, notas):
    """Lo que siempre se pregunta después, ya contestado: en 1,918 mensajes de una persona, 69 eran «¿quedó en GitHub, en el vault?», 64 «¿y ahora qué?» y 32 «¿y en la otra computadora?»."""
    raiz = copia_de(os.path.realpath(os.path.expanduser(args.proyecto)))
    mia = next((f for f in filas if f["repo"] == raiz), filas[0])
    print("\nPara el reporte:\n  GitHub: " + donde_quedo(mia))
    print("  Notas: " + ("; ".join(f"{n} ({cuantos(len(l), 'línea nueva', 'líneas nuevas')})" for n, l in notas) or "ninguna"))
    if args.entregas: print("  Entregas: " + "; ".join(f"{d['que']}, {d['como']}" + (f" ({d['causa']})" if d["causa"] else "") for d in args.entregas))
    sesion = args.sesion or sesion_actual()
    usd, volver = de_la_sesion(sesion) if sesion and os.path.isfile(sesion) else (None, None)
    if usd is not None: print(f"  Costo: {usd:.2f} USD a precio de lista en toda la conversación, sin contar este mensaje; con un plan no es un cobro")
    if volver: print(f"  Para volver: {volver}")
    otra, como, basta = en_la_otra(mia) if raiz else ("", "", False)
    if otra: print(f"  {otra}: {como}" + (f". ¿La pongo al día? Contesta sí (ssh {shlex.quote(otra)} {shlex.quote(f'git -C {desde_casa(raiz)} pull --ff-only')})" if basta else ""))


def avisar(titulo, texto, urgente=True):
    """True si de verdad salió."""
    return bool(shutil.which("notify-send")) and correr(["notify-send", "-a", "Kit Chema", "-u", "critical" if urgente else "normal", titulo, texto], plazo=10).returncode == 0


def salir(args):
    if not args.sesion: raise Alto("salir necesita --sesion")
    filas = atender(elegir_copias(args)[0], respaldar=True)
    malas = [f for f in filas if f["atender"]]
    if malas: avisar(f"{len(malas)} repositorio(s) piden atención", "\n".join(f"{os.path.basename(f['repo'])}: {f['razon'] or f['razon_otras']}" for f in malas[:4]))
    # Sin red o con la sesión de GitHub vencida no se respalda nada, en ninguna salida: callarlo es creerse a salvo. Cada repo se dice una vez al día,
    # porque lo que se repite deja de leerse, y se da por dicho solo si el aviso salió.
    porque = {f["repo"]: f["razon_otras"] if f["razon_otras"].startswith(DUDA) else f["razon"] for f in filas if f["duda"] and not f["atender"]}
    ruta, hoy = os.path.join(ESTADO_LOCAL, "avisos-hoy.json"), datetime.date.today().isoformat()
    try:
        with open(ruta, encoding="utf-8") as h: dichos = json.load(h)[hoy]
    except (OSError, ValueError, KeyError, TypeError): dichos = []
    nuevas = [r for r in porque if r not in dichos]
    if nuevas and avisar(f"No pude respaldar {len(nuevas)} repositorio(s)", ", ".join(map(os.path.basename, nuevas[:6])) + f"\n{porque[nuevas[0]]}\nSi no es la red: gh auth status"):
        os.makedirs(ESTADO_LOCAL, exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as h: json.dump({hoy: [*dichos, *nuevas]}, h)
    return filas


def revisar_y_subir(ruta, rama, sha):
    """Lo que `terminar` deja en segundo plano: revisión de ESE commit, push si pasa, y un aviso con el resultado."""
    f = atender([ruta], respaldar=True, subir={ruta}, esperar=True, cerrado=(rama, sha))[0]
    print(json.dumps({"ts": datetime.datetime.now().isoformat(timespec="seconds"), **f}, ensure_ascii=False), flush=True)
    avisar(f"{os.path.basename(ruta)}: {LETRERO[f['estado']]}", f["razon"] or f"rama {f['rama']}, revisada y subida", urgente=f["estado"] != "github")
    return codigo([f])


def main():
    def parar(n, _): PARAR.set(); sys.exit(128 + n)                # salir normal: así se borran los temporales, que traen código
    for s in (signal.SIGTERM, signal.SIGHUP): signal.signal(s, parar)
    if sys.argv[1:2] == ["salir"]: signal.signal(signal.SIGHUP, signal.SIG_IGN)   # se cierra la terminal: es justo cuando tiene que terminar
    if sys.argv[1:2] == ["revisar-y-subir"] and len(sys.argv) == 5: return revisar_y_subir(*sys.argv[2:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("orden", choices=["estado", "respaldar", "terminar", "entregas", "salir"])
    ap.add_argument("proyecto", nargs="?")
    ap.add_argument("--sesion"); ap.add_argument("--repo", action="append", default=[]); ap.add_argument("--json", action="store_true")
    ap.add_argument("--borrador"); ap.add_argument("--nota", action="append", default=[]); ap.add_argument("--esperar", action="store_true")
    args = ap.parse_args()
    if (args.orden == "terminar") != bool(args.proyecto and args.borrador): ap.error("terminar necesita PROYECTO y --borrador; los demás no los llevan")
    if args.orden == "entregas": print(contar_entregas()); return 0
    notas = []
    try:
        if args.orden == "terminar": filas, notas = terminar(args)
        elif args.orden == "salir": filas = salir(args)
        else: filas = atender(elegir_copias(args)[0], respaldar=args.orden == "respaldar")
    except Alto as e:
        print(f"✗ {e}", file=sys.stderr); return 2
    if args.json: print(json.dumps(filas, ensure_ascii=False, indent=1))
    else:
        pintar(filas, notas)
        if args.orden == "terminar":
            try: para_el_reporte(args, filas, notas)
            except Exception as e: print(f"  (no pude armar el resto de estos datos: {type(e).__name__}: {e})")   # el cierre ya está hecho: contarlo no puede tumbarlo
    return codigo(filas)


if __name__ == "__main__":
    sys.exit(main())
