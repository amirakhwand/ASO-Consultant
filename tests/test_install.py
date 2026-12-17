"""Offline tests for install.sh / uninstall.sh across Claude Code, Codex CLI and Gemini CLI.

Each test installs into throwaway home folders (HOME, CLAUDE_HOME, CODEX_HOME,
CODEX_SKILLS_DIR, GEMINI_CLI_HOME all point into a temp dir), so nothing on the
real machine is touched.

Run:  python3 -m unittest discover -s tests -v
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted(p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file())
AGENTS = sorted(p.stem for p in (ROOT / "agents").glob("aso-*.md"))
PLACEHOLDER = "${CLAUDE_PLUGIN_ROOT}"

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None


@unittest.skipIf(shutil.which("bash") is None, "bash not available")
class InstallTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="aso-install-"))
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("CLAUDE_HOME", "CODEX_HOME", "CODEX_SKILLS_DIR", "GEMINI_CLI_HOME")}
        self.env["HOME"] = str(self.home)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_script(self, script, *args, env=None):
        r = subprocess.run(["bash", str(ROOT / script), *args], env=env or self.env,
                           capture_output=True, text=True, cwd=str(self.tmp))
        self.assertEqual(r.returncode, 0, f"{script} {args} failed:\n{r.stdout}\n{r.stderr}")
        return r.stdout

    # -- shared assertions -------------------------------------------------
    def assert_skills(self, skills_dir):
        for name in SKILLS:
            self.assertTrue((skills_dir / name / "SKILL.md").is_file(), name)
        root = skills_dir / "aso"
        for d in ("scripts", "references", "examples", "agents"):
            self.assertTrue((root / d).is_dir(), d)
        self.assertFalse(list(root.rglob("__pycache__")))
        for f in skills_dir.rglob("*"):
            if f.is_file() and f.suffix in (".md", ".toml", ".json"):
                self.assertNotIn(PLACEHOLDER, f.read_text(encoding="utf-8"), str(f))
        # the rewritten path points at the installed copy
        self.assertIn(f'"{root}/scripts/', (root / "SKILL.md").read_text(encoding="utf-8"))
        self.assert_runnable(root)

    def assert_runnable(self, root):
        r = subprocess.run([sys.executable, str(root / "scripts" / "metadata_lint.py"),
                            str(root / "examples" / "listing.ios.json"), "--json"],
                           capture_output=True, text=True, cwd=str(self.tmp))
        self.assertTrue(r.stdout.strip(), r.stderr)
        json.loads(r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def assert_no_placeholder(self, folder):
        for f in folder.iterdir():
            self.assertNotIn(PLACEHOLDER, f.read_text(encoding="utf-8"), str(f))

    # -- per target --------------------------------------------------------
    def test_claude_default_and_claude_home(self):
        claude_home = self.tmp / "claude"
        env = dict(self.env, CLAUDE_HOME=str(claude_home))
        out = self.run_script("install.sh", env=env)  # no --target: backward compatible
        self.assertIn("/aso audit", out)
        self.assert_skills(claude_home / "skills")
        agents = claude_home / "agents"
        self.assertEqual(sorted(p.stem for p in agents.glob("aso-*.md")), AGENTS)
        self.assert_no_placeholder(agents)
        # Claude keeps the original frontmatter
        src = (ROOT / "agents" / "aso-verifier.md").read_text(encoding="utf-8")
        self.assertEqual((agents / "aso-verifier.md").read_text(encoding="utf-8"),
                         src.replace(PLACEHOLDER, str(claude_home / "skills" / "aso")))
        self.assertFalse((self.home / ".claude").exists())
        self.run_script("uninstall.sh", env=env)
        self.assertFalse(list((claude_home / "skills").iterdir()))
        self.assertFalse(list(agents.iterdir()))

    def test_claude_default_home(self):
        self.run_script("install.sh", "--target", "claude")
        self.assert_skills(self.home / ".claude" / "skills")
        self.run_script("uninstall.sh")
        self.assertFalse((self.home / ".claude" / "skills" / "aso").exists())

    def test_codex(self):
        codex_home = self.tmp / "codex"
        env = dict(self.env, CODEX_HOME=str(codex_home))
        out = self.run_script("install.sh", "--target", "codex", env=env)
        self.assertIn("$aso", out)
        skills = self.home / ".agents" / "skills"
        self.assert_skills(skills)
        agents = codex_home / "agents"
        self.assertEqual(sorted(p.stem for p in agents.glob("*.toml")), AGENTS)
        self.assert_no_placeholder(agents)
        if tomllib:
            for f in agents.glob("*.toml"):
                with open(f, "rb") as fh:
                    d = tomllib.load(fh)
                self.assertEqual(set(d), {"name", "description", "developer_instructions"}, f.name)
                self.assertEqual(d["name"], f.stem)
                self.assertTrue(d["description"].strip())
                self.assertTrue(d["developer_instructions"].strip())
        self.run_script("uninstall.sh", "--target", "codex", env=env)
        self.assertFalse(list(skills.iterdir()))
        self.assertFalse(list(agents.iterdir()))

    def test_codex_skills_dir_override(self):
        skills = self.tmp / "repo" / ".agents" / "skills"
        env = dict(self.env, CODEX_SKILLS_DIR=str(skills), CODEX_HOME=str(self.tmp / "codex"))
        self.run_script("install.sh", "--target=codex", env=env)
        self.assert_skills(skills)
        self.assertFalse((self.home / ".agents").exists())

    def test_gemini(self):
        gemini_home = self.tmp / "gem"
        env = dict(self.env, GEMINI_CLI_HOME=str(gemini_home))
        self.run_script("install.sh", "--target", "gemini", env=env)
        base = gemini_home / ".gemini"
        self.assert_skills(base / "skills")
        agents = base / "agents"
        self.assertEqual(sorted(p.stem for p in agents.glob("aso-*.md")), AGENTS)
        self.assert_no_placeholder(agents)
        for f in agents.glob("*.md"):
            front = re.match(r"---\n(.*?)\n---\n", f.read_text(encoding="utf-8"), re.S).group(1)
            keys = {m.group(1) for m in re.finditer(r"^([A-Za-z_-]+):", front, re.M)}
            # Gemini's agent schema is strict; tools must not be a Claude-style string
            self.assertNotIn("tools", keys, f.name)
            self.assertTrue(keys <= {"name", "description", "kind", "display_name", "model", "temperature",
                                     "max_turns", "timeout_mins"}, (f.name, keys))
        cmd = base / "commands" / "aso.toml"
        self.assertTrue(cmd.is_file())
        if tomllib:
            with open(cmd, "rb") as fh:
                d = tomllib.load(fh)
            self.assertIn("{{args}}", d["prompt"])
        self.run_script("uninstall.sh", "--target", "gemini", env=env)
        self.assertFalse(list((base / "skills").iterdir()))
        self.assertFalse(list(agents.iterdir()))
        self.assertFalse(cmd.exists())

    def test_all_is_idempotent_and_uninstall_leaves_other_files(self):
        env = self.env
        self.run_script("install.sh", "--target", "all")
        # a user's own skill and agent must survive reinstall and uninstall
        mine = self.home / ".claude" / "skills" / "my-skill"
        mine.mkdir()
        (mine / "SKILL.md").write_text("---\nname: my-skill\ndescription: x\n---\n")
        (self.home / ".claude" / "agents" / "helper.md").write_text("x")
        stale = self.home / ".claude" / "skills" / "aso" / "scripts" / "stale_file.txt"
        stale.write_text("old")
        self.run_script("install.sh", "--target", "all", env=env)
        self.assertFalse(stale.exists())
        for skills in (self.home / ".claude" / "skills", self.home / ".agents" / "skills",
                       self.home / ".gemini" / "skills"):
            self.assert_skills(skills)
        self.run_script("uninstall.sh", "--target", "all", env=env)
        self.assertTrue((mine / "SKILL.md").exists())
        self.assertTrue((self.home / ".claude" / "agents" / "helper.md").exists())
        for skills in (self.home / ".agents" / "skills", self.home / ".gemini" / "skills"):
            self.assertFalse(list(skills.iterdir()))

    def test_bad_target_fails(self):
        r = subprocess.run(["bash", str(ROOT / "install.sh"), "--target", "vscode"], env=self.env,
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--target", r.stderr)


class ManifestTests(unittest.TestCase):
    def test_gemini_extension_manifest(self):
        m = json.loads((ROOT / "gemini-extension.json").read_text(encoding="utf-8"))
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertRegex(m["name"], r"^[a-z0-9-]+$")
        self.assertEqual(m["name"], plugin["name"])
        self.assertEqual(m["version"], plugin["version"])
        self.assertTrue(m["description"])
        self.assertTrue((ROOT / m.get("contextFileName", "GEMINI.md")).is_file())

    def test_readme_install_commands_match_manifests(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        plugin = market["plugins"][0]["name"]
        self.assertIn(f"/plugin install {plugin}@{market['name']}", readme)
        for target in ("claude", "codex", "gemini"):
            self.assertIn(f"./install.sh --target {target}", readme)
        self.assertIn(f"{len(SKILLS)} skills", readme)
        self.assertIn(f"{len(AGENTS)} specialist", readme)
        for name in SKILLS + AGENTS:
            self.assertIn(f"`{name}`", readme, name)


if __name__ == "__main__":
    unittest.main()
