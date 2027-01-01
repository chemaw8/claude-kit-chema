#!/usr/bin/env python3
"""Pruebas de cierre.py: HOME temporal, GitHub simulado con repos bare y un `gh` falso. Sin red ni cuota.

Cada prueba mira hechos (refs del bare, índice, commits), no el texto que imprime el programa."""
import datetime, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, time, unittest

AQUI = os.path.dirname(os.path.realpath(__file__))
PROGRAMA = os.environ.get("CIERRE_PROGRAMA") or os.path.join(AQUI, "cierre.py")
HOY = datetime.date.today().isoformat()
LLAVE = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6"        # con forma de llave, armada aquí para no tropezar con anti-secretos
BORRADOR = "# CONTINUAR — x\n\n## Dónde vamos\n{0}\n\n## Siguiente paso\n- [ ] seguir\n\n## Cómo retomar\n- Correr: `git log`\n\n## Bloqueadores / esperas\n- Ninguno\n\nVault: sin cambios — la prueba no aprende nada que sirva fuera\n"
GH = """#!/usr/bin/env python3
import json, os, sys
d = json.load(open(os.environ["GH_DATOS"]))
r = d.get(sys.argv[2])
if r is None: sys.exit(1)
print(json.dumps(r))
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp(prefix="cierre t-ñ-")            # espacio y ñ a propósito
        self.addCleanup(shutil.rmtree, self.t, ignore_errors=True)
        for d in ("casa", "bin", "remotos", "repos", "tmp"): os.mkdir(os.path.join(self.t, d))
        gh = os.path.join(self.t, "bin", "gh")
        with open(gh, "w") as f: f.write(GH)
        os.chmod(gh, 0o755)
        self.gh = {"user": {"login": "yo"}}
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PI_", "SELLO_", "KIT_", "CLAUDE"))},
                    "HOME": os.path.join(self.t, "casa"), "PATH": os.path.join(self.t, "bin") + os.pathsep + os.environ["PATH"],
                    "GH_DATOS": os.path.join(self.t, "gh.json"), "KIT_MAQUINA": "m1", "KIT_VAULT": os.path.join(self.t, "repos", "vault"),
                    "KIT_GATE_LEDGER": os.path.join(self.t, "gate.jsonl"), "XDG_STATE_HOME": os.path.join(self.t, "estado"), "GIT_CONFIG_NOSYSTEM": "1",
                    "TMPDIR": os.path.join(self.t, "tmp")}
        for k in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY"): self.env.pop(k, None)   # nada de avisos reales
        for k, v in (("user.name", "Prueba"), ("user.email", "p@x"), ("init.defaultBranch", "main"), ("kit-chema.subir", "true"),
                     (f"url.file://{self.t}/remotos/.insteadOf", "https://github.com/")):
            self.git(None, "config", "--global", k, v)

    def git(self, r, *a, mal=False):
        p = subprocess.run(["git", *(["-C", r] if r else []), *a], env=self.env, capture_output=True, text=True)
        if not mal and p.returncode: self.fail(f"git {a}: {p.stderr}")
        return p.stdout.strip()

    def escribir(self, r, archivo, texto):
        ruta = os.path.join(r, archivo); os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f: f.write(texto)

    def commit(self, r, archivo="a.txt", texto=None, mensaje="cambio"):
        self.escribir(r, archivo, texto if texto is not None else f"{time.time_ns()}\n")
        self.git(r, "add", "--", archivo); self.git(r, "commit", "-q", "-m", mensaje)
        return self.git(r, "rev-parse", "HEAD")

    def repo(self, nombre, privado=True, gente=("yo",), escribe=True):
        r, bare = os.path.join(self.t, "repos", nombre), self.bare(nombre)
        self.git(None, "init", "-q", "--bare", bare); self.git(None, "init", "-q", r)
        self.git(r, "remote", "add", "origin", f"https://github.com/yo/{nombre}.git")
        self.commit(r, "base.txt", "base\n"); self.git(r, "push", "-q", "-u", "origin", "main")
        self.gh[f"repos/yo/{nombre}"] = {"private": privado, "permissions": {"push": escribe}}
        self.gh[f"repos/yo/{nombre}/collaborators"] = [{"login": g} for g in gente]
        return r

    def bare(self, nombre): return os.path.join(self.t, "remotos", "yo", nombre + ".git")

    def refs(self, nombre): return dict(reversed(l.split(" ", 1)) for l in self.git(self.bare(nombre), "for-each-ref", "--format=%(objectname) %(refname)").split("\n") if l)

    def correr(self, *a, entrada=None, tabla=False, **env):
        with open(self.env["GH_DATOS"], "w") as f: json.dump(self.gh, f)
        p = subprocess.run([sys.executable, PROGRAMA, *a, *([] if tabla else ["--json"])], env={**self.env, **env}, cwd=self.t, input=entrada, capture_output=True, text=True, timeout=120)
        self.salida = p.stdout + p.stderr
        self.assertNotIn("Traceback", self.salida)
        if '"revision"' not in p.stdout and "en revisión" not in p.stdout: self.assertEqual(os.listdir(self.env["TMPDIR"]), [], "no deja temporales")
        return p.returncode, (self.salida if tabla else json.loads(p.stdout) if p.stdout.strip() else [])

    def terminar(self, r, texto="listo", *a, **env): return self.correr("terminar", r, "--borrador", "-", "--repo", r, *a, entrada=BORRADOR.format(texto), **env)


class Respaldo(Base):
    def test_sube_ramas_y_head_suelto_sin_tocar_nada(self):
        r = self.repo("uno"); self.commit(r)
        self.git(r, "switch", "-qc", "tema/ñandú"); b = self.commit(r)
        self.git(r, "switch", "-q", "--detach"); s = self.commit(r)
        self.escribir(r, "sin-commit.txt", "x"); antes = self.git(r, "for-each-ref"), self.git(r, "status", "--porcelain")
        rc, f = self.correr("respaldar", "--repo", r)
        refs = self.refs("uno")
        self.assertEqual((rc, f[0]["estado"], f[0]["otras"], f[0]["sucios"]), (0, "respaldo", 0, 1))
        self.assertEqual(refs["refs/respaldo/m1/tema--ñandú"], b); self.assertEqual(refs[f"refs/respaldo/m1/suelto-{s[:7]}"], s)
        self.assertEqual(refs["refs/heads/main"], self.git(r, "rev-parse", "origin/main"), "la rama del servidor no se toca")
        self.assertEqual(antes, (self.git(r, "for-each-ref"), self.git(r, "status", "--porcelain")))

    def test_donde_no_se_puede_no_sube(self):
        casos = {"publico": dict(privado=False), "compartido": dict(gente=("yo", "otra")), "lectura": dict(escribe=False)}
        for n, k in casos.items():
            with self.subTest(n):
                r = self.repo(n, **k); self.commit(r); rc, f = self.correr("respaldar", "--repo", r)
                self.assertEqual((rc, f[0]["estado"], list(self.refs(n))), (1, "solo-aqui", ["refs/heads/main"])); self.assertTrue(f[0]["razon"])
        r = os.path.join(self.t, "repos", "compartido"); self.git(r, "config", "kit-chema.respaldo", "true")
        self.assertEqual(self.correr("respaldar", "--repo", r)[1][0]["estado"], "respaldo", "aceptado a mano")
        r = os.path.join(self.t, "repos", "publico"); self.git(r, "config", "kit-chema.respaldo", "true")
        self.assertEqual(self.correr("respaldar", "--repo", r)[1][0]["estado"], "solo-aqui", "público, nunca")
        r = self.repo("mudo"); self.commit(r); del self.gh["repos/yo/mudo"]
        self.assertEqual(self.correr("respaldar", "--repo", r)[1][0]["estado"], "solo-aqui", "sin respuesta de GitHub, no")
        r = self.repo("local"); self.commit(r); self.git(r, "config", "kit-chema.solo-local", "true")
        self.assertEqual(self.correr("respaldar", "--repo", r)[1][0]["estado"], "solo-aqui")

    def test_una_clave_detiene_su_rama_y_no_las_demas(self):
        r = self.repo("claves")
        for rama, archivo, mensaje in (("en-archivo", f"x = '{LLAVE}'\n", "m"), ("en-mensaje", "nada\n", f"usa {LLAVE}")):
            self.git(r, "switch", "-qc", rama, "main"); self.commit(r, rama + ".txt", archivo, mensaje)
        self.git(r, "switch", "-qc", "borrada-despues", "main"); self.commit(r, "k.txt", LLAVE + "\n"); self.commit(r, "k.txt", "ya no\n")
        self.git(r, "switch", "-qc", "limpia", "main"); ok = self.commit(r)
        rc, f = self.correr("respaldar", "--repo", r)
        self.assertEqual({k: v for k, v in self.refs("claves").items() if "respaldo" in k}, {"refs/respaldo/m1/limpia": ok})
        self.assertEqual((rc, f[0]["estado"], f[0]["otras"]), (1, "respaldo", 3)); self.assertNotIn(LLAVE, self.salida)

    def test_clave_metida_al_resolver_una_fusion(self):
        r = self.repo("fusion"); self.commit(r, "c.txt", "a\n"); self.git(r, "switch", "-qc", "otra", "HEAD~1"); self.commit(r, "c.txt", "b\n")
        self.git(r, "merge", "main", mal=True); self.escribir(r, "c.txt", LLAVE + "\n"); self.git(r, "add", "c.txt"); self.git(r, "commit", "-qm", "fusión")
        self.correr("respaldar", "--repo", r)
        self.assertNotIn("refs/respaldo/m1/otra", self.refs("fusion"))

    def test_sin_anti_secretos_no_sube_nada(self):
        copia = os.path.join(self.t, "kit", "scripts"); os.makedirs(copia); shutil.copy(PROGRAMA, copia)
        r = self.repo("sinhook"); self.commit(r)
        with open(self.env["GH_DATOS"], "w") as f: json.dump(self.gh, f)
        p = subprocess.run([sys.executable, os.path.join(copia, os.path.basename(PROGRAMA)), "respaldar", "--repo", r], env=self.env, capture_output=True, text=True)
        self.assertEqual((p.returncode, list(self.refs("sinhook"))), (1, ["refs/heads/main"]))

    def test_reescribir_no_pisa_el_respaldo_anterior(self):
        r = self.repo("amend"); self.git(r, "switch", "-qc", "x"); viejo = self.commit(r); self.correr("respaldar", "--repo", r)
        self.git(r, "commit", "-q", "--amend", "-m", "otro mensaje"); nuevo = self.git(r, "rev-parse", "HEAD"); rc, _ = self.correr("respaldar", "--repo", r)
        self.assertEqual(rc, 0); refs = self.refs("amend")
        self.assertEqual((refs["refs/respaldo/m1/x"], refs[f"refs/respaldo/m1/x.{nuevo[:7]}"]), (viejo, nuevo))
        self.correr("respaldar", "--repo", r); self.assertEqual(refs, self.refs("amend"), "repetir no agrega nada")

    def test_retira_lo_que_ya_esta_en_una_rama_y_respeta_a_otras_maquinas(self):
        r = self.repo("retira"); self.git(r, "switch", "-qc", "x"); h = self.commit(r); self.correr("respaldar", "--repo", r)
        self.git(r, "push", "-q", "origin", f"{h}:refs/respaldo/m2/x", "x:main"); self.correr("respaldar", "--repo", r)
        self.assertEqual([k for k in self.refs("retira") if "respaldo" in k], ["refs/respaldo/m2/x"])

    def test_estado_pregunta_al_servidor_y_no_escribe(self):
        r = self.repo("avanza"); mio = self.commit(r); self.git(r, "push", "-q")
        otro = os.path.join(self.t, "repos", "otro"); self.git(None, "clone", "-q", "https://github.com/yo/avanza.git", otro); self.commit(otro); self.git(otro, "push", "-q")
        antes = self.git(r, "count-objects", "-v"), self.git(r, "for-each-ref"), sorted(os.listdir(os.path.join(r, ".git")))
        rc, f = self.correr("estado", "--repo", r)
        self.assertEqual((rc, f[0]["estado"], f[0]["sha"]), (0, "github", mio))
        self.assertEqual(antes, (self.git(r, "count-objects", "-v"), self.git(r, "for-each-ref"), sorted(os.listdir(os.path.join(r, ".git")))))
        self.git(self.bare("avanza"), "update-ref", "refs/heads/main", self.git(r, "rev-parse", "HEAD~1"))      # alguien forzó la rama
        rc, f = self.correr("estado", "--repo", r)
        self.assertEqual((rc, f[0]["estado"]), (1, "solo-aqui"), "la copia local de origin/main no es prueba")

    def test_sin_servidor_no_afirma_y_no_estorba_a_otro_repo(self):
        a, b = self.repo("caido"), self.repo("vivo"); self.commit(a); self.commit(b); shutil.rmtree(self.bare("caido"))
        rc, f = self.correr("respaldar", "--repo", a, "--repo", b)
        self.assertEqual((rc, [x["estado"] for x in f]), (3, ["sin-comprobar", "respaldo"]))

    def test_repo_vacio_y_repo_sin_remoto(self):
        v, s = os.path.join(self.t, "repos", "vacio"), os.path.join(self.t, "repos", "suelto")
        for r in (v, s): self.git(None, "init", "-q", r)
        self.commit(s); rc, f = self.correr("respaldar", "--repo", v, "--repo", s)
        self.assertEqual((rc, [x["estado"] for x in f]), (1, ["solo-aqui", "solo-aqui"]))


class Ataques(Base):
    """Cada uno prosperó contra la primera versión (2026-12-28), que pasaba todas las demás pruebas."""

    def solo_main(self, nombre): self.assertEqual(list(self.refs(nombre)), ["refs/heads/main"])

    def test_si_empuja_a_otro_lugar_del_que_consulta_no_sube(self):
        self.repo("abierto", privado=False); url = lambda n: f"https://github.com/yo/{n}.git"
        r = self.repo("dos-destinos"); self.commit(r)
        for u in (url("abierto"), url("dos-destinos")): self.git(r, "config", "--add", "remote.origin.pushurl", u)
        rc, f = self.correr("respaldar", "--repo", r); self.assertEqual((rc, f[0]["estado"]), (1, "solo-aqui")); self.solo_main("abierto"); self.solo_main("dos-destinos")
        r = self.repo("redirigido"); self.commit(r); self.git(r, "config", f"url.file://{self.bare('abierto')}.pushInsteadOf", url("redirigido"))
        rc, f = self.correr("respaldar", "--repo", r); self.assertEqual((rc, f[0]["estado"]), (1, "solo-aqui")); self.solo_main("abierto")

    def test_claves_escondidas(self):
        utf16 = f"clave {LLAVE}\n".encode("utf-16-le")
        casos = {"binario": {"b.bin": b"\x00\x01" + LLAVE.encode() + b"\x00"}, "menos-diff": {".gitattributes": b"*.lock -diff\n", "x.lock": LLAVE.encode() + b"\n"},
                 "nombre": {f"{LLAVE}.txt": b""}, "utf16": {"u.txt": utf16}}
        for n, archivos in casos.items():
            with self.subTest(n):
                r = self.repo(n)
                for a, b in archivos.items():
                    with open(os.path.join(r, a), "wb") as g: g.write(b)
                self.git(r, "add", "-A"); self.git(r, "commit", "-qm", "m"); rc, f = self.correr("respaldar", "--repo", r)
                self.assertEqual((rc, f[0]["estado"], f[0]["atender"]), (1, "solo-aqui", True)); self.solo_main(n); self.assertNotIn(LLAVE, self.salida)
        r = self.repo("control"); self.commit(r, mensaje=f"a\x01{LLAVE}"); self.correr("respaldar", "--repo", r); self.solo_main("control")
        r = self.repo("rama-sin-compuerta"); self.commit(r, "k.txt", LLAVE + "\n"); base = self.refs("rama-sin-compuerta")["refs/heads/main"]
        rc, f = self.terminar(r); self.assertEqual((rc, f[0]["estado"], self.refs("rama-sin-compuerta")), (1, "solo-aqui", {"refs/heads/main": base}), "tampoco por la rama")

    def test_claves_que_git_no_ensena(self):
        r = self.repo("reemplazo"); malo = self.commit(r, "k.txt", LLAVE + "\n"); bueno = self.git(r, "commit-tree", "-p", "HEAD~1", "-m", "nada que ver", "HEAD~1^{tree}")
        self.git(r, "replace", malo, bueno); self.correr("respaldar", "--repo", r); self.solo_main("reemplazo")
        r = self.repo("fusion-binaria"); self.commit(r, "c.bin", "a\0"); self.git(r, "switch", "-qc", "otra", "HEAD~1"); self.commit(r, "c.bin", "b\0"); self.git(r, "merge", "main", mal=True)
        self.escribir(r, "c.bin", "\0" + LLAVE + "\0"); self.git(r, "add", "c.bin"); self.git(r, "commit", "-qm", "f"); self.correr("respaldar", "--repo", r); self.assertNotIn("refs/respaldo/m1/otra", self.refs("fusion-binaria"))
        self.git(None, "config", "--global", "color.ui", "always"); r = self.repo("con-color"); self.commit(r, "k.txt", LLAVE + "\n"); self.correr("respaldar", "--repo", r); self.solo_main("con-color")

    def test_no_borra_el_respaldo_que_acaba_de_subir(self):
        r = self.repo("avanza-y-fusiona"); self.git(r, "switch", "-qc", "x"); a = self.commit(r); self.correr("respaldar", "--repo", r)
        self.git(r, "push", "-q", "origin", f"{a}:main"); b = self.commit(r); rc, f = self.correr("respaldar", "--repo", r)
        self.assertEqual((rc, f[0]["estado"], self.refs("avanza-y-fusiona").get("refs/respaldo/m1/x")), (0, "respaldo", b))

    def test_dos_ramas_que_dan_el_mismo_nombre(self):
        r = self.repo("tocayas"); self.git(r, "switch", "-qc", "a/b"); x = self.commit(r); self.git(r, "switch", "-qc", "a--b", "main"); y = self.commit(r)
        rc, f = self.correr("respaldar", "--repo", r); self.assertEqual((rc, {h for k, h in self.refs("tocayas").items() if "respaldo" in k}), (0, {x, y}))

    def test_dos_cierres_a_la_vez_no_se_pisan(self):
        r = self.repo("a-la-vez"); self.terminar(r, "base"); orden = [sys.executable, PROGRAMA, "terminar", r, "--borrador", "-", "--repo", r, "--json"]
        ps = [subprocess.Popen(orden, env=self.env, cwd=self.t, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(4)]
        for i, p in enumerate(ps): p.stdin.write(BORRADOR.format(f"cierre numero {i}")); p.stdin.close(); p.stdin = None
        # Uno puede contestar 1 por el commit que otro acaba de hacer: en ese instante es verdad. Al final, todo arriba y nada perdido.
        for p in ps: self.assertNotRegex(p.communicate()[1], "(?m)^(?!aviso: no encontré el registro)."); self.assertIn(p.returncode, (0, 1))
        self.assertEqual(self.correr("estado", "--repo", r)[1][0]["estado"], "github")
        todo = pathlib.Path(r, "CONTINUAR.md").read_text() + pathlib.Path(r, "docs", "bitacora.md").read_text()
        for x in ("base", *(f"cierre numero {i}" for i in range(4))): self.assertIn(x, todo)
        self.assertEqual(self.git(r, "status", "--porcelain"), "")

    def ajeno(self, nombre, archivo, texto="REMOTO\n"):
        otro = os.path.join(self.t, "repos", nombre + "-otra"); self.git(None, "clone", "-q", f"https://github.com/yo/{nombre}.git", otro)
        h = self.commit(otro, archivo, texto); self.git(otro, "push", "-q"); return h

    def test_no_toca_lo_que_git_ignora_aunque_el_servidor_traiga_ese_archivo(self):
        for n, suyo, mio in (("env", "local.ini", "local.ini"), ("carpeta", "datos/x.txt", "datos")):
            with self.subTest(n):
                r = self.repo(n); self.commit(r, ".gitignore", mio + "\n"); self.git(r, "push", "-q")
                otro = os.path.join(self.t, "repos", n + "-otra"); self.git(None, "clone", "-q", f"https://github.com/yo/{n}.git", otro)
                self.escribir(otro, suyo, "REMOTO\n"); self.git(otro, "add", "-f", suyo); self.git(otro, "commit", "-qm", "x"); self.git(otro, "push", "-q")
                self.escribir(r, mio, "NO PERDER\n"); self.commit(r, "propio.txt"); rc, f = self.terminar(r)
                with open(os.path.join(r, mio)) as g: self.assertEqual(g.read(), "NO PERDER\n")
                self.assertEqual((rc, f[0]["estado"]), (0, "respaldo")); self.assertIn("git pull", f[0]["razon"])

    def test_una_rama_nueva_ligada_a_main_no_termina_en_main(self):
        r = self.repo("ligada"); base = self.refs("ligada")["refs/heads/main"]; self.git(r, "switch", "-q", "-c", "a-medias", "origin/main")
        self.assertEqual(self.git(r, "config", "branch.a-medias.merge"), "refs/heads/main"); self.commit(r); rc, f = self.terminar(r)
        self.assertEqual((rc, f[0]["estado"], self.refs("ligada")["refs/heads/main"]), (0, "respaldo", base))

    def test_respeta_el_remoto_donde_se_sube_la_rama(self):
        r = self.repo("mio"); self.repo("suyo"); self.git(r, "remote", "add", "suyo", "https://github.com/yo/suyo.git"); base = self.refs("mio")["refs/heads/main"]; self.commit(r)
        for clave in ("branch.main.remote", "branch.main.pushRemote", "remote.pushDefault"):
            with self.subTest(clave):
                self.git(r, "config", clave, "suyo"); rc, f = self.terminar(r); self.assertEqual((f[0]["estado"], self.refs("mio")["refs/heads/main"]), ("respaldo", base)); self.assertIn("suyo", f[0]["razon"])
                self.git(r, "config", clave, "origin")

    def test_un_numero_de_proceso_reciclado_no_es_una_revision(self):
        r = self.repo("pid", gente=("yo", "otra")); h = self.commit(r); p = subprocess.Popen(["sleep", "30"]); self.addCleanup(p.wait); self.addCleanup(p.kill)
        self.escribir(os.path.join(r, ".git", "kit-chema"), f"cierre-revision-{h}", str(p.pid)); rc, f = self.correr("estado", "--repo", r); self.assertEqual((rc, f[0]["estado"]), (1, "solo-aqui"))

    @unittest.skipIf(os.geteuid() == 0, "root lee todo")
    def test_un_repo_ilegible_no_detiene_a_los_demas(self):
        a, b = self.repo("ilegible"), self.repo("sano"); self.commit(b); o = os.path.join(a, ".git", "objects"); os.chmod(o, 0); self.addCleanup(os.chmod, o, 0o755)
        rc, f = self.correr("respaldar", "--repo", a, "--repo", b); self.assertEqual((rc, [x["estado"] for x in f]), (3, ["sin-comprobar", "respaldo"]))

    def test_un_repo_que_se_abre_despues_de_respaldar_pide_atencion(self):
        r = self.repo("se-abre"); self.commit(r); self.assertEqual(self.correr("respaldar", "--repo", r)[0], 0); self.gh["repos/yo/se-abre"]["private"] = False
        rc, f = self.correr("estado", "--repo", r); self.assertEqual((rc, f[0]["atender"]), (1, True)); self.assertIn("PÚBLICO", f[0]["razon"])

    def test_estado_no_toca_el_indice(self):
        r = self.repo("indice"); os.utime(os.path.join(r, "base.txt"), (1, 1)); indice = pathlib.Path(r, ".git", "index"); antes = indice.read_bytes(); self.correr("estado", "--repo", r); self.assertEqual(antes, indice.read_bytes())

    def test_no_sube_etiquetas_aunque_la_configuracion_lo_pida(self):
        r = self.repo("config"); self.commit(r); self.git(r, "tag", "-a", "v1", "-m", "v1"); self.git(r, "config", "push.followTags", "true")
        rc, f = self.terminar(r); self.assertEqual((rc, f[0]["estado"], list(self.refs("config"))), (0, "github", ["refs/heads/main"]))


class SegundaRonda(Base):
    """Los que encontró otro atacante después de corregir los primeros (2026-12-28)."""

    def solo_main(self, nombre): self.assertEqual(list(self.refs(nombre)), ["refs/heads/main"])

    def ejecutable(self, nombre, texto):
        ruta = os.path.join(self.t, "bin", nombre)
        with open(ruta, "w") as f: f.write(texto)
        os.chmod(ruta, 0o755); return ruta

    def test_los_si_y_no_de_git(self):
        for i, valor in enumerate(("yes", "1", "on", "tal vez")):
            with self.subTest(valor): r = self.repo(f"local{i}"); self.git(r, "config", "kit-chema.solo-local", valor); self.commit(r); self.terminar(r); self.solo_main(f"local{i}")
        r = self.repo("sin-valor"); self.commit(r)
        with open(os.path.join(r, ".git", "config"), "a") as f: f.write("[kit-chema]\n\tsolo-local\n")
        self.terminar(r); self.solo_main("sin-valor")
        r = self.repo("apagado"); self.git(r, "config", "kit-chema.respaldo", "no"); self.commit(r); self.correr("respaldar", "--repo", r); self.solo_main("apagado")
        r = self.repo("gate-si"); self.git(r, "config", "kit-chema.gate", "yes"); self.git(r, "config", "kit-chema.pruebas", "false"); base = self.refs("gate-si")["refs/heads/main"]
        self.env["SELLO_REVISOR"] = "false"; self.terminar(r, "listo", "--esperar"); self.assertEqual(self.refs("gate-si")["refs/heads/main"], base)

    def test_la_marca_de_solo_local_en_otra_copia_de_trabajo(self):
        r = self.repo("wtc"); w = os.path.join(self.t, "repos", "wtc-b"); self.git(r, "worktree", "add", "-q", "-b", "b", w); self.git(r, "config", "extensions.worktreeConfig", "true")
        self.git(w, "config", "--worktree", "kit-chema.solo-local", "true"); self.commit(w); self.correr("respaldar", "--repo", r); self.solo_main("wtc")

    def test_nada_del_entorno_deja_ciego_al_buscador(self):
        nada = self.ejecutable("nada", "#!/bin/sh\nexit 0\n"); casos = {"difftool": {"GIT_EXTERNAL_DIFF": nada}, "color": {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "color.ui", "GIT_CONFIG_VALUE_0": "always"}, "atributos": {}}
        self.escribir(self.env["HOME"], ".config/git/attributes", "* -diff\n")
        for n, env in casos.items():
            with self.subTest(n): r = self.repo(n); self.commit(r, "k.txt", LLAVE + "\n"); rc, _ = self.correr("respaldar", "--repo", r, **env); self.assertEqual(rc, 1); self.solo_main(n)

    def test_si_el_hook_no_ve_una_llave_de_mentira_no_sube_nada(self):
        kit = os.path.join(self.t, "kit"); shutil.copytree(os.path.dirname(PROGRAMA), os.path.join(kit, "scripts")); self.escribir(kit, "hooks/anti-secretos.sh", "exit 0\n")
        r = self.repo("ciego"); self.commit(r)
        with open(self.env["GH_DATOS"], "w") as f: json.dump(self.gh, f)
        p = subprocess.run([sys.executable, os.path.join(kit, "scripts", os.path.basename(PROGRAMA)), "respaldar", "--repo", r], env=self.env, capture_output=True, text=True)
        self.assertEqual(p.returncode, 1); self.assertIn("ciego", p.stdout); self.solo_main("ciego")

    def test_un_commit_que_entra_a_media_subida_no_viaja(self):
        r = self.repo("carrera"); self.commit(r); real = shutil.which("git"); marca = os.path.join(self.t, "ya")
        self.ejecutable("git", f"""#!/bin/sh
