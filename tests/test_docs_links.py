"""Documentation checks: relative Markdown links and edition consistency."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)


def markdown_files():
    yield ROOT / "README.md"
    yield ROOT / "SECURITY.md"
    yield from sorted((ROOT / "docs").rglob("*.md"))


class DocsLinkTests(unittest.TestCase):
    def test_relative_markdown_links_resolve(self) -> None:
        missing = []
        for path in markdown_files():
            if not path.is_file():
                continue
            text = FENCE_RE.sub("", path.read_text(encoding="utf-8"))
            for target in LINK_RE.findall(text):
                target = target.strip("<>")
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                relative = unquote(target.split("#", 1)[0])
                if not relative:
                    continue
                resolved = (path.parent / relative).resolve()
                if not resolved.exists():
                    missing.append(f"{path.relative_to(ROOT)} -> {target}")
        self.assertEqual(missing, [], "broken relative links:\n" + "\n".join(missing))

    def test_invitation_record_consistent_with_provenance_and_docs(self) -> None:
        record = json.loads(
            (ROOT / "assets" / "invitation.json").read_text(encoding="utf-8")
        )
        provenance = (ROOT / "provenance" / "index.html").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for value in (
            record["edition"],
            record["document_id"],
            record["source_sha256"],
            record["final_pdf_sha256"],
            record["scan_sheet_sha256"],
            record["timestamp_utc"],
        ):
            self.assertIn(value, provenance)
            self.assertIn(value, readme)
        self.assertEqual(record["source_file"], "Invitation-base.pdf")
        self.assertEqual(record["secure_pdf"], "CSA-Invitation.pdf")
        self.assertEqual(record["scan_sheet"], "CSA-Invitation-scan-sheet.pdf")


if __name__ == "__main__":
    unittest.main()
