"""Exercise the offline verification commands against temporary source files."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class VerificationTests(unittest.TestCase):
    def test_browser_release_verifier(self) -> None:
        result = subprocess.run(
            ["node", str(Path(__file__).with_name("release_verifier.cjs"))],
            cwd=self.root, capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def run_script(self, name, *args, expected=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / name), *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout

    @unittest.skipUnless(sys.version_info >= (3, 11), "the version checker uses tomllib")
    def test_version_check_includes_codemeta(self) -> None:
        (self.root / "pyproject.toml").write_text(
            '[project]\nversion = "2026.12.29"\n', encoding="utf-8"
        )
        metadata = self.root / "codemeta.json"
        self.assertIn("SKIP codemeta.json", self.run_script("check_versioning.py"))
        metadata.write_text('{"version": "2026.12.29"}', encoding="utf-8")
        self.assertIn("PASS codemeta.json", self.run_script("check_versioning.py"))
        for value in ('{"version": "1.0.0"}', '{}', '[]', '{'):
            with self.subTest(value=value):
                metadata.write_text(value, encoding="utf-8")
                self.assertIn("FAIL codemeta.json", self.run_script("check_versioning.py", expected=1))

    def test_check_rejects_changed_or_missing_inputs_and_missing_digests(self) -> None:
        base = self.root / "docs/manuscript"
        base.mkdir(parents=True)
        (base / "README.md").write_text("Read me", encoding="utf-8")
        (base / "section.md").write_text("# Section", encoding="utf-8")
        (base / "references.bib").write_text("@book{one, title={One}}\n", encoding="utf-8")
        (base / "config.yaml").write_text(
            'paper: {title: Sample, version: "1.2.3"}\nauthors: [{name: Author}]\n'
            "files: [section.md]\n", encoding="utf-8"
        )
        script = "render_manuscript.py"
        self.run_script(script, "--formats", "md")
        self.run_script(script, "--check")
        manifest = self.root / "output/manuscript/render_manifest.json"
        original = manifest.read_bytes()
        for field, filename in (("bibliography", "references.bib"), ("config", "config.yaml")):
            with self.subTest(field=field):
                path = base / filename
                content = path.read_bytes()
                path.write_bytes(content + b"\n")
                failure = f"[FAIL] manuscript.render.{field}"
                self.assertIn(failure, self.run_script(script, "--check", expected=1))
                path.unlink()
                self.assertIn(failure, self.run_script(script, "--check", expected=1))
                path.write_bytes(content)
                data = json.loads(original)
                del data[field]
                manifest.write_text(json.dumps(data), encoding="utf-8")
                self.assertIn(failure, self.run_script(script, "--check", expected=1))
                manifest.write_bytes(original)
        self.run_script(script, "--check")
