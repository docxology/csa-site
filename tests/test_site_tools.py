"""Real-file controls for the CSA site release seal tools."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from site_release import (  # noqa: E402
    RELEASE_PATH,
    build_release,
    deploy_files,
    public_files,
    seal_for,
    sha256_file,
)
from stage_site import stage  # noqa: E402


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

    def test_deploy_files_excludes_maintainer_content(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "assets").mkdir()
            (root / "docs").mkdir()
            (root / "tools").mkdir()
            (root / ".github" / "ISSUE_TEMPLATE").mkdir(parents=True)
            (root / "index.html").write_text("index", encoding="utf-8")
            (root / "styles.css").write_text("body{}", encoding="utf-8")
            (root / "assets" / "release.json").write_text("{}", encoding="utf-8")
            (root / "assets" / "mark.svg").write_text("<svg/>", encoding="utf-8")
            (root / "CNAME").write_text("example.test", encoding="utf-8")
            (root / ".nojekyll").write_text("", encoding="utf-8")
            (root / "docs" / "guide.md").write_text("x", encoding="utf-8")
            (root / "tools" / "tool.py").write_text("x", encoding="utf-8")
            (root / "AGENTS.md").write_text("x", encoding="utf-8")
            (root / ".github" / "ISSUE_TEMPLATE" / "training-request.yml").write_text("name: Training request\n", encoding="utf-8")
            self.assertEqual(
                deploy_files(root),
                [
                    ".nojekyll",
                    "CNAME",
                    "assets/mark.svg",
                    "assets/release.json",
                    "index.html",
                    "styles.css",
                ],
            )

    def test_stage_site_copies_only_deploy_files(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            base = Path(name)
            root = base / "site"
            output = base / "staged"
            (root / "docs").mkdir(parents=True)
            (root / "index.html").write_text("index", encoding="utf-8")
            (root / "CNAME").write_text("example.test", encoding="utf-8")
            (root / ".nojekyll").write_text("", encoding="utf-8")
            (root / "docs" / "secret.md").write_text("not deployed", encoding="utf-8")
            count = stage(root, output)
            self.assertEqual(count, 3)
            self.assertTrue((output / "index.html").is_file())
            self.assertTrue((output / "CNAME").is_file())
            self.assertTrue((output / ".nojekyll").is_file())
            self.assertFalse((output / "docs").exists())
            self.assertFalse((output / "docs" / "secret.md").exists())

    def test_staging_refuses_populated_directories_and_preserves_files(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            base = Path(name)
            root = base / "site"
            root.mkdir()
            (root / "index.html").write_text("new", encoding="utf-8")
            for filename in (".keep", "index.html", "other-project/source.txt"):
                with self.subTest(filename=filename):
                    output = base / ("staged-" + Path(filename).name)
                    original = output / filename
                    original.parent.mkdir(parents=True)
                    original.write_text("original", encoding="utf-8")
                    with self.assertRaisesRegex(SystemExit, "new or empty"):
                        stage(root, output)
                    self.assertEqual(original.read_text(encoding="utf-8"), "original")
                    self.assertEqual([p for p in output.rglob("*") if p.is_file()], [original])

    def test_staging_accepts_empty_directories_and_refuses_unsafe_targets(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            base = Path(name)
            root = base / "site"
            root.mkdir()
            source = root / "index.html"
            source.write_text("index", encoding="utf-8")
            output = root / "_site"
            output.mkdir()
            alias = base / "alias"
            alias.symlink_to(output, target_is_directory=True)
            for target in (alias, root, base, source):
                with self.subTest(target=target), self.assertRaises(SystemExit):
                    stage(root, target)
            self.assertEqual(list(output.iterdir()), [])
            self.assertEqual(stage(root, output), 1)
            self.assertEqual(list(output.iterdir()), [output / "index.html"])
            with self.assertRaises(SystemExit):
                stage(root, output)
            self.assertEqual((output / "index.html").read_text(encoding="utf-8"), "index")

    def test_contact_page_publishes_role_email_routes(self) -> None:
        contact = (ROOT / "contact" / "index.html").read_text(encoding="utf-8")
        for local in ("hello", "admin", "security", "training"):
            self.assertIn(
                f'href="mailto:{local}@cognitivesecurity.agency"', contact
            )
        security_txt = (ROOT / ".well-known" / "security.txt").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            "Contact: mailto:security@cognitivesecurity.agency", security_txt
        )
        self.assertIn(
            "Contact: https://cognitivesecurity.agency/contact/#security-title",
            security_txt,
        )

    def test_invitation_record_matches_provenance_page(self) -> None:
        record = json.loads(
            (ROOT / "assets" / "invitation.json").read_text(encoding="utf-8")
        )
        provenance = (ROOT / "provenance" / "index.html").read_text(encoding="utf-8")
        for value in (
            record["edition"],
            record["document_id"],
            record["source_sha256"],
            record["final_pdf_sha256"],
            record["scan_sheet_sha256"],
            record["timestamp_utc"],
        ):
            self.assertIn(f"<code>{value}</code>", provenance)


if __name__ == "__main__":
    unittest.main()