case " $* " in *" merge-base "*) if [ -e "{self.t}/ahora" ] && [ ! -e "{marca}" ]; then touch "{marca}"; echo '{LLAVE}' > "{r}/k.txt"; "{real}" -C "{r}" add k.txt; "{real}" -C "{r}" commit -qm intruso; fi ;; esac
exec "{real}" "$@"
"""); pathlib.Path(self.t, "ahora").touch(); self.terminar(r); self.assertTrue(os.path.exists(marca), "el ensayo no alcanzó a meter el commit")
        self.assertNotIn("k.txt", self.git(self.bare("carrera"), "log", "--all", "--name-only", "--format="))

    def test_github_por_un_alias_de_ssh_tambien_es_publico(self):
        self.ejecutable("ssh", "#!/bin/sh\nfor a; do u=$a; done\ncase $u in github-personal) echo hostname github.com ;; *) echo hostname $u ;; esac\n")
        for i, url in enumerate(("git@github-personal:yo/{}.git", "ssh://git@ssh.github.com:443/yo/{}.git")):
            n = f"alias{i}"; r = self.repo(n, privado=False); u = url.format(n); self.git(r, "config", f"url.file://{self.bare(n)}.insteadOf", u); self.git(r, "remote", "set-url", "origin", u)
            self.git(r, "config", "kit-chema.respaldo", "true"); self.commit(r); self.correr("respaldar", "--repo", r); self.solo_main(n)

    def test_el_nombre_de_la_rama_tambien_se_revisa(self):
        r = self.repo("nombre-rama"); self.git(r, "switch", "-qc", f"x-{LLAVE}"); self.commit(r); rc, _ = self.correr("respaldar", "--repo", r); self.assertEqual(rc, 1); self.solo_main("nombre-rama")

    def modulo(self):
        import importlib.util
        e = importlib.util.spec_from_file_location("cierre_bajo_prueba", PROGRAMA); m = importlib.util.module_from_spec(e); e.loader.exec_module(m); return m

    def test_una_clave_no_se_escapa_en_el_corte_de_un_renglon_enorme(self):
        m = self.modulo(); m.PASO, m.TROZO = 1000, 3000
        for antes in range(960, 1001, 8): self.assertIsNotNone(m.buscar_claves(lambda linea: linea(b"." * antes + LLAVE.encode() + b"." * 5000)), antes)
        self.assertIsNone(m.buscar_claves(lambda linea: linea(b"." * 9000)))

    def test_al_vencer_el_plazo_primero_avisa_para_que_git_quite_sus_candados(self):
        limpio = os.path.join(self.t, "limpio"); p = self.modulo().correr(["sh", "-c", f"trap 'touch \"{limpio}\"; exit' TERM; sleep 60 & wait"], plazo=1)
        self.assertEqual((p.returncode, os.path.exists(limpio)), (124, True))

    def test_lo_que_se_retiro_del_servidor_no_vuelve(self):
        r = self.repo("purga"); base = self.git(r, "rev-parse", "HEAD"); self.commit(r, "privado.txt"); self.git(r, "push", "-q"); self.git(self.bare("purga"), "update-ref", "refs/heads/main", base)
        for orden in (lambda: self.correr("respaldar", "--repo", r), lambda: self.terminar(r)):
            rc, f = orden(); self.assertEqual((rc, f[0]["atender"], self.refs("purga")), (1, True, {"refs/heads/main": base})); self.assertIn("purga", f[0]["razon"])

    def test_en_un_repo_compartido_no_se_empuja_a_la_rama_tocaya_de_otro(self):
        r = self.repo("equipo", gente=("yo", "otra")); self.git(r, "push", "-q", "origin", "main:fix"); self.git(r, "switch", "-q", "--no-track", "-c", "fix"); h = self.refs("equipo"); self.commit(r)
        rc, f = self.terminar(r); self.assertEqual((rc, self.refs("equipo")), (1, h)); self.assertIn("ligada", f[0]["razon"])

    def test_no_imprime_el_token_de_una_direccion(self):
        r = self.repo("token"); self.commit(r); self.git(r, "config", "branch.main.remote", f"https://x:{LLAVE}@github.com/yo/token.git"); self.terminar(r); self.assertNotIn(LLAVE, self.salida); self.assertIn("súbela tú", self.salida)

    def test_un_archivo_que_se_dejo_de_seguir_se_queda(self):
        r = self.repo("envs"); self.commit(r, "local.env", "viejo\n"); self.git(r, "push", "-q"); otro = os.path.join(self.t, "repos", "envs-otra")
        self.git(None, "clone", "-q", "https://github.com/yo/envs.git", otro); self.commit(otro, "x.txt"); self.git(otro, "push", "-q")
        self.git(r, "rm", "-q", "--cached", "local.env"); self.escribir(r, "local.env", "NO PERDER\n"); self.commit(r, ".gitignore", "local.env\n"); self.terminar(r)
        self.assertEqual(pathlib.Path(r, "local.env").read_text(), "NO PERDER\n")

    def test_no_borra_el_respaldo_que_otro_clon_acaba_de_subir(self):
        r = self.repo("clones"); self.git(r, "switch", "-qc", "x"); a = self.commit(r); self.correr("respaldar", "--repo", r); self.git(r, "push", "-q", "origin", f"{a}:main"); b = self.commit(r); self.git(r, "reset", "-q", "--hard", a)
        gh = pathlib.Path(self.t, "bin", "gh"); gh.write_text(gh.read_text() + f'\nimport subprocess; subprocess.run([{shutil.which("git")!r}, "-C", {r!r}, "push", "-q", "origin", "{b}:refs/respaldo/m1/x"])\n')
        self.correr("respaldar", "--repo", r); self.assertEqual(self.refs("clones").get("refs/respaldo/m1/x"), b)

    def test_una_rama_que_el_servidor_rechaza_no_tira_a_las_demas(self):
        r = self.repo("rechazo"); h = {}
        for n in ("uno", "enorme", "dos", "tres", "cuatro"): self.git(r, "switch", "-qc", n, "main"); h[n] = self.commit(r, n + ".txt")
        gancho = os.path.join(self.bare("rechazo"), "hooks", "pre-receive")
        with open(gancho, "w") as f: f.write('#!/bin/sh\nwhile read a b ref; do case $ref in *enorme*) echo "error: GH001: Large files detected." >&2; exit 1 ;; esac; done\n')
        os.chmod(gancho, 0o755); rc, f = self.correr("respaldar", "--repo", r); refs = self.refs("rechazo")
        self.assertEqual({k.split("/")[-1]: v for k, v in refs.items() if "respaldo" in k}, {k: v for k, v in h.items() if k != "enorme"}); self.assertEqual((rc, f[0]["otras"]), (1, 1))
        self.git(r, "switch", "-q", "enorme"); _, f = self.correr("respaldar", "--repo", r); self.assertIn("GH001", f[0]["razon"])

    def test_un_archivo_publicado_que_parece_traer_token_no_bloquea_para_siempre(self):
        r = self.repo("web"); js = "const token" + ' = localStorage.getItem("t")\n'; self.commit(r, "a.js", js); self.git(r, "push", "-q"); h = self.commit(r, "a.js", js + "otra()\n"); rc, f = self.correr("respaldar", "--repo", r)
        self.assertEqual((rc, f[0]["estado"]), (0, "respaldo")); self.commit(r, "a.js", js + f"k('{LLAVE}')\n"); rc, _ = self.correr("respaldar", "--repo", r)
        self.assertEqual((rc, self.refs("web")["refs/respaldo/m1/main"]), (1, h), "una clave nueva en ese mismo archivo sí se detiene")

    def test_respeta_la_llave_de_ssh_del_repo(self):
        r = self.repo("llave"); falso = self.ejecutable("mi-ssh", f'#!/bin/sh\ncd "{self.t}/remotos" && eval "$2"\n'); self.git(r, "config", "core.sshCommand", f"'{falso}'"); self.git(r, "remote", "set-url", "origin", "git@github.com:yo/llave.git")
        h = self.commit(r); rc, f = self.correr("respaldar", "--repo", r); self.assertEqual((rc, self.refs("llave").get("refs/respaldo/m1/main")), (0, h), self.salida)

    def test_un_hook_de_commit_que_agrega_todo_no_mete_codigo(self):
        r = self.repo("gancho"); g = os.path.join(r, ".git", "hooks", "pre-commit"); h = self.git(r, "rev-parse", "HEAD")
        with open(g, "w") as f: f.write("#!/bin/sh\ngit add -A\n")
        os.chmod(g, 0o755); self.escribir(r, "a-medias.py", "x\n"); rc, _ = self.terminar(r)
        self.assertEqual((rc, self.git(r, "rev-parse", "HEAD"), self.git(r, "status", "--porcelain")), (2, h, "?? a-medias.py")); self.assertIn("a-medias.py", self.salida)

    def test_en_revision_sin_respaldo_no_es_a_salvo(self):
        r = self.repo("equipo2", gente=("yo", "otra")); self.git(r, "config", "kit-chema.gate", "true"); self.git(r, "config", "kit-chema.pruebas", "sleep 3; false"); self.env["SELLO_REVISOR"] = "false"
        rc, f = self.terminar(r); self.assertEqual((rc, f[0]["estado"]), (1, "solo-aqui")); self.assertIn("segundo plano", f[0]["razon"])

    def test_dice_lo_que_git_no_guarda(self):
        r = self.repo("ignora"); self.commit(r, ".gitignore", "docs/\n"); self.terminar(r, "uno"); rc, f = self.terminar(r, "dos")   # al rotar, lo viejo va a una bitácora que git ignora
        self.assertEqual((rc, f[0]["estado"], f[0]["atender"]), (1, "github", True)); self.assertEqual(f[0]["ignorados"], ["docs/bitacora.md"])
        rc, t = self.correr("estado", "--repo", r, tabla=True); self.assertIn("docs/bitacora.md: git no lo guarda, vive solo en este disco", t, "también lo dice quien pregunte después"); self.assertNotIn("Todo a salvo", t)
        r = self.repo("sucio"); self.assertIn("Todo a salvo: 1 de 1", self.correr("estado", "--repo", r, tabla=True)[1]); self.escribir(r, "b.txt", "x"); rc, t = self.correr("estado", "--repo", r, tabla=True)
        self.assertEqual(rc, 0); self.assertIn("Lo que tiene commit está a salvo: 1 de 1 comprobados contra el servidor. Solo en este disco: 1 archivo(s) sin commit.", t)
        r = self.repo("indice-roto"); pathlib.Path(r, ".git", "index").write_bytes(b"basura"); rc, f = self.correr("estado", "--repo", r); self.assertEqual((rc, f[0]["estado"]), (3, "sin-comprobar"))
        r = self.repo("guardado"); self.escribir(r, "base.txt", "x\n"); self.git(r, "stash", "-q"); _, t = self.correr("estado", "--repo", r, tabla=True); self.assertIn("1 cambio(s) en stash", t)
        sub, r = self.repo("sub"), self.repo("super"); self.git(r, "-c", "protocol.file.allow=always", "submodule", "add", "-q", "https://github.com/yo/sub.git", "sub"); self.git(r, "commit", "-qm", "sub")
        self.commit(os.path.join(r, "sub")); self.git(r, "commit", "-qam", "avanza"); self.git(r, "push", "-q"); rc, f = self.correr("estado", "--repo", r); self.assertEqual(rc, 1); self.assertIn("submódulo sub", f[0]["razon"])

    def test_si_lo_matan_no_deja_codigo_en_tmp(self):
        r = self.repo("muerto"); self.commit(r); gh = pathlib.Path(self.t, "bin", "gh"); gh.write_text(gh.read_text().replace("import json, os, sys", "import json, os, sys, time; open(os.environ['HOME'] + '/gh-ya', 'w'); time.sleep(1.5)"))
        with open(self.env["GH_DATOS"], "w") as f: json.dump(self.gh, f)
        for s in (15, 1):
            p = subprocess.Popen([sys.executable, PROGRAMA, "respaldar", "--repo", r], env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); ya = pathlib.Path(self.env["HOME"], "gh-ya")
            while not ya.exists(): time.sleep(0.05)
            p.send_signal(s); self.assertEqual((p.wait(30), os.listdir(self.env["TMPDIR"])), (128 + s, [])); ya.unlink()

    def test_nombres_raros_de_rama(self):
        r = self.repo("tag"); self.git(r, "tag", "main"); self.commit(r); rc, f = self.terminar(r); self.assertEqual((rc, f[0]["estado"], list(self.refs("tag"))), (0, "github", ["refs/heads/main"]))
        r = self.repo("u2028"); self.git(r, "switch", "-qc", "a\u2028b"); h = self.commit(r); rc, f = self.correr("respaldar", "--repo", r); self.assertEqual((rc, self.refs("u2028").get("refs/respaldo/m1/a\u2028b")), (0, h), self.salida)


class TerceraRonda(Base):
    def test_otro_puerto_o_un_punto_final_no_enganan(self):
        m = SegundaRonda.modulo(self)
        for u, r in (("https://github.com/Yo/X.git", "yo/x"), ("https://github.com:443/yo/x", "yo/x"), ("ssh://git@ssh.github.com:443/yo/x.git", "yo/x"), ("https://github.com./yo/x.git", "yo/x"), ("git@github.com:yo/x", "yo/x"),
                     ("ssh://git@github.com:2222/yo/x.git", None), ("https://github.com:8443/yo/x.git", None), ("https://github.com.mio.net/yo/x.git", None), ("https://otro.com/github.com/yo/x", None), ("/disco/yo/x.git", None), ("file:///disco/yo/x.git", None)):
            with self.subTest(u): self.assertEqual(m.de_github(u), r)

    def test_un_alias_que_solo_conoce_el_ssh_del_repo(self):
        n = "alias-repo"; r = self.repo(n, privado=False); u = f"git@github-cuenta:yo/{n}.git"; ssh = SegundaRonda.ejecutable(self, "ssh-del-repo", "#!/bin/sh\necho hostname github.com\n")
        self.git(r, "config", "core.sshCommand", f"'{ssh}' -F otro.conf"); self.git(r, "config", f"url.file://{self.bare(n)}.insteadOf", u); self.git(r, "remote", "set-url", "origin", u); self.git(r, "config", "kit-chema.respaldo", "true")
        self.commit(r); self.terminar(r); self.assertEqual(list(self.refs(n)), ["refs/heads/main"]); self.commit(r)
        self.git(r, "config", "--unset", f"url.file://{self.bare(n)}.insteadOf"); m = SegundaRonda.modulo(self); os.environ["HOME"], antes = self.env["HOME"], os.environ["HOME"]
        try: self.assertEqual(m.Deposito(r)._donde, (f"yo/{n}", False))
        finally: os.environ["HOME"] = antes

    def test_el_respaldo_no_corre_el_pre_push_y_la_rama_si(self):
        r = self.repo("ganchos"); g = os.path.join(r, ".git", "hooks", "pre-push"); self.escribir(r, "sin-commit.txt", "NO PERDER\n")
        with open(g, "w") as f: f.write(f'#!/bin/sh\nrm -f "{r}/sin-commit.txt"\nexit 1\n')
        os.chmod(g, 0o755); self.git(r, "switch", "-qc", "x"); h = self.commit(r); rc, _ = self.correr("respaldar", "--repo", r)
        self.assertEqual((rc, self.refs("ganchos").get("refs/respaldo/m1/x"), os.path.exists(os.path.join(r, "sin-commit.txt"))), (0, h, True))
        self.git(r, "switch", "-q", "main"); base = self.refs("ganchos")["refs/heads/main"]; self.commit(r); rc, f = self.terminar(r)
        self.assertEqual((f[0]["estado"], self.refs("ganchos")["refs/heads/main"]), ("respaldo", base), "a la rama no se le salta su candado")

    def test_papeleo_preparado_a_medias_detiene_antes_de_escribir(self):
        r = self.repo("medias"); self.commit(r, "DECISIONES.md", "uno\n"); self.escribir(r, "DECISIONES.md", "preparada\n"); self.git(r, "add", "DECISIONES.md"); self.escribir(r, "DECISIONES.md", "de trabajo\n")
        h = self.git(r, "rev-parse", "HEAD"); rc, _ = self.terminar(r); self.assertEqual((rc, self.git(r, "rev-parse", "HEAD"), self.git(r, "show", ":DECISIONES.md"), self.git(r, "status", "--porcelain")), (2, h, "preparada", "MM DECISIONES.md"))

    def test_ni_con_push_default_upstream_se_va_a_main(self):
        r = self.repo("ups"); base = self.refs("ups"); self.git(r, "config", "push.default", "upstream"); self.git(r, "switch", "-q", "-c", "feature", "origin/main"); self.commit(r); self.terminar(r); self.assertEqual(self.refs("ups")["refs/heads/main"], base["refs/heads/main"])

    def test_un_repo_que_se_comparte_despues_de_respaldar_pide_atencion(self):
        r = self.repo("se-comparte"); self.commit(r); self.correr("respaldar", "--repo", r); self.gh["repos/yo/se-comparte/collaborators"].append({"login": "otra"})
        rc, f = self.correr("estado", "--repo", r); self.assertEqual((rc, f[0]["atender"]), (1, True)); self.assertIn("se comparte con 1", f[0]["razon"])


class CuartaRonda(Base):
    def otra_maquina(self, nombre):
        self.git(self.bare(nombre), "symbolic-ref", "HEAD", "refs/heads/main"); b = os.path.join(self.t, "repos", nombre + "-b"); self.git(None, "clone", "-q", f"https://github.com/yo/{nombre}.git", b); return b

    def test_lo_purgado_no_vuelve_desde_la_segunda_computadora(self):
        for i, orden in enumerate(("respaldar", "terminar", "fetch")):
            with self.subTest(orden):
                n = f"purga{i}"; a = self.repo(n); base = self.git(a, "rev-parse", "HEAD"); self.commit(a, "nomina.csv", "privado\n"); self.git(a, "push", "-q"); b = self.otra_maquina(n)
                self.git(a, "reset", "-q", "--hard", base); self.git(a, "push", "-qf")
                if orden == "fetch": self.git(b, "fetch", "-q")
                rc, f = self.terminar(b) if orden == "terminar" else self.correr("respaldar", "--repo", b)
                self.assertEqual((rc, f[0]["atender"], self.refs(n)), (1, True, {"refs/heads/main": base}))

    def test_reescribir_una_rama_apilada_no_deja_sin_respaldo_a_la_de_encima(self):
        r = self.repo("apiladas"); self.git(r, "switch", "-qc", "x"); self.commit(r); self.git(r, "push", "-q", "-u", "origin", "x"); self.git(r, "switch", "-qc", "y"); h = self.commit(r, "nuevo.py")
        self.git(r, "switch", "-q", "x"); self.git(r, "commit", "-q", "--amend", "-m", "mejor"); self.git(r, "push", "-qf"); rc, _ = self.correr("respaldar", "--repo", r); self.assertEqual((rc, self.refs("apiladas").get("refs/respaldo/m1/y")), (0, h))

    def test_una_sesion_que_no_nombra_rutas_cuenta_su_carpeta(self):
        r = self.repo("ses"); h = self.commit(r); d = {"command": "git add -A && git commit -m x"}
        for i, fila in enumerate(([{"type": "session", "timestamp": "2020-01-01T00:00:00Z", "cwd": r}, {"message": {"role": "assistant", "content": [{"type": "toolCall", "name": "bash", "arguments": d}]}}],
                                  [{"type": "assistant", "cwd": r, "message": {"content": [{"type": "tool_use", "name": "Bash", "input": d}]}}])):
            self.escribir(self.t, "s.jsonl", "\n".join(map(json.dumps, fila))); rc, f = self.correr("salir", "--sesion", os.path.join(self.t, "s.jsonl")); self.assertEqual((rc, [x["repo"] for x in f], self.refs("ses").get("refs/respaldo/m1/main")), (0, [r], h), i)
        self.escribir(self.t, "s.jsonl", ""); _, t = self.correr("salir", "--sesion", os.path.join(self.t, "s.jsonl"), tabla=True); self.assertNotIn("a salvo", t)

    def test_varios_cierres_a_la_vez_sobre_el_mismo_vault(self):
        v = self.repo("vault"); ps = [self.repo(f"pr{i}") for i in range(3)]
        with open(self.env["GH_DATOS"], "w") as f: json.dump(self.gh, f)
        for k in range(4):
            q = []
            for i, p in enumerate(ps):
                self.escribir(v, f"n{i}-{k}.md", f"Estado al {HOY}: v\n"); self.escribir(self.t, f"b{i}", BORRADOR.format(f"c{k}").split("Vault:")[0])
                q.append(subprocess.Popen([sys.executable, PROGRAMA, "terminar", p, "--borrador", f"{self.t}/b{i}", "--repo", p, "--nota", f"n{i}-{k}.md"], env=self.env, cwd=self.t, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
            for p in q: salida = p.communicate()[0]; self.assertIn(p.returncode, (0, 1), salida)
            self.assertEqual(self.git(v, "status", "--porcelain"), "")

    def test_no_deshace_el_commit_de_otra_sesion(self):
        r = self.repo("ajeno-seguido"); real = shutil.which("git"); g = pathlib.Path(self.t, "bin", "git")
        g.write_text(f"""#!/bin/sh
