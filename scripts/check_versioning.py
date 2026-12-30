#!/usr/bin/env python3
"""Check package, CodeMeta, citation and changelog versions against pyproject.toml."""
from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

VERSION_PATTERN = re.compile(r"^(?:\d{4}\.\d{1,2}\.\d{1,2}(?:\.\d+)?|\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?)$")

def main() -> int:
    root = Path(".").resolve()
    ok = True
    version = None
    pp = root / "pyproject.toml"
    if pp.is_file():
        try:
            version = tomllib.loads(pp.read_text(encoding="utf-8")).get("project", {}).get("version")
        except Exception as e:
            print(f"FAIL pyproject parse: {e}"); ok = False
    if not isinstance(version, str) or not VERSION_PATTERN.match(version):
        print(f"FAIL pyproject version invalid: {version!r}"); ok = False
    else:
        print(f"PASS pyproject version: {version}")
    src = root / "src"
    if src.is_dir():
        for p in sorted(src.glob("*/__init__.py")):
            m = re.search(r'^__version__\s*=\s*["\']([^"\']+)["\']', p.read_text(encoding="utf-8"), re.M)
            if m and m.group(1) != version:
                print(f"FAIL {p.relative_to(root)} __version__ {m.group(1)!r} != {version!r}"); ok = False
            elif m:
                print(f"PASS {p.relative_to(root)} __version__: {m.group(1)}")
    codemeta = root / "codemeta.json"
    if codemeta.exists():
        try:
            metadata = json.loads(codemeta.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            print(f"FAIL codemeta.json parse: {error}")
            ok = False
        else:
            declared = metadata.get("version") if isinstance(metadata, dict) else None
            if declared != version:
                print(f"FAIL codemeta.json version {declared!r} != {version!r}")
                ok = False
            else:
                print(f"PASS codemeta.json version: {declared}")
    else:
        print("SKIP codemeta.json (recommended file absent)")
    cit = root / "CITATION.cff"
    if cit.is_file():
        m = re.search(r'^version:\s*["\']?([^"\'\s#]+)', cit.read_text(encoding="utf-8"), re.M)
        cv = m.group(1) if m else None
        if cv != version:
            print(f"FAIL CITATION.cff version {cv!r} != {version!r}"); ok = False
        else:
            print(f"PASS CITATION.cff version: {cv}")
    ch = root / "CHANGELOG.md"
    if ch.is_file():
        vs = [m.group(1).strip() for m in re.finditer(r"^##\s+\[?([^\]\s]+)\]?", ch.read_text(encoding="utf-8"), re.M) if m.group(1).strip().lower() != "unreleased"]
        newest = vs[0] if vs else None
        if newest != version:
            print(f"FAIL CHANGELOG newest {newest!r} != {version!r}"); ok = False
        else:
            print(f"PASS CHANGELOG newest: {newest}")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
