"""Write the public release record to assets/release.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from site_release import RELEASE_PATH, build_release


def main():
    root = Path(__file__).resolve().parent.parent
    release = build_release(root)
    destination = root / RELEASE_PATH
    destination.write_text(
        json.dumps(release, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"Wrote {RELEASE_PATH}: {len(release['files'])} files, "
        f"seal {release['seal']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