"{real}" "$@"; rc=$?
case " $* " in *" commit "*) if [ ! -e "{self.t}/ya" ]; then touch "{self.t}/ya"; echo x > "{r}/otra.py"; "{real}" -C "{r}" add otra.py; "{real}" -C "{r}" commit -qm ajeno; fi;; esac
exit $rc
"""); g.chmod(0o755); rc, _ = self.terminar(r); self.assertEqual((rc, self.git(r, "log", "-2", "--format=%s").split("\n"), self.git(r, "status", "--porcelain")), (0, ["ajeno", f"Cierre {HOY}: listo"], ""))

    def test_un_archivo_que_github_no_acepta_se_aparta_sin_mandarlo(self):
        r = self.repo("pesado"); cuenta = os.path.join(self.t, "n"); g = os.path.join(self.bare("pesado"), "hooks", "pre-receive")
        with open(g, "w") as f: f.write(f'#!/bin/sh\necho x >> "{cuenta}"\n')
        os.chmod(g, 0o755); self.git(r, "switch", "-qc", "buena"); h = self.commit(r); self.git(r, "switch", "-qc", "mala", "main")
        with open(os.path.join(r, "video.bin"), "wb") as f: f.truncate(100_000_001)
        self.git(r, "add", "-A"); self.git(r, "commit", "-qm", "video"); rc, f = self.correr("respaldar", "--repo", r)
        self.assertEqual((rc, self.refs("pesado").get("refs/respaldo/m1/buena"), pathlib.Path(cuenta).read_text().count("x")), (1, h, 1)); self.assertIn("100 MB", f[0]["razon"])

    def test_con_lfs_no_respalda_sin_permiso(self):
        r = self.repo("lfs"); self.git(None, "config", "--global", "filter.lfs.clean", "cat"); self.commit(r, ".gitattributes", "*.sql filter=lfs -text\n"); rc, f = self.correr("respaldar", "--repo", r)
        self.assertEqual((rc, list(self.refs("lfs"))), (1, ["refs/heads/main"])); self.assertIn("LFS", f[0]["razon"])


class QuintaRonda(Base):
    def test_lfs_en_una_subcarpeta_o_en_otra_rama(self):
        self.git(None, "config", "--global", "filter.lfs.clean", "cat"); r = self.repo("lfs-sub"); os.makedirs(os.path.join(r, "sub")); self.commit(r, "sub/.gitattributes", "*.bin filter=lfs -text\n")
        rc, f = self.correr("respaldar", "--repo", r); self.assertEqual((rc, list(self.refs("lfs-sub"))), (1, ["refs/heads/main"])); self.assertIn("LFS", f[0]["razon"])
        r = self.repo("lfs-rama"); self.commit(r); g = os.path.join(r, ".git", "lfs", "objects", "aa", "bb"); os.makedirs(g); self.escribir(g, "aabb", "el archivo grande")
        rc, f = self.correr("respaldar", "--repo", r); self.assertEqual((rc, list(self.refs("lfs-rama"))), (1, ["refs/heads/main"])); self.assertIn("LFS", f[0]["razon"])

    def test_con_respaldos_y_github_callado_no_dice_a_salvo(self):
        r = self.repo("callado"); self.commit(r); self.assertEqual(self.correr("respaldar", "--repo", r)[0], 0)
        gh = os.path.join(self.t, "bin", "gh"); os.rename(gh, gh + "-antes"); SegundaRonda.ejecutable(self, "gh", "#!/bin/sh\nexit 4\n")
        for orden in ("estado", "respaldar"):
            rc, f = self.correr(orden, "--repo", r); self.assertEqual((rc, f[0]["estado"]), (3, "sin-comprobar")); self.assertIn("quién ve este repositorio", f[0]["razon"])

    def test_leer_los_objetos_tiene_plazo(self):
        import shutil as s
        r = self.repo("dormido"); h = self.commit(r); m = SegundaRonda.modulo(self); m.PLAZO = 1; de_verdad = s.which("git")
        SegundaRonda.ejecutable(self, "git", f'#!/bin/sh\ncase " $* " in *" cat-file --batch "*) exec sleep 60;; esac\nexec {de_verdad} "$@"\n')
        antes, os.environ["PATH"] = os.environ["PATH"], os.path.join(self.t, "bin") + os.pathsep + os.environ["PATH"]; t = time.monotonic()
        try:
            with self.assertRaises(RuntimeError): list(m.Deposito(r).contenido([h]))
        finally: os.environ["PATH"] = antes; os.remove(os.path.join(self.t, "bin", "git"))
        self.assertLess(time.monotonic() - t, 20)


class SextaRonda(Base):
    """El ataque a lo que se agregó después de la quinta: qué sube a su rama, de qué sesión, y con qué razón."""

    def viejo(self, r, *a):
        f = dict(GIT_COMMITTER_DATE="2021-01-01T12:00:00Z", GIT_AUTHOR_DATE="2021-01-01T12:00:00Z"); self.env.update(f); h = self.commit(r, *a)
        for k in f: del self.env[k]
        return h

    def cerrar(self, p, *tocados, extra=(), inicio="2020-01-01T00:00:00Z", **env):
        rc, f = self.correr("terminar", p, "--borrador", "-", "--sesion", Salir.sesion(self, *tocados, inicio=inicio), *extra, entrada=BORRADOR.format("x"), **env); return rc, {os.path.basename(x["repo"]): x for x in f}

    def test_a_su_rama_solo_va_lo_que_se_nombra(self):
        for i, jalar in enumerate((["--rebase"], ["--no-rebase", "--no-edit"], None)):   # `pull` reescribe o fusiona lo que otra sesión dejó a medias
            n = f"equipo{i}"; p, r = self.repo(f"p{i}"), self.repo(n, gente=("yo", "otra")); self.viejo(r, "a-medias.txt", "x\n"); Terminar.ajeno(self, n, "colega.txt")
            if jalar: self.git(r, "pull", "-q", *jalar)
            antes = self.refs(n); rc, f = self.cerrar(p, r); self.assertEqual((rc, f[n]["estado"], self.refs(n), f[f"p{i}"]["estado"]), (1, "solo-aqui", antes, "github"))
        p, r, x = self.repo("p"), self.repo("mio"), self.repo("consultado"); h, v, b = self.commit(r), self.viejo(x, "v.txt", "x\n"), self.refs("consultado")["refs/heads/main"]
        rc, f = self.cerrar(p, r, x, extra=("--repo", r)); self.assertEqual((rc, self.refs("mio"), self.refs("consultado")), (0, {"refs/heads/main": h}, {"refs/heads/main": b, "refs/respaldo/m1/main": v}))
        self.assertIn("nómbrala con --repo", f["consultado"]["razon"])

    def test_no_adivina_la_sesion(self):
        p, mio, otro = self.repo("p"), self.repo("mio"), self.repo("otro"); h, o = self.commit(mio), self.refs("otro"); self.commit(otro)
        for n, r in (("mia", mio), ("ajena", otro)):                # la otra sesión escribió después
            c = os.path.join(self.env["HOME"], ".claude", "projects", "-" + n); os.makedirs(c); self.escribir(c, n + ".jsonl", json.dumps({"type": "assistant", "cwd": r, "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "git log"}}]}}))
        rc, f = self.correr("terminar", p, "--borrador", "-", entrada=BORRADOR.format("x"), CLAUDECODE="1", CLAUDE_CODE_SESSION_ID="mia")
        self.assertEqual((rc, sorted(os.path.basename(x["repo"]) for x in f), self.refs("mio")["refs/respaldo/m1/main"], self.refs("otro")), (0, ["mio", "p"], h, o))
        self.terminar(p, "z"); self.assertIn("no encontré el registro", self.salida, "aunque se nombre un --repo")
        for env in ({"CLAUDECODE": "1"}, {"CLAUDE_CODE_SESSION_ID": "no-existe"}, {}):
            rc, t = self.correr("terminar", p, "--borrador", "-", entrada=BORRADOR.format("y"), tabla=True, **env); self.assertIn("no encontré el registro de esta sesión", t); self.assertNotIn("otro", t)

    def test_la_razon_es_la_de_verdad(self):
        p, r = self.repo("p"), self.repo("clave"); self.viejo(r, "k.txt", LLAVE + "\n"); solo_mirar = "2090-01-01T00:00:00Z"
        self.assertIn("parece traer una clave", self.cerrar(p, r, inicio=solo_mirar)[1]["clave"]["razon"])
        a = self.repo("purga"); base = self.git(a, "rev-parse", "HEAD"); self.viejo(a, "nomina.csv", "privado\n"); self.git(a, "push", "-q"); self.git(self.bare("purga"), "symbolic-ref", "HEAD", "refs/heads/main")
        b = os.path.join(self.t, "repos", "purga-b"); self.git(None, "clone", "-q", "https://github.com/yo/purga.git", b); self.git(a, "reset", "-q", "--hard", base); self.git(a, "push", "-qf")
        self.assertIn("ya no tiene", self.cerrar(p, b, inicio=solo_mirar)[1]["purga-b"]["razon"])
        s = self.repo("sin-remoto"); self.git(s, "remote", "remove", "origin"); self.commit(s); self.assertIn("no tiene repositorio", self.cerrar(p, s, inicio=solo_mirar)[1]["sin-remoto"]["razon"])

    def test_un_respaldo_a_la_vista_se_dice_aunque_aqui_no_haya_permiso(self):
        r = self.repo("sc"); self.commit(r); self.correr("respaldar", "--repo", r); self.gh["repos/yo/sc/collaborators"].append({"login": "otra"})
        self.git(None, "config", "--global", "--unset", "kit-chema.subir"); rc, f = self.correr("estado", "--repo", r); self.assertEqual((rc, f[0]["atender"]), (1, True)); self.assertIn("se comparte con 1", f[0]["razon"])
        self.gh["repos/yo/sc/collaborators"] = None; rc, f = self.correr("estado", "--repo", r); self.assertEqual((rc, f[0]["estado"]), (3, "sin-comprobar"))

    def test_lfs_tampoco_va_a_la_rama_sin_permiso(self):
        r = self.repo("lfs"); self.escribir(r, ".git/lfs/objects/aa/bb/aabb", LLAVE); g = os.path.join(r, ".git", "hooks", "pre-push"); self.escribir(r, ".git/hooks/pre-push", f"#!/bin/sh\ntouch '{self.t}/subio'\n"); os.chmod(g, 0o755)
        antes = self.refs("lfs"); self.commit(r); rc, f = self.terminar(r); self.assertEqual((rc, self.refs("lfs"), os.path.exists(os.path.join(self.t, "subio"))), (1, antes, False)); self.assertIn("LFS", f[0]["razon"])

    def test_no_subir_puesto_en_una_sola_copia_de_trabajo(self):
        r = self.repo("wt"); w = os.path.join(self.t, "repos", "wt-b"); self.git(r, "config", "extensions.worktreeConfig", "true"); self.git(r, "worktree", "add", "-q", "-b", "b", w)
        self.git(w, "config", "--worktree", "kit-chema.subir", "false"); self.commit(w); antes = self.refs("wt"); self.correr("respaldar", "--repo", r); self.assertEqual(self.refs("wt"), antes)


class OctavaRonda(Base):
    """Ataque completo a la versión ya instalada, con dos familias de modelo. Repone la tercera ronda, cuyo informe se leyó antes de que terminara de escribirse."""
    SK = "sk-" + "A1b2C3d4E5f6G7h8I9j0K1l2M3"

    def crudo(self, r, archivo, datos): pathlib.Path(r, archivo).write_bytes(datos); self.git(r, "add", "-A"); self.git(r, "commit", "-qm", archivo); return self.git(r, "rev-parse", "HEAD")

    def avisos(self):
        ruta = os.path.join(self.t, "avisos"); t = pathlib.Path(ruta).read_text() if os.path.exists(ruta) else ""
        if t: os.remove(ruta)
        return t

    # ── que no salga lo que no debe
    def test_una_llave_pegada_a_un_byte_raro(self):
        casos = {"cp1252": b"clave: \x93%s\x94\r\n", "terminal": b"\x1b[32m%s\x1b[0m\n", "json": b'{"a":"\\u0022%s"}\n'}
        for n, forma in casos.items():
            with self.subTest(n):
                r = self.repo(n); antes = self.refs(n); self.crudo(r, "nota.txt", forma % self.SK.encode()); rc, f = self.correr("respaldar", "--repo", r)
                self.assertEqual((rc, self.refs(n)), (1, antes)); self.assertIn("parece traer una clave", f[0]["razon"])
        r = self.repo("utf16"); antes = self.refs("utf16"); self.crudo(r, "nota.txt", b"\xff\xfe" + (self.SK + "\r\n").encode("utf-16-le")); rc, f = self.correr("respaldar", "--repo", r); self.assertEqual((rc, self.refs("utf16")), (1, antes)); self.assertIn("parece traer una clave", f[0]["razon"])

    def test_en_segundo_plano_solo_sube_lo_que_se_cerro(self):
        self.env["SELLO_REVISOR"] = """echo '{"resumen":"ok","hallazgos":[],"previos":[],"no_verificable":[]}'"""
        SegundaRonda.ejecutable(self, "git", f'#!/bin/sh\ncase " $* " in *" ls-remote "*) sleep 1.5;; esac\nexec {shutil.which("git")} "$@"\n')   # la ventana en que otro commit se cuela
        SegundaRonda.ejecutable(self, "notify-send", f'#!/bin/sh\necho "$@" >> "{self.t}/avisos"\n')
        for n, orden in (("rama", ("switch", "-qc", "otra")), ("commit", None)):
            with self.subTest(n):
                r = self.repo(n); self.git(r, "push", "-q", "origin", "main:otra"); self.git(r, "config", "kit-chema.gate", "true"); self.git(r, "config", "kit-chema.pruebas", "true"); antes = self.refs(n)
                rc, f = self.terminar(r); self.assertEqual(f[0]["estado"], "revision"); h = self.git(r, "rev-parse", "HEAD")
                if orden: self.git(r, *orden)
                nuevo = self.commit(r, "a-medias.py"); t = ""
                for _ in range(150):
                    t += self.avisos()
                    if t: break
                    time.sleep(0.2)
                hoy = self.refs(n); self.assertEqual({k: hoy[k] for k in antes}, antes, "no sube nada que no se cerró"); self.assertIn("después del cierre", t); self.assertIn(nuevo, hoy.values(), "pero lo nuevo sí queda respaldado")

    def test_lo_purgado_tampoco_vuelve_desde_una_rama_que_salio_de_en_medio(self):
        r = self.repo("purga3"); base = self.git(r, "rev-parse", "HEAD"); self.git(r, "push", "-q", "origin", "main:y"); self.commit(r, "nomina.csv", "privado\n"); medio = self.commit(r, "b"); self.commit(r, "c"); self.git(r, "push", "-q")
        self.git(r, "switch", "-qc", "y", medio); self.commit(r, "mio"); self.git(self.bare("purga3"), "update-ref", "refs/heads/main", base); antes = self.refs("purga3")
        for orden in (lambda: self.correr("respaldar", "--repo", r), lambda: self.terminar(r)):
            rc, f = orden(); self.assertEqual((rc, self.refs("purga3")), (1, antes)); self.assertIn("ya no tiene", f[0]["razon"])

    def test_marcas_puestas_en_una_sola_copia_de_trabajo(self):
        for clave, valor in (("kit-chema.respaldo", "false"), ("kit-chema.gate", "true")):
            with self.subTest(clave):
                n = clave[-4:]; r = self.repo(n); w = os.path.join(self.t, "repos", n + "-b"); self.git(r, "push", "-q", "origin", "main:lado"); self.git(r, "config", "extensions.worktreeConfig", "true")
                self.git(r, "worktree", "add", "-q", "-b", "lado", w); self.git(w, "config", "--worktree", clave, valor); self.git(r, "config", "kit-chema.pruebas", "false"); h = self.commit(w); antes = self.refs(n)["refs/heads/lado"]
                self.correr("terminar", r, "--borrador", "-", "--repo", r, "--repo", w, "--esperar", entrada=BORRADOR.format("x")); hoy = self.refs(n)
                if clave.endswith("gate"): self.assertEqual(hoy["refs/heads/lado"], antes, "con pruebas rojas no sube, sin importar qué copia se mire primero")
                else: self.commit(w); self.correr("respaldar", "--repo", r, "--repo", w); self.assertFalse([k for k in self.refs(n) if "respaldo" in k])

    def test_el_transporte_se_pregunta_tambien_a_git_ssh(self):
        otro = SegundaRonda.ejecutable(self, "ssh-otro", "#!/bin/sh\necho hostname otra-parte.example\n"); r = self.repo("transporte"); self.git(r, "remote", "set-url", "origin", "git@github.com:yo/transporte.git"); m = SegundaRonda.modulo(self)
        os.environ["GIT_SSH"] = otro
        try: self.assertEqual(m.Deposito(r)._donde[0], None)
        finally: del os.environ["GIT_SSH"]

    # ── que no se pierda trabajo
    def test_papeleo_que_falta_en_el_disco_no_se_guarda_como_borrado(self):
        r = self.repo("faltan"); self.escribir(r, "docs/bitacora.md", "historia\n" * 30); self.commit(r, "DECISIONES.md", "d\n" * 5); self.escribir(r, "CONTINUAR.md", "# C\n\n## Dónde vamos\nviejo\n"); self.git(r, "add", "-A"); self.git(r, "commit", "-qm", "p")
        for falta in ("docs/bitacora.md", "DECISIONES.md", "CONTINUAR.md"):
            os.remove(os.path.join(r, falta)); h = self.git(r, "rev-parse", "HEAD"); rc, _ = self.terminar(r); self.assertEqual((rc, self.git(r, "rev-parse", "HEAD")), (2, h), falta); self.assertIn(falta, self.salida); self.git(r, "checkout", "-q", "--", falta)
        self.assertEqual(self.git(r, "status", "--porcelain"), "")

    def test_la_rotacion_no_pierde_comentarios(self):
        r = self.repo("coment"); viejo = "# CONTINUAR — x\n\n## Cómo retomar\n```bash\n# OJO: con --seed 42 o diverge\npython x\n```\n<!-- PENDIENTE: llamar al proveedor -->\n<!-- nota\nabierta\n-->\n<!-- cerrado --> <!-- otra abierta\nx\n-->\n"
        self.escribir(r, "CONTINUAR.md", viejo); self.terminar(r); b = pathlib.Path(r, "docs", "bitacora.md").read_text()
        for x in ("# OJO: con --seed 42 o diverge", "<!-- PENDIENTE: llamar al proveedor -->", "<!-- nota", "abierta", "-->"): self.assertIn(x, b)
        self.assertNotIn("# CONTINUAR — x", b, "el título sí se queda fuera"); self.assertNotRegex(b.split("\n", 1)[1], r"(?m)^(?! {4}) *(# |.*<!--(?!.*-->))", "nada de títulos ni comentarios abiertos que escondan el resto")

    def test_un_gancho_que_deja_algo_corriendo_no_cuelga_el_cierre(self):
        r = self.repo("fondo"); g = os.path.join(r, ".git", "hooks", "post-commit"); self.escribir(r, ".git/hooks/post-commit", "#!/bin/sh\nsleep 45 &\n"); os.chmod(g, 0o755); t = time.monotonic(); rc, f = self.terminar(r)
        self.assertEqual((rc, f[0]["estado"]), (0, "github")); self.assertLess(time.monotonic() - t, 30)

    def test_no_cierra_fuera_de_una_rama(self):
        r = self.repo("fuera"); self.git(r, "switch", "-q", "--detach"); h = self.git(r, "rev-parse", "HEAD"); rc, _ = self.terminar(r)
        self.assertEqual((rc, self.git(r, "rev-parse", "HEAD"), self.git(r, "status", "--porcelain")), (2, h, "")); self.assertIn("git switch", self.salida)

    # ── que no diga «a salvo» sin estarlo
    def test_papeleo_que_git_no_guarda(self):
        r = self.repo("enlace"); os.symlink(os.path.join(self.t, "repos"), os.path.join(self.t, "atajo")); rc, f = self.correr("terminar", os.path.join(self.t, "atajo", "enlace"), "--borrador", "-", entrada=BORRADOR.format("x"))
        self.assertEqual((rc, self.git(r, "status", "--porcelain"), self.git(self.bare("enlace"), "log", "-1", "--format=%s", "main")), (0, "", f"Cierre {HOY}: x"), "por un enlace se guarda igual")
        r = self.repo("cont-fuera"); self.escribir(self.t, "fuera.md", "# x\n"); os.symlink(os.path.join(self.t, "fuera.md"), os.path.join(r, "CONTINUAR.md")); self.git(r, "add", "-A"); self.git(r, "commit", "-qm", "e")
        rc, f = self.terminar(r, "NUEVO"); self.assertEqual((rc, f[0]["ignorados"]), (1, ["CONTINUAR.md"]))
        r = self.repo("docs-fuera"); os.mkdir(os.path.join(self.t, "docs-de-otro")); os.symlink(os.path.join(self.t, "docs-de-otro"), os.path.join(r, "docs")); self.escribir(r, "CONTINUAR.md", "# C\n\n## Dónde vamos\nviejo\n"); self.git(r, "add", "-A"); self.git(r, "commit", "-qm", "e")
        rc, f = self.terminar(r); self.assertEqual((rc, f[0]["ignorados"]), (1, ["docs/bitacora.md"])); self.assertIn("viejo", pathlib.Path(self.t, "docs-de-otro", "bitacora.md").read_text())
        r = self.repo("no-se-ve"); self.terminar(r, "uno"); self.git(r, "update-index", "--skip-worktree", "CONTINUAR.md"); rc, f = self.terminar(r, "dos"); self.assertEqual((rc, f[0]["ignorados"]), (1, ["CONTINUAR.md"]))
        r = self.repo("enlace-interno"); self.escribir(r, "real.md", "# x\n"); os.symlink("real.md", os.path.join(r, "CONTINUAR.md")); self.escribir(r, ".gitignore", "real.md\n"); self.git(r, "add", "-A"); self.git(r, "commit", "-qm", "e"); self.git(r, "push", "-q")
        _, t = self.correr("estado", "--repo", r, tabla=True); self.assertIn("CONTINUAR.md: git no lo guarda", t); self.assertNotIn("Todo a salvo", t)
        r = self.repo("ficha-comun"); os.symlink(os.path.join(self.t, "fuera.md"), os.path.join(r, "CLAUDE.md")); self.git(r, "add", "-A"); self.git(r, "commit", "-qm", "e"); rc, f = self.terminar(r); self.assertEqual((rc, f[0]["ignorados"]), (0, ["CLAUDE.md"]), "se dice, y no impide cerrar: el cierre no escribe ahí")

    def test_al_salir_avisa_una_vez_al_dia_si_no_pudo_comprobar(self):
        SegundaRonda.ejecutable(self, "notify-send", f'#!/bin/sh\necho "$@" >> "{self.t}/avisos"\n'); r = self.repo("mudo"); self.commit(r); s = Salir.sesion(self, r); gh = pathlib.Path(self.t, "bin", "gh"); bueno = gh.read_text()
        gh.write_text("#!/bin/sh\nexit 4\n"); self.correr("salir", "--sesion", s); t = self.avisos(); self.assertIn("mudo", t); self.assertIn("gh auth status", t)
        self.correr("salir", "--sesion", s); self.assertEqual(self.avisos(), "", "una vez al día"); gh.write_text(bueno)
        shutil.rmtree(os.path.join(self.t, "estado")); os.rename(self.bare("mudo"), os.path.join(self.t, "x")); self.correr("salir", "--sesion", s); self.assertIn("mudo", self.avisos())

    def test_el_aviso_de_salir_no_calla_ni_alarma_de_mas(self):
        gh = pathlib.Path(self.t, "bin", "gh"); a, b, c = self.repo("rama"), self.repo("local"), self.repo("tercero"); aviso = f'#!/bin/sh\necho "$@" >> "{self.t}/avisos"\n'
        self.git(a, "switch", "-qc", "tema"); self.commit(a); self.git(a, "switch", "-q", "main"); self.git(b, "config", "kit-chema.solo-local", "true"); os.rename(self.bare("local"), os.path.join(self.t, "x")); self.commit(c); gh.write_text("#!/bin/sh\nexit 4\n")
        SegundaRonda.ejecutable(self, "notify-send", aviso); self.correr("salir", "--sesion", Salir.sesion(self, b)); self.assertEqual(self.avisos(), "", "ese nunca se iba a respaldar")
        SegundaRonda.ejecutable(self, "notify-send", "#!/bin/sh\nexit 1\n"); self.correr("salir", "--sesion", Salir.sesion(self, a)); SegundaRonda.ejecutable(self, "notify-send", aviso)
        self.correr("salir", "--sesion", Salir.sesion(self, a)); t = self.avisos(); self.assertIn("rama", t, "lo que falta está en otra rama, y el aviso anterior no salió"); self.assertIn("no pude comprobar", t)
        self.correr("salir", "--sesion", Salir.sesion(self, a, c)); t = self.avisos(); self.assertIn("tercero", t, "uno no tapa a otro"); self.assertNotIn("rama", t)

    def test_una_copia_de_trabajo_borrada_a_mano_no_apaga_el_respaldo(self):
        r = self.repo("borrada"); w = os.path.join(self.t, "repos", "borrada-b"); self.git(r, "config", "extensions.worktreeConfig", "true"); self.git(r, "worktree", "add", "-q", "-b", "w", w); shutil.rmtree(w); h = self.commit(r)
        self.assertEqual((self.correr("respaldar", "--repo", r)[0], self.refs("borrada")["refs/respaldo/m1/main"]), (0, h))

    # ── que uno no detenga a los demás, y que la razón sirva
    def test_candado_tomado_archivado_y_razones(self):
        import fcntl
        r, sano = self.repo("tomado"), self.repo("sano"); self.commit(r); h = self.commit(sano); os.makedirs(os.path.join(r, ".git", "kit-chema")); m = SegundaRonda.modulo(self); m.ESPERA = 1
        with open(os.path.join(r, ".git", "kit-chema", "cierre.lock"), "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX); t = time.monotonic()
            with self.assertRaises(RuntimeError): m.candado(os.path.join(r, ".git")).__enter__()
            self.assertLess(time.monotonic() - t, 10)
        with open(os.path.join(r, ".git", "kit-chema", "papeleo.lock"), "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX); lento = os.path.join(self.t, "cierre-1s.py"); pathlib.Path(lento).write_text(pathlib.Path(PROGRAMA).read_text().replace("ESPERA = 600, 900", "ESPERA = 600, 1").replace('os.path.dirname(os.path.realpath(__file__))', repr(os.path.dirname(PROGRAMA)), 1))
            p = subprocess.run([sys.executable, lento, "terminar", r, "--borrador", "-", "--repo", r], env=self.env, input=BORRADOR.format("x"), capture_output=True, text=True, timeout=60); self.assertEqual(p.returncode, 2, p.stderr); self.assertIn("✗ otro cierre tiene tomado", p.stderr)
        a = self.repo("archivado"); self.gh["repos/yo/archivado"]["archived"] = True; antes = self.refs("archivado"); self.commit(a); rc, f = self.correr("respaldar", "--repo", a); self.assertEqual((self.refs("archivado"), f[0]["atender"]), (antes, True)); self.assertIn("archivado", f[0]["razon"])
        p = subprocess.CompletedProcess([], 128, "", "ssh: Could not resolve hostname github.com: Name or service not known\nfatal: Could not read from remote repository.\n\nPlease make sure you have the correct access rights\nand the repository exists.\n")
        self.assertIn("Could not resolve hostname", m.que_dijo(p))
        self.git(None, "config", "--global", "log.showSignature", "true"); self.assertEqual(self.terminar(sano)[0], 0)


class PrimeraCorridaReal(Base):
    def test_un_respaldo_a_la_vista_no_invita_a_borrarlo(self):
        """El permiso vive en cada máquina: en la segunda, el aviso recomendaba borrar lo que la persona acababa de aceptar en la primera."""
        r = self.repo("dos-maquinas"); self.commit(r); self.correr("respaldar", "--repo", r); self.gh["repos/yo/dos-maquinas/collaborators"].append({"login": "otra"})
        razon = self.correr("estado", "--repo", r, KIT_MAQUINA="m2")[1][0]["razon"]; self.assertIn("kit-chema.respaldo true", razon); self.assertIn("única copia", razon); self.assertNotIn("--delete", razon)
        self.gh["repos/yo/dos-maquinas"]["private"] = False; razon = self.correr("estado", "--repo", r)[1][0]["razon"]; self.assertIn("PÚBLICO", razon); self.assertNotIn("respaldo true", razon)

    def test_los_bloques_del_comando_corren_tal_cual(self):
        """Cada orden del agente abre un shell nuevo: un bloque no puede usar una variable que definió otro."""
        r, casa = self.repo("comando"), os.path.join(self.env["HOME"], ".claude"); os.makedirs(casa); self.gh["user"] = {"login": "yo"}
        for d in ("scripts", "hooks"): os.symlink(os.path.join(AQUI, "..", d), os.path.join(casa, d))
        bloques = re.findall(r"^```bash\n(.*?)^```", pathlib.Path(AQUI, "..", "commands", "cierre.md").read_text(encoding="utf-8"), re.S | re.M); self.assertEqual(len(bloques), 2)
        with open(self.env["GH_DATOS"], "w") as f: json.dump(self.gh, f)
        for b, espera in zip(bloques, ("1 de 1 comprobados", "Todo a salvo: 1 de 1")):
            for a, x in (("<proyecto>", shlex.quote(r)), (" --nota <ruta/en/el/vault.md>", ""), (" --repo <otro>", ""), ("<el estado>", BORRADOR.format("x"))): b = b.replace(a, x)
            p = subprocess.run(["bash", "-uc", b], env=self.env, cwd=r, capture_output=True, text=True); self.assertIn(espera, p.stdout, p.stderr); self.assertNotRegex(p.stderr, "No such file|unbound")
        self.assertIn("Cierre", self.git(self.bare("comando"), "log", "-1", "--format=%s", "main"))

    def test_dice_por_que_las_otras_ramas_viven_solo_aqui(self):
        r = self.repo("compartido", gente=("yo", "otra")); self.git(r, "switch", "-qc", "x"); self.commit(r); self.git(r, "switch", "-q", "main"); rc, t = self.correr("respaldar", "--repo", r, tabla=True)
        self.assertEqual(rc, 1); self.assertRegex(t, "en GitHub.*1 rama.*solo aquí: se comparte con 1")

    def test_un_head_suelto_en_la_punta_de_una_rama_no_se_respalda_dos_veces(self):
        r = self.repo("doble"); h = self.commit(r); self.git(r, "worktree", "add", "-q", "--detach", os.path.join(self.t, "repos", "revision"), "HEAD"); rc, _ = self.correr("respaldar", "--repo", r)
        self.assertEqual((rc, {k: v for k, v in self.refs("doble").items() if "respaldo" in k}), (0, {"refs/respaldo/m1/main": h}))


class Sesion(Base):
    def test_lee_pi_y_claude_code_con_lineas_rotas(self):
        a, b, c = self.repo("con espacio"), self.repo("dos"), self.repo("tres")
        self.escribir(self.t, "s.jsonl", "\n".join([
            json.dumps({"type": "session", "cwd": os.path.join(self.t, "repos")}), "{rota",
            json.dumps({"message": {"role": "assistant", "content": [{"type": "toolCall", "name": "edit", "arguments": {"path": os.path.join(a, "base.txt")}}]}}),
            json.dumps({"message": {"role": "assistant", "content": [{"type": "toolCall", "name": "bash", "arguments": {"command": "cd dos && git log"}}]}}),
            json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": f"git -C '{c}' status"}}]}}),
            json.dumps({"message": {"role": "user", "content": f"mira {self.t}/repos/no-cuenta"}})]))
        rc, f = self.correr("estado", "--sesion", os.path.join(self.t, "s.jsonl"))
        self.assertEqual((rc, sorted(x["repo"] for x in f)), (0, sorted([a, b, c])))
        self.assertEqual(self.correr("estado", "--sesion", os.path.join(self.t, "no-hay.jsonl"))[0], 2)

    def test_una_carpeta_git_vacia_mas_arriba_no_es_un_repo(self):
        os.mkdir(os.path.join(self.t, ".git")); suelto = os.path.join(self.t, "x.txt"); self.escribir(self.t, "x.txt", "x")
        self.escribir(self.t, "s.jsonl", json.dumps({"message": {"role": "assistant", "content": [{"type": "toolCall", "name": "edit", "arguments": {"path": suelto}}]}}))
        self.assertEqual(self.correr("estado", "--sesion", os.path.join(self.t, "s.jsonl")), (0, []))

    def test_dos_copias_de_trabajo_se_informan_aparte(self):
        r = self.repo("wt"); w = os.path.join(self.t, "repos", "wt-b"); self.git(r, "worktree", "add", "-q", "-b", "b", w); self.commit(w)
        rc, f = self.correr("respaldar", "--repo", r, "--repo", w)
        self.assertEqual((rc, [(x["rama"], x["estado"]) for x in f]), (0, [("main", "github"), ("b", "respaldo")]))


class Salir(Base):
    def sesion(self, *repos, inicio="2020-01-01T00:00:00Z"):
        filas = [{"type": "session", "timestamp": inicio, "cwd": self.t}]
        filas += [{"message": {"role": "assistant", "content": [{"type": "toolCall", "name": "bash", "arguments": {"command": f"git -C '{r}' status"}}]}} for r in repos]
        self.escribir(self.t, "s.jsonl", "\n".join(map(json.dumps, filas))); return os.path.join(self.t, "s.jsonl")

    def test_solo_pide_atencion_cuando_la_persona_puede_hacer_algo(self):
        a, b, c = self.repo("clave"), self.repo("pub", privado=False), self.repo("bien"); self.commit(a, "k.txt", LLAVE + "\n"); self.commit(b); h = self.commit(c)
        _, f = self.correr("salir", "--sesion", self.sesion(a, b, c)); self.assertEqual({os.path.basename(x["repo"]): x["atender"] for x in f}, {"clave": True, "pub": False, "bien": False})
        self.assertEqual(self.refs("bien")["refs/respaldo/m1/main"], h); self.assertNotEqual(self.refs("bien")["refs/heads/main"], h, "al salir no se sube a ninguna rama")


class SinPermiso(Base):
    """Quien instala el kit y no autoriza nada: `/cierre` le sirve igual, y de su máquina no sale nada."""

    def test_no_sube_nada_y_dice_como_autorizarlo(self):
        self.git(None, "config", "--global", "--unset", "kit-chema.subir"); r = self.repo("ajeno"); h = self.refs("ajeno"); self.commit(r)
        for orden in (lambda: self.correr("respaldar", "--repo", r), lambda: self.terminar(r)):
            rc, f = orden(); self.assertEqual((rc, f[0]["estado"], f[0]["atender"], self.refs("ajeno")), (1, "solo-aqui", False, h)); self.assertIn("kit-chema.subir true", f[0]["razon"])
        self.assertTrue(self.git(r, "log", "-1", "--format=%s").startswith("Cierre"), "el cierre sí se guardó")
        self.git(r, "config", "kit-chema.subir", "true"); self.assertEqual(self.correr("respaldar", "--repo", r)[0], 0, "también se puede autorizar un solo repo")


class Terminar(Base):
    def test_commit_solo_papeleo_y_todo_en_el_servidor(self):
        r = self.repo("fin"); self.escribir(r, "codigo.py", "x\n"); self.git(r, "add", "codigo.py"); self.escribir(r, "DECISIONES.md", "d\n")
        rc, f = self.terminar(r)
        self.assertEqual((rc, f[0]["estado"], f[0]["sucios"]), (0, "github", 1), self.salida)
        self.assertEqual(sorted(self.git(r, "show", "--name-only", "--format=", "HEAD").split()), ["CONTINUAR.md", "DECISIONES.md"])
        self.assertEqual(self.git(r, "status", "--porcelain"), "A  codigo.py")
        self.assertEqual(self.refs("fin"), {"refs/heads/main": self.git(r, "rev-parse", "HEAD")})
        with open(os.path.join(r, "CONTINUAR.md"), encoding="utf-8") as g: texto = g.read()
        self.assertRegex(texto.split("\n")[0], rf"cierre {HOY}.*commit [0-9a-f]+ \(rama main\).*cierre limpio: no"); self.assertEqual(texto.count("# CONTINUAR"), 1)

    def test_la_tabla_dice_lo_que_falta_y_por_que(self):
        a, b = self.repo("subido"), self.repo("visible", privado=False); self.commit(b); self.git(b, "mv", "base.txt", "otro.txt")
        rc, t = self.correr("respaldar", "--repo", a, "--repo", b, tabla=True)
        fila = {n: next(l for l in t.splitlines() if n in l) for n in ("subido", "visible")}
        self.assertEqual(rc, 1); self.assertIn("en GitHub", fila["subido"]); self.assertRegex(fila["visible"], r"SOLO AQUÍ.*público.*1 archivo"); self.assertIn("Falta poner a salvo: 1 de 2", t)
        muchos = [self.repo(f"quieto{i}") for i in range(7)]; rc, t = self.correr("estado", *(x for r in [b, *muchos] for x in ("--repo", r)), tabla=True)
        self.assertIn("SOLO AQUÍ", t); self.assertNotIn("quieto3", t); self.assertIn("y 7 más", t)

    def test_proyecto_que_no_existe_o_sin_git(self):
        self.assertEqual(self.correr("terminar", os.path.join(self.t, "nada"), "--borrador", "-", entrada=BORRADOR.format("x"))[0], 2)
        d = os.path.join(self.t, "repos", "notas sueltas"); os.mkdir(d)
        for _ in range(2):
            rc, f = self.correr("terminar", d, "--borrador", "-", entrada=BORRADOR.format("x")); self.assertEqual((rc, f[0]["repo"], f[0]["estado"]), (1, d, "solo-aqui"))
            self.assertEqual(os.listdir(d), ["CONTINUAR.md"], "repetir no rota ni crea nada")

    def test_historial_ajeno_en_el_servidor_no_se_mezcla(self):
        r = self.repo("ajeno"); self.git(r, "switch", "-q", "--orphan", "o"); h = self.commit(r, "z.txt"); self.git(r, "push", "-qf", "origin", "o:main"); self.git(r, "switch", "-q", "main"); self.commit(r)
        rc, f = self.terminar(r); self.assertEqual((rc, f[0]["atender"], self.refs("ajeno"), self.git(r, "log", "--format=%s", "--", "z.txt")), (1, True, {"refs/heads/main": h}, ""))

    def test_repetir_no_hace_nada(self):
        r = self.repo("dos-veces"); self.escribir(r, "pendiente.txt", "x"); self.terminar(r); h = self.git(r, "rev-parse", "HEAD")
        rc, f = self.terminar(r); self.assertEqual((rc, f[0]["estado"], self.git(r, "rev-parse", "HEAD")), (0, "github", h))
        self.commit(r); self.terminar(r); self.assertEqual(self.git(r, "log", "-1", "--format=%s"), f"Cierre {HOY}: listo", "con trabajo nuevo sí")
        self.commit(r); self.terminar(r, "**`test_conv.py`** pasa"); self.assertEqual(self.git(r, "log", "-1", "--format=%s"), f"Cierre {HOY}: test_conv.py pasa")

    def test_contrato_roto_deja_todo_igual(self):
        r = self.repo("roto"); self.terminar(r); h = self.git(r, "rev-parse", "HEAD")
        rc, _ = self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada="# x\n\n## Dónde vamos\nfalta lo demás\n")
        self.assertEqual((rc, self.git(r, "rev-parse", "HEAD"), self.git(r, "status", "--porcelain"), os.path.exists(os.path.join(r, "docs"))), (2, h, "", False))

    def test_clave_en_el_papeleo_no_llega_al_commit(self):
        r = self.repo("papel"); h = self.git(r, "rev-parse", "HEAD"); rc, _ = self.terminar(r, f"la llave es {LLAVE}")
        self.assertEqual((rc, self.git(r, "rev-parse", "HEAD")), (2, h)); self.assertNotIn(LLAVE, self.salida)

    def test_subcarpeta_de_un_repo(self):
        r = self.repo("grande"); p = os.path.join(r, "una", "dos"); os.makedirs(p)
        rc, f = self.correr("terminar", p, "--borrador", "-", "--repo", r, entrada=BORRADOR.format("sub"))
        self.assertEqual((rc, f[0]["estado"], self.git(r, "show", "--name-only", "--format=", "HEAD")), (0, "github", "una/dos/CONTINUAR.md"))

    def ajeno(self, nombre, archivo):
        otro = os.path.join(self.t, "repos", nombre + "-otra"); self.git(None, "clone", "-q", f"https://github.com/yo/{nombre}.git", otro)
        h = self.commit(otro, archivo); self.git(otro, "push", "-q"); return h

    def test_si_el_servidor_avanzo_respalda_y_lo_dice(self):
        r = self.repo("limpio"); alla = self.ajeno("limpio", "ajeno.txt"); self.commit(r, "propio.txt"); rc, f = self.terminar(r); h = self.git(r, "rev-parse", "HEAD")
        self.assertEqual((rc, f[0]["estado"], self.refs("limpio")), (0, "respaldo", {"refs/heads/main": alla, "refs/respaldo/m1/main": h})); self.assertIn("git pull --rebase", f[0]["razon"])
        self.git(r, "pull", "-q", "--rebase"); rc, f = self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=BORRADOR.format("listo"))
        self.assertEqual((rc, f[0]["estado"], self.refs("limpio")), (0, "github", {"refs/heads/main": self.git(r, "rev-parse", "HEAD"), "refs/respaldo/m1/main": h}), "tras integrarlo, sube; el respaldo de antes del rebase no está en ninguna rama y se queda")

    def test_publico_y_rama_sin_par_no_se_suben_solas(self):
        r = self.repo("abierto", privado=False); h = self.refs("abierto"); rc, f = self.terminar(r); self.assertEqual((rc, f[0]["estado"], self.refs("abierto")), (1, "solo-aqui", h))
        r = self.repo("sinpar"); self.git(r, "switch", "-qc", "nueva"); rc, f = self.terminar(r)
        self.assertEqual((rc, f[0]["estado"], "refs/heads/nueva" in self.refs("sinpar")), (0, "respaldo", False))

    def test_compartido_sube_su_rama_pero_no_respalda(self):
        r = self.repo("equipo", gente=("yo", "otra")); self.git(r, "branch", "borrador"); self.git(r, "switch", "-q", "borrador"); self.commit(r); self.git(r, "switch", "-q", "main")
        rc, f = self.terminar(r); self.assertEqual((rc, f[0]["estado"], f[0]["otras"], sorted(self.refs("equipo"))), (1, "github", 1, ["refs/heads/main"]))


class Compuerta(Base):
    def con_gate(self, nombre, pruebas="true", hallazgos=()):
        r = self.repo(nombre); self.git(r, "config", "kit-chema.gate", "true"); self.git(r, "config", "kit-chema.pruebas", pruebas)
        self.git(self.bare(nombre), "symbolic-ref", "HEAD", "refs/heads/main")
        self.env["SELLO_REVISOR"] = "cat >/dev/null; echo " + "'" + json.dumps({"resumen": "x", "hallazgos": list(hallazgos)}) + "'"
        return r

    def test_no_espera_y_al_aprobar_sube(self):
        r = self.con_gate("lento", "sleep 2"); t0 = time.time(); rc, f = self.terminar(r); h = self.git(r, "rev-parse", "HEAD")
        self.assertEqual((rc, f[0]["estado"]), (0, "revision"), self.salida); self.assertLess(time.time() - t0, 6)
        self.assertEqual(self.refs("lento").get("refs/respaldo/m1/main"), h, "a salvo antes de la revisión")
        self.assertEqual(self.correr("estado", "--repo", r)[1][0]["estado"], "revision")
        for _ in range(60):
            if self.refs("lento") == {"refs/heads/main": h}: break
            time.sleep(0.5)
        self.assertEqual(self.refs("lento"), {"refs/heads/main": h}); self.assertEqual(self.correr("estado", "--repo", r)[1][0]["estado"], "github")

    def test_si_bloquea_queda_respaldado_y_no_se_repite_la_revision(self):
        r = self.con_gate("rojo", "false"); base = self.refs("rojo")["refs/heads/main"]; rc, f = self.terminar(r, "listo", "--esperar"); h = self.git(r, "rev-parse", "HEAD")
        self.assertEqual((rc, f[0]["estado"], self.refs("rojo")), (0, "respaldo", {"refs/heads/main": base, "refs/respaldo/m1/main": h})); self.assertIn("revisión", f[0]["razon"])
        with open(self.env["KIT_GATE_LEDGER"]) as g: n = g.read().count('"revision"')
        rc, f = self.terminar(r); self.assertEqual(f[0]["estado"], "respaldo")
        with open(self.env["KIT_GATE_LEDGER"]) as g: self.assertEqual(g.read().count('"revision"'), n)


class Notas(Base):
    def setUp(self):
        super().setUp(); self.v = self.repo("vault"); self.p = self.repo("proy")
        self.commit(self.v, "proyectos/ñ.md", "**Estado al 2026-01-01: v1.**\n\nTexto.\n"); self.git(self.v, "push", "-q")

    def cerrar(self): return self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, "--nota", "proyectos/ñ.md",
                                         entrada=BORRADOR.format("n").replace("sin cambios — la prueba no aprende nada que sirva fuera", "actualizado `proyectos/ñ.md`"))

    def test_guarda_solo_la_nota_y_la_sube(self):
        self.escribir(self.v, "otra.md", "sin terminar"); self.git(self.v, "config", "kit-chema.tras-notas", "echo sello >> sello.md; git add sello.md; git commit -qm 'sello: x'")
        self.escribir(self.v, "proyectos/ñ.md", f"**Estado al {HOY}: v2.**\n\nTexto.\n\n{HOY}: lo aprendido.\n"); rc, f = self.cerrar()
        self.assertEqual((rc, [x["estado"] for x in f]), (0, ["github", "github"]), self.salida)
        self.assertEqual(self.git(self.v, "-c", "core.quotepath=off", "show", "--name-only", "--format=", "HEAD~1"), "proyectos/ñ.md")
        self.assertEqual((self.git(self.v, "log", "-1", "--format=%s"), self.git(self.v, "status", "--porcelain")), ("sello: x", "?? otra.md"))

    def test_la_tabla_enseña_lo_que_se_agrego_a_la_nota(self):
        self.escribir(self.v, "proyectos/ñ.md", f"**Estado al {HOY}: v2.**\n\nTexto.\n\n{HOY}: lo aprendido.\n")
        rc, t = self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, "--nota", "proyectos/ñ.md", tabla=True, entrada=BORRADOR.format("n").split("\nVault:")[0])
        self.assertEqual(rc, 0, t); self.assertIn("nota proyectos/ñ.md: +2", t); self.assertIn(f"{HOY}: lo aprendido.", t); self.assertNotIn("Texto.", t); self.assertIn("Todo a salvo: 2 de 2", t)

    def test_enseña_lo_anotado_hoy_aunque_otro_ya_lo_haya_guardado(self):
        """Hay vaults que se guardan solos al terminar cada sesión: decir «+0 líneas» esconde qué se anotó."""
        f = dict(GIT_COMMITTER_DATE="2021-01-01T12:00:00Z", GIT_AUTHOR_DATE="2021-01-01T12:00:00Z"); self.env.update(f); self.commit(self.v, "vieja.md", "# Vieja\n\nTexto.\n")
        for k in f: del self.env[k]
        self.commit(self.v, "vieja.md", f"# Vieja\n\nTexto.\n\n{HOY}: lo de hoy.\n", "auto: sync"); self.git(self.v, "push", "-q")
        rc, t = self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, "--nota", "vieja.md", tabla=True, entrada=BORRADOR.format("n").split("\nVault:")[0])
        self.assertEqual(rc, 0, t); self.assertIn("nota vieja.md: +1", t); self.assertIn(f"{HOY}: lo de hoy.", t)

    def test_un_borrador_que_no_pasa_no_deja_a_medias_la_nota_ni_el_estado(self):
        self.escribir(self.v, "proyectos/ñ.md", f"**Estado al {HOY}: v2.**\n"); h = self.git(self.v, "rev-parse", "HEAD"), self.git(self.p, "rev-parse", "HEAD")
        cerrar = lambda t: self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, "--nota", "proyectos/ñ.md", entrada=t)[0]
        self.assertEqual(cerrar("## Dónde vamos\nfalta lo demás\n"), 2)
        self.escribir(self.v, "proyectos/ñ.md", f"**Estado al {HOY}: v2.** {LLAVE}\n"); self.assertEqual(cerrar(BORRADOR.format("n").split("\nVault:")[0]), 2)
        self.assertEqual((h, self.git(self.p, "status", "--porcelain")), ((self.git(self.v, "rev-parse", "HEAD"), self.git(self.p, "rev-parse", "HEAD")), ""))

    def test_decir_que_se_actualizo_una_nota_obliga_a_pasarla(self):
        t = BORRADOR.format("n").replace("sin cambios — la prueba no aprende nada que sirva fuera", "actualizado `proyectos/ñ.md`")
        self.assertEqual(self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, entrada=t)[0], 2); self.assertIn("--nota", self.salida)

    def test_una_nota_con_corchetes_no_arrastra_a_otra(self):
        for n in ("[x].md", "x.md"): self.escribir(self.v, n, f"{HOY}\n")
        rc, _ = self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, "--nota", "[x].md", entrada=BORRADOR.format("n").split("\nVault:")[0]); self.assertEqual(rc, 0, self.salida)
        self.assertEqual(self.git(self.v, "status", "--porcelain"), "?? x.md")

    def test_una_nota_fuera_del_vault_no_entra(self):
        self.escribir(self.p, "fuera.md", "x\n"); h = self.git(self.p, "rev-parse", "HEAD")
        rc, _ = self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, "--nota", "../proy/fuera.md", entrada=BORRADOR.format("n")); self.assertEqual((rc, self.git(self.p, "rev-parse", "HEAD")), (2, h))

    def test_la_linea_vault_la_pone_el_programa(self):
        self.escribir(self.v, "proyectos/ñ.md", f"**Estado al {HOY}: v2, antes de salir a producción.**\n")
        sin = BORRADOR.format("n").split("\nVault:")[0] + "\n\n---\n## Detalle vivo\nalgo\n"
        rc, _ = self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, "--nota", "proyectos/ñ.md", entrada=sin); self.assertEqual(rc, 0, self.salida)
        with open(os.path.join(self.p, "CONTINUAR.md"), encoding="utf-8") as g: self.assertIn("\nVault: actualizado `proyectos/ñ.md`\n\n---\n", g.read())
        self.assertEqual(self.correr("terminar", self.p, "--borrador", "-", "--repo", self.p, entrada=sin.replace("algo", "otra cosa"))[0], 2, "sin nota, hay que decir por qué")

    def test_estados_viejos_encadenados_o_nota_sin_tocar_detienen_antes_de_escribir(self):
        h = self.git(self.p, "rev-parse", "HEAD")
        for texto in (None, f"**Estado al {HOY}: v2.** Antes, **al 2026-01-01: v1.**\n", f"Estado al {HOY}: v2. Antes: idea.\n"):
            if texto: self.escribir(self.v, "proyectos/ñ.md", texto)
            else: self.git(self.v, "commit", "-q", "--amend", "--no-edit", "--date=2026-01-01T12:00:00"); self.env["GIT_COMMITTER_DATE"] = "2026-01-01T12:00:00"; self.git(self.v, "commit", "-q", "--amend", "--no-edit"); del self.env["GIT_COMMITTER_DATE"]
            self.assertEqual((self.cerrar()[0], self.git(self.p, "rev-parse", "HEAD"), self.git(self.p, "status", "--porcelain")), (2, h, ""))


class Entregas(Base):
    """Cuántas salieron a la primera: se anota al cerrar, no ensucia el estado y corregirla no la duplica."""
    def cierra(self, r, *renglones, **k):
        cuerpo = BORRADOR.format("listo").replace("\n\nVault:", "\n\n## Entregas\n" + "\n".join(renglones) + "\n\nVault:", 1); return self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=cuerpo, **{"tabla": True, **k})

    def libro(self):
        f = pathlib.Path(self.t, "estado", "kit-chema", "entregas.jsonl"); return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []

    def test_se_guardan_aparte_y_se_dicen(self):
        r = self.repo("p"); self.cierra(r, "- informe de junio · datos · con ajustes · faltaba separar el IVA", "", "- correo · redacción · a la primera")
        with open(os.path.join(r, "CONTINUAR.md"), encoding="utf-8") as f: estado = f.read()
        self.assertNotIn("Entregas", estado); self.assertIn("Vault: sin cambios", estado); self.assertIn("informe de junio, con ajustes (faltaba separar el IVA); correo, a la primera", self.salida)
        self.assertEqual([(d["que"], d["tipo"], d["como"], d["proyecto"]) for d in self.libro()], [("informe de junio", "datos", "con ajustes", "p"), ("correo", "redacción", "a la primera", "p")])
        self.cierra(r, "- informe de junio · datos · se rehízo · el mes estaba mal"); self.correr("entregas", tabla=True)      # la persona lo corrigió
        self.assertIn("1 de 2 entregas salieron a la primera", self.salida); self.assertIn("1 se rehicieron", self.salida); self.assertIn("el mes estaba mal", self.salida); self.assertNotIn("el IVA", self.salida)

    def test_lo_que_no_se_entiende_no_cierra_a_medias(self):
        r = self.repo("p"); antes = self.git(r, "rev-parse", "HEAD")
        for malo, dice in (("- informe", "no se entiende"), ("- informe · datos · quedó bien", "a la primera"), ("- informe · datos · con ajustes", "falta la causa")):
            self.assertEqual(self.cierra(r, malo)[0], 2, malo); self.assertIn(dice, self.salida); self.assertEqual(self.git(r, "rev-parse", "HEAD"), antes); self.assertEqual(self.libro(), [])

    def test_bordes_del_borrador(self):
        r = self.repo("p"); ejemplo = "\n\n---\n## Detalle vivo\nAsí se escribe:\n```markdown\n## Entregas\n- informe · datos · a la primera\n```\n"
        self.assertEqual(self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=BORRADOR.format("listo") + ejemplo, tabla=True)[0], 0, self.salida); self.assertEqual(self.libro(), [])
        with open(os.path.join(r, "CONTINUAR.md"), encoding="utf-8") as f: self.assertIn("- informe · datos · a la primera", f.read())
        self.assertEqual(self.cierra(r, "- Ninguna", "Ninguna entrega hoy.")[0], 0); self.assertEqual(self.libro(), [])
        self.assertEqual(self.cierra(r, "- Ninguna observación · datos · a la primera", "### Detalle", "lo demás")[0], 0); self.assertEqual([d["que"] for d in self.libro()], ["Ninguna observación"]); os.remove(os.path.join(self.t, "estado", "kit-chema", "entregas.jsonl"))
        for malo, dice in ((("- a · datos · a la primera", "## Entregas:", "- b · datos · a la primera"), "dos secciones"), (("- correo · correo · a la primera", "- Correo · correo · sin respuesta"), "dos que se llaman")):
            self.assertEqual(self.cierra(r, *malo)[0], 2); self.assertIn(dice, self.salida); self.assertEqual(self.libro(), [])

    def test_la_cuenta_dice_lo_que_no_sabe_y_corregir_no_la_rejuvenece(self):
        r = self.repo("p"); f = pathlib.Path(self.t, "estado", "kit-chema", "entregas.jsonl"); f.parent.mkdir(parents=True, exist_ok=True); hace = lambda n: (datetime.datetime.now() - datetime.timedelta(days=n)).isoformat(timespec="seconds")
        x = lambda que, como, dias: json.dumps({"ts": hace(dias), "proyecto": "p", "sesion": "s", "que": que, "tipo": "datos", "como": como, "causa": "x"})
        f.write_text("\n".join([x("viejo", "a la primera", 40), x("viejo", "a la primera", 0), x("uno", "a la primera", 3), x("dos", "sin respuesta", 2), "{rota", '{"sesion": "x", "proyecto": "p", "que": "a"}', "[1]"]) + "\n"); self.correr("entregas", tabla=True); self.assertIn("1 de 1 entregas", self.salida); self.assertIn("1 sin respuesta", self.salida); self.assertIn("en esta computadora", self.salida)

    def test_si_no_se_puede_anotar_el_cierre_sigue(self):
        r = self.repo("p"); os.makedirs(os.path.join(self.t, "estado", "kit-chema", "entregas.jsonl")); self.assertEqual(self.cierra(r, "- correo · correo · a la primera")[0], 0, self.salida)
        self.assertIn("no pude anotar", self.salida); self.assertIn("GitHub: subido", self.salida)

    def test_sin_nada_anotado_lo_dice(self): self.correr("entregas", tabla=True); self.assertIn("se anotan solas", self.salida)


class Reporte(Base):
    """Lo que siempre se pregunta después de cerrar lo contesta el programa, no la memoria del modelo."""
    def linea(self, empieza): return next((l.strip() for l in self.salida.split("Para el reporte:")[-1].split("\n") if l.strip().startswith(empieza)), "")

    def sesion(self, *renglones):
        f = os.path.join(self.t, "s.jsonl")
        with open(f, "w") as h: h.write("\n".join(x if isinstance(x, str) else json.dumps(x) for x in renglones) + "\n")
        return f

    def otra(self, casa):
        """Una «otra computadora»: el mismo guion, con otra casa."""
        ssh = os.path.join(self.t, "bin", "ssh")
        with open(ssh, "w") as f: f.write(f'#!/bin/sh\nHOME={shlex.quote(casa)} exec sh -s\n')
        os.chmod(ssh, 0o755); self.git(None, "config", "--global", "kit-chema.otra", "la-otra")

    def test_dice_donde_quedo_cuanto_costo_y_como_volver(self):
        r = self.repo("p"); casa = self.env["HOME"]
        u = lambda c: {"usage": {"cost": {"total": c}}}
        f = self.sesion({"type": "session", "id": "abc-1", "cwd": os.path.join(casa, "mis cosas")}, "{rota", {"type": "message", "message": {"role": "assistant", **u(1.25)}},
                        {"type": "message", "message": {"role": "toolResult", "details": {"results": [{"usage": {"cost": 0.5}}, None]}}}, {"type": "compaction", **u(0.25)}, {"message": {"details": {"results": 5}, "usage": {"cost": "x"}}})
        self.correr("terminar", r, "--borrador", "-", "--repo", r, "--sesion", f, entrada=BORRADOR.format("listo"), tabla=True)
        self.assertEqual(self.linea("GitHub"), "GitHub: subido, rama main")
        self.assertEqual(self.linea("Notas"), "Notas: ninguna")
        self.assertIn("2.00 USD", self.linea("Costo"))              # lo suyo, lo de sus subagentes y lo de compactar
        self.assertEqual(self.linea("Para volver"), "Para volver: cd ~/'mis cosas' && pi --session abc-1")

    def test_claude_code_no_anota_costos_y_no_se_inventan(self):
        r = self.repo("p"); f = self.sesion({"type": "user", "cwd": "/tmp", "sessionId": "zz-9", "message": {"role": "user", "content": "hola"}})
        self.correr("terminar", r, "--borrador", "-", "--repo", r, "--sesion", f, entrada=BORRADOR.format("listo"), tabla=True)
        self.assertEqual((self.linea("Costo"), self.linea("Para volver")), ("", "Para volver: cd /tmp && claude --resume zz-9"))

    def test_sin_repositorio_en_github_lo_ofrece(self):
        r = os.path.join(self.t, "repos", "solo"); self.git(None, "init", "-q", r); self.commit(r)
        self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=BORRADOR.format("listo"), tabla=True)
        self.assertRegex(self.linea("GitHub"), r"NO, vive solo en esta computadora: .*¿Lo creo privado\? Contesta sí")
        del self.gh["user"]; self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=BORRADOR.format("otra vez"), tabla=True)
        self.assertRegex(self.linea("GitHub"), r"hace falta GitHub CLI con tu cuenta: gh auth login$")      # no se ofrece lo que no se puede cumplir

    def test_subido_a_secas_solo_si_no_se_quedo_nada(self):
        r = self.repo("p"); cerrar = lambda: self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=BORRADOR.format(f"va {time.time_ns()}"), tabla=True)
        self.escribir(r, "suelto.py", "x = 1\n"); cerrar(); self.assertEqual(self.linea("GitHub"), "GitHub: subido, rama main. Falta: 1 archivo sin commit"); os.remove(os.path.join(r, "suelto.py"))
        cerrar(); self.git(r, "switch", "-qc", "nueva"); self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=BORRADOR.format("igual"), tabla=True)
        self.assertNotIn("subido, rama nueva", self.linea("GitHub"))                                          # el commit puede estar en main; «nueva» no existe allá
        # El commit está allá en «aparte», y otro clon movió main por otro lado: no se afirma que esté en main.
        self.git(r, "switch", "-q", "main"); self.commit(r); self.git(r, "push", "-q", "origin", "HEAD:refs/heads/aparte"); b = os.path.join(self.t, "b"); self.git(None, "clone", "-q", self.bare("p"), b); self.commit(b, "de-b.txt"); self.git(b, "push", "-q", "origin", "main")
        self.correr("estado", "--repo", r); self.assertIsNot(json.loads(self.salida)[0]["en_rama"], True)        # None si aquí no se conoce lo que trae; False si ya se bajó para comparar

    def test_sin_estar_en_una_rama_no_dice_que_falte_algo(self):
        r = self.repo("p"); self.git(r, "switch", "-q", "--detach"); import importlib.util
        e = importlib.util.spec_from_file_location("cierre_suelto", PROGRAMA); m = importlib.util.module_from_spec(e); e.loader.exec_module(m)
        self.correr("estado", "--repo", r); self.assertEqual(m.donde_quedo(json.loads(self.salida)[0]), "subido; aquí no estás en ninguna rama")

    def test_si_el_servidor_va_adelante_lo_de_aqui_si_esta_en_su_rama(self):
        r = self.repo("p"); b = os.path.join(self.t, "b"); self.git(None, "clone", "-q", self.bare("p"), b); self.commit(b, "de-b.txt"); self.git(b, "push", "-q", "origin", "main")
        self.correr("estado", "--repo", r); self.assertIsNot(json.loads(self.salida)[0]["en_rama"], False)
        # Lo que trae el servidor solo está en el almacén temporal: ahí también se mira.
        import importlib.util
        e = importlib.util.spec_from_file_location("cierre_adelante", PROGRAMA); m = importlib.util.module_from_spec(e); e.loader.exec_module(m)
        suya, sha = (self.git(d, "rev-parse", "HEAD").strip() for d in (b, r)); d = m.Deposito(r); self.addCleanup(lambda: d._tmp and d._tmp.cleanup())
        self.assertIsNone(d.desciende(suya, sha)); m.correr(["git", "-C", r, "fetch", "-q", "--no-write-fetch-head", b, "main"], env=d._almacen())
        self.assertEqual((d.desciende(suya, sha), d.desciende(sha, suya)), (True, False))

    def test_la_contrasena_de_la_direccion_no_sale(self):
        r = self.repo("p"); self.git(r, "remote", "set-url", "origin", "https://alguien:" + "clave-inventada" + "@github.com/autor/p.git"); self.correr("estado", "--repo", r)
        self.assertNotIn("clave-inventada", self.salida); self.assertIn("https://github.com/autor/p.git", self.salida)
        import importlib.util
        e = importlib.util.spec_from_file_location("cierre_direccion", PROGRAMA); m = importlib.util.module_from_spec(e); e.loader.exec_module(m); x = ":clave-inventada"
        self.assertEqual([m.identidad(u) for u in (f"ssh://ana{x}@sitio.mx/~/p.git", "ssh://luis@sitio.mx/~/p.git", "ana@sitio.mx:p.git", f"HTTPS://ana{x}@sitio.mx/p.git")],
                         ["ssh://ana@sitio.mx/~/p.git", "ssh://luis@sitio.mx/~/p.git", "ana@sitio.mx:p.git", "HTTPS://sitio.mx/p.git"])   # en ssh, otro usuario es otro repositorio

    def test_la_casa_puede_ser_un_enlace_y_el_perfil_otro(self):
        real = os.path.join(self.t, "disco"); os.mkdir(real); casa = os.path.join(self.t, "enlace"); os.symlink(real, casa)
        import importlib.util
        e = importlib.util.spec_from_file_location("cierre_casa", PROGRAMA); m = importlib.util.module_from_spec(e); e.loader.exec_module(m)
        antes = {k: os.environ.get(k) for k in ("HOME", "CLAUDE_CONFIG_DIR")}; self.addCleanup(lambda: [os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v) for k, v in antes.items()])
        os.environ.update(HOME=casa, CLAUDE_CONFIG_DIR="/otro perfil")
        self.assertEqual([m.desde_casa(x) for x in (os.path.join(real, "a b"), os.path.join(casa, "p"), casa, "/tmp", os.path.join(casa, "..raro"))], ["~/'a b'", "~/p", "~", "/tmp", "~/..raro"])
        f = self.sesion({"type": "user", "cwd": "/tmp", "sessionId": "zz-9", "message": {"role": "user", "content": "hola"}})
        self.assertEqual(m.de_la_sesion(f)[1], "cd /tmp && CLAUDE_CONFIG_DIR='/otro perfil' claude --resume zz-9")

    def test_le_pregunta_a_la_otra_computadora(self):
        r = self.repo("p"); casa = os.path.join(self.t, "otra"); os.mkdir(casa)
        cerrar = lambda: self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=BORRADOR.format(f"va {time.time_ns()}"), tabla=True)
        cerrar(); self.assertEqual(self.linea("la-otra"), "")       # quien no dijo cuál es no ve nada de esto
        self.otra(casa)
        # Las rutas de prueba no cuelgan de la casa: la otra ve la misma carpeta, que ya está igual.
        cerrar(); self.assertEqual(self.linea("la-otra"), "la-otra: lo tiene igual")
        with open(os.path.join(self.t, "bin", "ssh"), "w") as f: f.write("#!/bin/sh\nexit 255\n")
        cerrar(); self.assertEqual(self.linea("la-otra"), "la-otra: no contestó")

    def test_la_otra_va_atras_o_no_lo_tiene(self):
        self.env["HOME"] = self.t; self.git(None, "config", "--global", "user.name", "P")     # aquí la carpeta sí cuelga de la casa
        for k, v in (("user.email", "p@x"), ("init.defaultBranch", "main"), ("kit-chema.subir", "true"), (f"url.file://{self.t}/remotos/.insteadOf", "https://github.com/")): self.git(None, "config", "--global", k, v)
        r = self.repo("p"); casa = os.path.join(self.t, "otra"); os.makedirs(os.path.join(casa, "repos")); self.otra(casa)
        cerrar = lambda: self.correr("terminar", r, "--borrador", "-", "--repo", r, entrada=BORRADOR.format(f"va {time.time_ns()}"), tabla=True)
        cerrar(); self.assertEqual(self.linea("la-otra"), "la-otra: no encontré el proyecto en ~/repos/p")
        self.git(None, "init", "-q", casa); os.mkdir(os.path.join(casa, "repos", "p")); self.commit(casa)       # la carpeta está, pero es de un repo de más arriba
        cerrar(); self.assertEqual(self.linea("la-otra"), "la-otra: no encontré el proyecto en ~/repos/p"); os.rmdir(os.path.join(casa, "repos", "p"))
        self.git(None, "clone", "-q", r, os.path.join(casa, "repos", "p")); self.commit(r); cerrar()
        self.assertRegex(self.linea("la-otra"), r"va 2 cambios atrás$")                                          # lo clonó de otro lado: un pull no traería lo de GitHub
        self.git(os.path.join(casa, "repos", "p"), "remote", "set-url", "origin", "https://github.com/yo/p.git")
        cerrar(); self.assertRegex(self.linea("la-otra"), r"va 3 cambios atrás\. ¿La pongo al día\? Contesta sí \(ssh la-otra 'git -C ~/repos/p pull --ff-only'\)")
        alla = os.path.join(casa, "repos", "p"); self.git(alla, "branch", "-q", "desarrollo"); self.git(alla, "branch", "-q", "-u", "desarrollo"); cerrar()
        self.assertRegex(self.linea("la-otra"), r"va 4 cambios atrás$"); self.git(alla, "branch", "-q", "-u", "origin/main")       # allá «main» sigue a otra rama: un pull traería esa
        self.git(os.path.join(casa, "repos", "p"), "switch", "-qc", "otra-cosa"); cerrar()
        self.assertEqual(self.linea("la-otra"), "la-otra: lo tiene en otra rama (otra-cosa)")                    # un pull allá traería otra rama: no se ofrece
        self.git(os.path.join(casa, "repos", "p"), "switch", "-q", "main"); self.escribir(os.path.join(casa, "repos", "p"), "nuevo.txt", "x")
        cerrar(); self.assertRegex(self.linea("la-otra"), r"va 6 cambios atrás, con 1 archivo sin guardar allá$")   # con trabajo allá no se ofrece

if __name__ == "__main__":
    unittest.main()
