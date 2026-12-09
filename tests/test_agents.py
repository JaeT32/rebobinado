"""Detección de agentes y lanzador local, con un PATH simulado y agentes falsos."""
import contextlib
import io
import json
import os
import stat
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

import helpers  # noqa: F401
from helpers import EXAMPLE_CHAT, EXAMPLE_HUMOR
from rebo import launcher
from rebo.agents import AGENTS, by_id, detect


def fake_bin(folder: Path, name: str, body: str = "") -> Path:
    """Crea un ejecutable falso. Si body está vacío, no hace nada."""
    p = folder / name
    p.write_text(f"#!{sys.executable}\n" + (body or "pass\n"), encoding="utf-8")
    p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return p


# Agente falso: guarda sus argumentos y escribe el humor de ejemplo en la carpeta actual.
WRITES_HUMOR = f"""
import json, os, sys, shutil
json.dump({{"argv": sys.argv[1:], "cwd": os.getcwd(),
            "env": os.environ.get("OPENCODE_CONFIG_CONTENT")}}, open("llamada.json", "w"))
shutil.copy({str(EXAMPLE_HUMOR)!r}, "humor.json")

"""
# Agente falso «en línea» (como codex exec): lee el prompt de stdin y responde en el fichero de -o.
INLINE_ANSWER = f"""
import json, sys
prompt = sys.stdin.read()
open("prompt-recibido.txt", "w").write(prompt)
out = sys.argv[sys.argv.index("-o") + 1]
open(out, "w").write("Aquí lo tienes:\\n```json\\n" + open({str(EXAMPLE_HUMOR)!r}).read() + "\\n```\\n")
"""
# Agente falso como agy: prompt como último argumento (tras -p), respuesta por stdout y
# comprueba que no recibe nada por stdin.
STDOUT_ANSWER = f"""
import sys
assert sys.argv[-2] == "-p", sys.argv
assert sys.stdin.read() == ""
open("prompt-recibido.txt", "w").write(sys.argv[-1])
sys.stderr.write("aviso de la CLI\\n")
print("Hecho:\\n" + open({str(EXAMPLE_HUMOR)!r}).read())
"""
# Agente falso como copilot: prompt por stdin, respuesta por stdout (--silent) y comprueba
# que la llamada trae las reglas de denegación explícitas.
COPILOT_ANSWER = f"""
import sys
sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
argv = sys.argv[1:]
assert argv[0] == "--disable-builtin-mcps", argv
assert "--deny-tool" in argv and "--silent" in argv, argv
prompt = sys.stdin.read()
open("prompt-recibido.txt", "w", encoding="utf-8").write(prompt)
sys.stderr.write("aviso de la CLI\\n")
print("Aquí lo tienes:\\n" + open({str(EXAMPLE_HUMOR)!r}, encoding="utf-8").read())
"""
# Agente falso que primero escribe un humor con un error y, al pedirle la corrección, lo arregla.
FIXES_ON_RETRY = f"""
import json, os, sys
h = json.load(open({str(EXAMPLE_HUMOR)!r}))
if not os.path.exists("intento"):
    open("intento", "w").write("1")
    h["people"][0]["author"] = "Nadie"
json.dump(h, open("humor.json", "w"), ensure_ascii=False)
open("prompts.txt", "a").write(max(sys.argv, key=len) + "\\n=====\\n")
"""


def run_main(args, path, tty=False, answers=()):
    out = io.StringIO()
    env = {**os.environ, "PATH": str(path)}
    with mock.patch.dict(os.environ, env, clear=True), \
         mock.patch.object(sys.stdin, "isatty", return_value=tty), \
         mock.patch("builtins.input", side_effect=list(answers)), \
         mock.patch.object(launcher, "open_file", return_value=False), \
         contextlib.redirect_stdout(out):
        try:
            code = launcher.main(args)
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else (print(e.code, file=out) or 1)
    return code, out.getvalue()


