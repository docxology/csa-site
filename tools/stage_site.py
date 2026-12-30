#!/usr/bin/env python3
"""Copy only the reader-facing site files into a deploy directory."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from site_release import deploy_files


def stage(root: Path, output: Path) -> int:
    root = Path(root).resolve()
    output = Path(output)
    if output.is_symlink():
        raise SystemExit(f"refusing to stage into a symlink: {output}")
    output = output.resolve()
    if output == root or output in root.parents:
        raise SystemExit(f"refusing to stage into {output}: must be a separate directory")
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise SystemExit(f"refusing to stage into {output}: use a new or empty directory")
    files = deploy_files(root)
    for relative in files:
        source = root / relative
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    return len(files)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--output", type=Path, required=True, help="new or empty staging directory")
    args = parser.parse_args(argv)
    count = stage(args.root, args.output)
    print(f"Staged {count} reader-facing files in {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
