"""Real-file controls for the CSA site release seal tools."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from site_release import RELEASE_PATH, build_release, public_files, seal_for, sha256_file  # noqa: E402


class SiteReleaseToolTests(unittest.TestCase):
    def test_sha256_file_matches_known_digest(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "sample.txt"
            path.write_bytes(b"abc")
            self.assertEqual(sha256_file(path), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_public_files_excludes_release_record_and_sorts(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "assets").mkdir()
            (root / "index.html").write_text("index", encoding="utf-8")
            (root / "assets" / "release.json").write_text("{}", encoding="utf-8")
            self.assertEqual(public_files(root), ["index.html"])

    def test_seal_changes_when_a_public_file_changes(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "index.html").write_text("one", encoding="utf-8")
            (root / "styles.css").write_text("body{}", encoding="utf-8")
            first = build_release(root)
            (root / "index.html").write_text("two", encoding="utf-8")
            second = build_release(root)
            self.assertNotEqual(first["seal"], second["seal"])
            self.assertNotEqual(first["files"]["index.html"], second["files"]["index.html"])
            self.assertEqual(first["seal"], seal_for(first["files"]))
            self.assertNotIn(RELEASE_PATH, first["files"])

    def test_committed_release_record_is_current(self) -> None:
        committed = json.loads((ROOT / RELEASE_PATH).read_text(encoding="utf-8"))
        rebuilt = build_release(ROOT)
        self.assertEqual(committed["seal"], rebuilt["seal"])
        self.assertEqual(committed["files"], rebuilt["files"])


if __name__ == "__main__":
    unittest.main()