class Detection(unittest.TestCase):
    def test_only_installed_agents_are_offered(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "claude")
            fake_bin(Path(d), "agy")
            found = [a.id for a, _ in detect(path=d)]
        self.assertEqual(found, ["claude", "agy"])

    def test_empty_path(self):
        with TemporaryDirectory() as d:
            self.assertEqual(detect(path=d), [])

    def test_non_executable_is_ignored(self):
        with TemporaryDirectory() as d:
            (Path(d) / "codex").write_text("no soy ejecutable")
            self.assertEqual(detect(path=d), [])

    def test_only_tested_agents_are_shipped(self):
        self.assertEqual([a.id for a in AGENTS],
                         ["claude", "codex", "opencode", "agy", "copilot"])
        self.assertTrue(all(a.tested for a in AGENTS))
        with TemporaryDirectory() as d:
            for name in ("gemini", "cursor-agent"):
                fake_bin(Path(d), name)
            self.assertEqual(detect(path=d), [])

    def test_agy_alias(self):
        self.assertIs(by_id("antigravity"), by_id("agy"))

    def test_several_folders_in_path(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            fake_bin(Path(a), "opencode")
            fake_bin(Path(b), "codex")
            found = [x.id for x, _ in detect(path=os.pathsep.join([a, b]))]
        self.assertEqual(found, ["codex", "opencode"])  # en el orden de AGENTS


class Commands(unittest.TestCase):
    def cmd(self, agent_id):
        return by_id(agent_id).command("PROMPT", "/tmp/trabajo")

    def test_claude_is_restricted_and_print_mode(self):
        c = self.cmd("claude")
        self.assertEqual(c[:3], ["claude", "-p", "PROMPT"])
        self.assertIn("--restricted", c)
        self.assertEqual(c[c.index("--tools") + 1], "Read,Write,Edit")
        self.assertEqual(c[c.index("--permission-mode") + 1], "acceptEdits")

    def test_codex_exec_read_only_inline(self):
        c = self.cmd("codex")
        self.assertEqual(c[:2], ["codex", "exec"])
        self.assertEqual(c[c.index("--sandbox") + 1], "read-only")
        self.assertEqual(c[c.index("-C") + 1], "/tmp/trabajo")
        self.assertTrue(c[c.index("-o") + 1].startswith("/tmp/trabajo/"))
        self.assertEqual(c[-1], "-")  # el prompt va por stdin
        self.assertTrue(by_id("codex").inline)

    def test_agy_denies_tools_and_prompt_last(self):
        a = by_id("agy")
        c = self.cmd("agy")
        self.assertEqual(c[-2:], ["-p", "PROMPT"])  # -p tiene que ir al final
        self.assertNotIn("--dangerously-skip-permissions", c)
        deny = json.loads(c[c.index("--settings") + 1])["permissions"]["deny"]
        for rule in ("command(*)", "read_file(*)", "write_file(*)", "edit_file(*)", "mcp(*)"):
            self.assertIn(rule, deny)
        self.assertTrue(a.inline and a.answer_on_stdout and not a.stdin_prompt)

    def test_copilot_prompt_on_stdin_answer_on_stdout(self):
        a = by_id("copilot")
        c = self.cmd("copilot")
        self.assertEqual(c[0], "copilot")  # el prompt NO va en los argumentos: entra por stdin
        self.assertIn("--disable-builtin-mcps", c)
        self.assertIn("--no-custom-instructions", c)
        self.assertIn("--silent", c)
        deny = c[c.index("--deny-tool") + 1:]
        self.assertEqual(deny[-5:], ["shell", "write", "read", "url", "memory"])
        self.assertTrue(a.inline and a.stdin_prompt and a.answer_on_stdout)
        # el entorno heredado no puede reactivar permisos ni plugins del usuario
        self.assertEqual(a.env["COPILOT_ALLOW_ALL"], "false")
        self.assertEqual(a.env["COPILOT_ASSISTED_APPROVAL"], "false")
        self.assertEqual(a.env["COPILOT_PLUGIN_DIR_ONLY"], "1")

    def test_opencode_run_with_permissions(self):
        a = by_id("opencode")
        c = a.command("PROMPT", "/tmp/trabajo")
        self.assertEqual(c[:2], ["opencode", "run"])
        perms = json.loads(a.env["OPENCODE_CONFIG_CONTENT"])["permission"]
        self.assertEqual(perms["bash"], "deny")
        self.assertEqual(perms["webfetch"], "deny")

    def test_every_agent_gets_the_prompt(self):
        for a in AGENTS:
            if not (a.inline and a.stdin_prompt):  # esos lo reciben por stdin
                self.assertIn("PROMPT", a.command("PROMPT", "/x"), a.id)


class Prompt(unittest.TestCase):
    def test_prompt_is_shared_with_skill(self):
        instructions = launcher.INSTRUCTIONS.read_text(encoding="utf-8")
        prompt = launcher.build_prompt(Path("/tmp/trabajo"))
        self.assertTrue(prompt.endswith(instructions))
        self.assertIn("No hagas preguntas", prompt)
        skill = (launcher.SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("instrucciones.md", skill)

    def test_fix_prompt_lists_errors(self):
        prompt = launcher.build_prompt(Path("/x"), ["error uno", "error dos"])
        self.assertIn("- error uno", prompt)


class Launcher(unittest.TestCase):
    def test_without_chat_explains_how_to_export(self):
        with TemporaryDirectory() as d:
            code, out = run_main([], d)
        self.assertEqual(code, 1)
        self.assertIn("Exportar chat", out)
        self.assertIn("Sin archivos multimedia", out)
        self.assertIn("Android", out)
        self.assertIn("iPhone", out)

    def test_missing_file(self):
        with TemporaryDirectory() as d:
            code, out = run_main([str(Path(d) / "no-existe.zip")], d)
        self.assertEqual(code, 1)
        self.assertIn("No encuentro el fichero", out)

    def test_agent_not_installed(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "agy")
            code, out = run_main([str(EXAMPLE_CHAT), "--agent", "claude", "--out", str(Path(d) / "o")], d)
        self.assertNotEqual(code, 0)
        self.assertIn("no está instalado", out)
        self.assertIn("agy", out)

    def test_needs_confirmation(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "claude", WRITES_HUMOR)
            o = Path(d) / "o"
            # sin terminal y sin --yes: no se lanza nada
            code, out = run_main([str(EXAMPLE_CHAT), "--out", str(o), "--no-open"], d)
            self.assertEqual(code, 1)
            self.assertIn("--yes", out)
            self.assertFalse((o / "llamada.json").exists())
            # con terminal, contestando que no
            code, out = run_main([str(EXAMPLE_CHAT), "--out", str(o), "--no-open"], d, tty=True, answers=["n"])
            self.assertEqual(code, 1)
            self.assertIn("AVISO", out)
            self.assertIn("No se ha enviado nada", out)
            self.assertFalse((o / "llamada.json").exists())

    def test_interactive_choice_between_agents(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "claude")
            fake_bin(Path(d), "codex", WRITES_HUMOR)
            o = Path(d) / "o"
            code, out = run_main([str(EXAMPLE_CHAT), "--out", str(o), "--no-open"], d, tty=True, answers=["2", "s"])
            self.assertEqual(code, 0, out)
            self.assertIn("1. Claude Code", out)
            self.assertIn("2. Codex CLI", out)
            call = json.loads((o / "llamada.json").read_text())
            self.assertEqual(call["argv"][:1], ["exec"])

    def test_several_agents_without_tty_needs_flag(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "claude")
            fake_bin(Path(d), "codex")
            code, out = run_main([str(EXAMPLE_CHAT), "--yes", "--out", str(Path(d) / "o")], d)
        self.assertNotEqual(code, 0)
        self.assertIn("--agent", out)

    def test_full_run_with_fake_agent(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "opencode", WRITES_HUMOR)
            o = Path(d) / "salida"
            code, out = run_main([str(EXAMPLE_CHAT), "--agent", "opencode", "--yes", "--out", str(o), "--no-open"], d)
            self.assertEqual(code, 0, out)
            call = json.loads((o / "llamada.json").read_text())
            self.assertEqual(Path(call["cwd"]).resolve(), o.resolve())  # trabaja en la carpeta de salida
            self.assertIn("instrucciones.md", call["argv"][-1] + "instrucciones.md")
            self.assertIn("Cómo escribir el humor de Rebobinado", call["argv"][-1])
            self.assertIn("bash", call["env"])
            self.assertNotIn(str(EXAMPLE_CHAT), call["argv"][-1])  # el chat original no se pasa
            page = (o / "rebobinado-2026.html").read_text()
            self.assertIn("La barbacoa eterna", page)  # el humor del agente llegó a la página
            self.assertTrue((o / "muestra.txt").exists())
            self.assertIn("rebobinado-2026.html", out)

    def test_inline_agent_gets_data_in_prompt(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "codex", INLINE_ANSWER)
            o = Path(d) / "o"
            code, out = run_main([str(EXAMPLE_CHAT), "--agent", "codex", "--yes", "--out", str(o), "--no-open"], d)
            self.assertEqual(code, 0, out)
            prompt = (o / "prompt-recibido.txt").read_text()
            self.assertIn("RESPONDE ÚNICAMENTE", prompt)
            self.assertIn("# muestra.txt", prompt)
            self.assertIn("Gertrudis", prompt)
            self.assertIn("Cómo escribir el humor de Rebobinado", prompt)
            humor = json.loads((o / "humor.json").read_text())  # JSON sacado de la respuesta con ```
            self.assertEqual(humor["group"]["title"], "Los del Trastero")
            self.assertIn("La barbacoa eterna", (o / "rebobinado-2026.html").read_text())

    def test_stdout_agent_gets_prompt_as_argument(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "agy", STDOUT_ANSWER)
            o = Path(d) / "o"
            code, out = run_main([str(EXAMPLE_CHAT), "--agent", "agy", "--yes", "--out", str(o), "--no-open"], d)
            self.assertEqual(code, 0, out)
            prompt = (o / "prompt-recibido.txt").read_text()
            self.assertIn("# muestra.txt", prompt)
            self.assertIn("No uses la red", prompt)
            self.assertLess(len(prompt.encode()), launcher.ARG_LIMIT)
            self.assertIn("aviso de la CLI", (o / "agente.log").read_text())  # stderr, al registro
            self.assertEqual(json.loads((o / "humor.json").read_text())["group"]["title"], "Los del Trastero")
            self.assertIn("La barbacoa eterna", (o / "rebobinado-2026.html").read_text())

    def test_copilot_inline_stdin_stdout_run(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "copilot", COPILOT_ANSWER)
            o = Path(d) / "o"
            code, out = run_main([str(EXAMPLE_CHAT), "--agent", "copilot", "--yes",
                                  "--out", str(o), "--no-open"], d)
            self.assertEqual(code, 0, out)
            prompt = (o / "prompt-recibido.txt").read_text(encoding="utf-8")
            self.assertIn("RESPONDE ÚNICAMENTE", prompt)
            self.assertIn("# muestra.txt", prompt)
            self.assertIn("Gertrudis", prompt)
            self.assertIn("Cómo escribir el humor de Rebobinado", prompt)
            self.assertIn("→", prompt)  # «→» no existe en cp1252: regresión del stdin en Windows
            self.assertNotIn(str(EXAMPLE_CHAT), prompt)  # el chat original no se pasa
            humor = json.loads((o / "humor.json").read_text(encoding="utf-8"))
            self.assertEqual(humor["group"]["title"], "Los del Trastero")
            self.assertIn("aviso de la CLI", (o / "agente.log").read_text(encoding="utf-8"))
            self.assertIn("La barbacoa eterna", (o / "rebobinado-2026.html").read_text(encoding="utf-8"))

    def test_argument_prompt_is_trimmed_to_fit(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "agy", STDOUT_ANSWER)
            o = Path(d) / "o"
            with mock.patch.object(launcher, "ARG_LIMIT", 30_000), \
                 mock.patch.object(launcher.fit_sample, "__defaults__", (30_000,)):
                code, out = run_main([str(EXAMPLE_CHAT), "--agent", "agy", "--yes", "--out", str(o), "--no-open"], d)
            self.assertEqual(code, 0, out)
            self.assertLessEqual(len((o / "prompt-recibido.txt").read_text().encode()), 30_000)

    def test_retry_when_humor_has_errors(self):
        with TemporaryDirectory() as d:
            fake_bin(Path(d), "claude", FIXES_ON_RETRY)
            o = Path(d) / "o"
            code, out = run_main([str(EXAMPLE_CHAT), "--agent", "claude", "--yes", "--out", str(o), "--no-open"], d)
            self.assertEqual(code, 0, out)
            self.assertIn("humor.json tiene errores", out)
            prompts = (o / "prompts.txt").read_text().split("=====")
            self.assertIn("'Nadie' no está en las estadísticas", prompts[1])
            self.assertIn("La barbacoa eterna", (o / "rebobinado-2026.html").read_text())

    def test_no_agents_installed_stats_only(self):
        with TemporaryDirectory() as d:
            o = Path(d) / "o"
            code, out = run_main([str(EXAMPLE_CHAT), "--yes", "--out", str(o), "--no-open"], d)
            self.assertEqual(code, 0, out)
            self.assertIn("No encuentro ningún agente", out)
            self.assertTrue((o / "rebobinado-2026.html").exists())
            self.assertFalse((o / "muestra.txt").exists())  # sin agente no se prepara muestra


if __name__ == "__main__":
    unittest.main()
