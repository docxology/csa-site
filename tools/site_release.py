"""Build the public release record for the CSA site."""

from __future__ import annotations

import hashlib
from pathlib import Path

RELEASE_PATH = "assets/release.json"

SEAL_RECIPE = (
    'SHA-256 of UTF-8 text: for each path sorted ascending, '
    '"<path> <sha256>\\n"'
)

DEPLOY_EXTRA = (RELEASE_PATH, "CNAME", ".nojekyll")

_FIXED_PATTERNS = (
    "*.html",
    "*/*.html",
    "styles.css",
    "favicon.svg",
    "apple-touch-icon.png",
    "robots.txt",
    "sitemap.xml",
    ".well-known/security.txt",
)


def sha256_file(path):
    """Return the lowercase SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def public_files(root):
    """Return sorted POSIX paths for every public site file."""
    root = Path(root)
    paths = set()
    for pattern in _FIXED_PATTERNS:
        paths.update(path for path in root.glob(pattern) if path.is_file())

    assets = root / "assets"
    if assets.is_dir():
        paths.update(path for path in assets.glob("**/*") if path.is_file())

    relative = {path.relative_to(root).as_posix() for path in paths}
    relative.discard(RELEASE_PATH)
    return sorted(relative)


def deploy_files(root):
    """Return sorted paths copied into the GitHub Pages deploy artifact."""
    root = Path(root)
    paths = set(public_files(root))
    for name in DEPLOY_EXTRA:
        if (root / name).is_file():
            paths.add(name)
    return sorted(paths)


def seal_for(files):
    """Compute the release seal from a path-to-digest mapping."""
    text = "".join(f"{path} {files[path]}\n" for path in sorted(files))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_release(root, edition="CSA-SITE-02"):
    """Return the complete release record for a site checkout."""
    root = Path(root)
    files = {path: sha256_file(root / path) for path in public_files(root)}
    return {
        "schema_version": 1,
        "edition": edition,
        "algorithm": "sha256",
        "seal_recipe": SEAL_RECIPE,
        "files": files,
        "seal": seal_for(files),
    }
