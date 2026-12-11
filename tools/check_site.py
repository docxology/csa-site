"""Check the public CSA site before release.

Run from the repository root with the standard library only:

    python3 tools/check_site.py
"""

from __future__ import annotations

import json
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from site_release import (
    RELEASE_PATH,
    SEAL_RECIPE,
    public_files,
    seal_for,
    sha256_file,
)

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://cognitivesecurity.agency/"
SITE_ROOTS = (SITE.rstrip("/"), "https://docxology.github.io/csa-site")

INDEXED_PAGES = (
    "index.html",
    "method/index.html",
    "charter/index.html",
    "software/index.html",
    "hardware/index.html",
    "provenance/index.html",
    "contact/index.html",
)
REQUIRED_PAGES = INDEXED_PAGES + ("404.html",)
SITEMAP_URLS = tuple(f"{SITE}{page.removesuffix('index.html')}" for page in INDEXED_PAGES)
INVITATION_VALUES = (
    "CSA-INV-2026-06",
    "5463b4b44d9345e4f96844c3ed702570",
    "a4e1df7b49c14f05be13d02bf4e412463055b5304c77a8a4a46b4cd4a93add4e",
    "adfd54c34325318df223f2216d8e4b70a15cde88a625e6d1ddfdff454a5fad52",
    "d15a69d207e8443babbf2d63b96ebeb1a971444f2267f5100cbc2dfebe534637",
)
HASH_RE = re.compile(r"^[a-f0-9]{64}$")


class PageParser(HTMLParser):
    """Collect the attributes and text needed by the site checks."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []
        self.aria_current = 0
        self.aria_current_values = []
        self.tags = []
        self.title = ""
        self.code_values = []
        self._code_depth = 0
        self._code_parts = []
        self._title_depth = 0
        self._title_parts = []

    def handle_starttag(self, tag, attrs):
        attributes = {name: (value if value is not None else "") for name, value in attrs}
        self.tags.append((tag, attributes))

        if "id" in attributes:
            self.ids.append(attributes["id"])
        if "aria-current" in attributes:
            self.aria_current += 1
            self.aria_current_values.append(attributes["aria-current"])
        for attribute in ("href", "src"):
            if attribute in attributes:
                self.links.append((tag, attribute, attributes[attribute]))

        if tag == "title":
            self._title_depth += 1
        if tag == "code":
            if self._code_depth == 0:
                self._code_parts = []
            self._code_depth += 1

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data):
        if self._title_depth:
            self._title_parts.append(data)
        if self._code_depth:
            self._code_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "title" and self._title_depth:
            self._title_depth -= 1
            if self._title_depth == 0:
                self.title = "".join(self._title_parts).strip()
                self._title_parts = []
        if tag == "code" and self._code_depth:
            self._code_depth -= 1
            if self._code_depth == 0:
                self.code_values.append("".join(self._code_parts).strip())
                self._code_parts = []


def local_target(root, page, value):
    """Return (repo path, fragment) for a local reference, or None if external."""
    value = value.strip()
    if not value:
        return None

    lower = value.lower()
    if lower.startswith(("mailto:", "data:", "javascript:", "tel:", "blob:")):
        return None
    if value.startswith("//"):
        return None

    absolute = False
    if lower.startswith(("http://", "https://")):
        site_root = next((site_root for site_root in SITE_ROOTS if lower.startswith(site_root)), None)
        if site_root is None:
            return None
        rest = value[len(site_root):]
        if rest and not rest.startswith(("/", "?", "#")):
            return None
        relative = rest[1:] if rest.startswith("/") else rest
        absolute = True
    else:
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", value):
            return None
        relative = value

    parts = urlsplit(relative)
    path = unquote(parts.path)
    fragment = unquote(parts.fragment)

    if path.startswith("/"):
        if path.startswith("/csa-site/"):
            path = path[len("/csa-site/"):]
        elif path == "/csa-site":
            path = ""
        else:
            path = path[1:]
        absolute = True

    base = "" if absolute else posixpath.dirname(page)

    if not path and not absolute:
        target = page
    elif path:
        target = posixpath.normpath(posixpath.join(base, path))
    else:
        target = posixpath.normpath(base or ".")
    if target == ".":
        target = ""
    if target == ".." or target.startswith("../"):
        return target, fragment

    if path.endswith("/") or not target or (root / target).is_dir():
        target = posixpath.join(target, "index.html") if target else "index.html"
    return target, fragment


def hash_pairs(node):
    """Yield every path/sha256 pair in a nested manifest structure."""
    if isinstance(node, dict):
        path = node.get("path")
        digest = node.get("sha256")
        if isinstance(path, str) and isinstance(digest, str):
            yield path, digest
        for value in node.values():
            yield from hash_pairs(value)
    elif isinstance(node, list):
        for value in node:
            yield from hash_pairs(value)


class SiteCheck:
    def __init__(self, root):
        self.root = Path(root)
        self.failures = []
        self.pages = {}
        self.link_count = 0
        self.manifest_hash_count = 0
        self.release_file_count = 0

    def fail(self, message):
        self.failures.append(message)

    def path(self, relative):
        return self.root / relative

    def read_text(self, relative):
        try:
            return self.path(relative).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            self.fail(f"{relative}: cannot read file ({error})")
            return None

    def read_json(self, relative):
        text = self.read_text(relative)
        if text is None:
            return None
        try:
            return json.loads(text)
        except json.JSONDecodeError as error:
            self.fail(f"{relative}: invalid JSON ({error})")
            return None

    def parse_page(self, relative):
        if relative in self.pages:
            return self.pages[relative]
        text = self.read_text(relative)
        if text is None:
            self.pages[relative] = None
            return None
        parser = PageParser()
        try:
            parser.feed(text)
            parser.close()
        except Exception as error:
            self.fail(f"{relative}: cannot parse HTML ({error})")
            self.pages[relative] = None
            return None
        self.pages[relative] = parser
        return parser

    def check_required_pages(self):
        for page in REQUIRED_PAGES:
            if not self.path(page).is_file():
                self.fail(f"{page}: required page is missing")

    def check_links(self):
        for page in REQUIRED_PAGES:
            if not self.path(page).is_file():
                continue
            parser = self.parse_page(page)
            if parser is None:
                continue
            for tag, attribute, value in parser.links:
                resolved = local_target(self.root, page, value)
                if resolved is None:
                    continue
                target, fragment = resolved
                self.link_count += 1
                if target == ".." or target.startswith("../"):
                    self.fail(
                        f'{page}: <{tag} {attribute}="{value}"> leaves the site root'
                    )
                    continue
                if not self.path(target).is_file():
                    self.fail(
                        f'{page}: <{tag} {attribute}="{value}"> '
                        f"does not resolve to {target}"
                    )
                    continue
                if fragment and target.endswith(".html"):
                    target_parser = self.parse_page(target)
                    if target_parser is None:
                        continue
                    if fragment not in target_parser.ids:
                        self.fail(
                            f'{page}: <{tag} {attribute}="{value}"> '
                            f"points to missing id #{fragment} in {target}"
                        )

    def check_ids(self):
        for page in REQUIRED_PAGES:
            if not self.path(page).is_file():
                continue
            parser = self.parse_page(page)
            if parser is None:
                continue
            counts = Counter(parser.ids)
            for value, count in counts.items():
                if count > 1:
                    self.fail(
                        f'{page}: duplicate id "{value}" appears {count} times'
                    )

    def check_aria_current(self):
        for page in REQUIRED_PAGES:
            if not self.path(page).is_file():
                continue
            parser = self.parse_page(page)
            if parser is None:
                continue
            if page == "404.html":
                if parser.aria_current:
                    self.fail(f"{page}: must not set aria-current")
            elif parser.aria_current != 1:
                self.fail(
                    f"{page}: expected exactly one aria-current, "
                    f"found {parser.aria_current}"
                )
            elif parser.aria_current_values != ["page"]:
                self.fail(
                    f'{page}: aria-current must be "page", '
                    f"found {parser.aria_current_values!r}"
                )

    def meta_values(self, parser, attribute, key):
        return [
            attributes.get("content", "").strip()
            for tag, attributes in parser.tags
            if tag == "meta"
            and attributes.get(attribute, "").lower() == key
            and attributes.get("content", "").strip()
        ]

    def link_hrefs(self, parser, rel):
        hrefs = []
        for tag, attributes in parser.tags:
            if tag != "link":
                continue
            if rel not in attributes.get("rel", "").lower().split():
                continue
            href = attributes.get("href", "").strip()
            if href:
                hrefs.append(href)
        return hrefs

    def check_head(self):
        required_meta = (
            ("name", "description", 'meta name="description"'),
            ("property", "og:title", 'meta property="og:title"'),
            ("property", "og:description", 'meta property="og:description"'),
            ("property", "og:image", 'meta property="og:image"'),
            ("name", "twitter:card", 'meta name="twitter:card"'),
        )
        required_links = (
            ("canonical", 'link rel="canonical"'),
            ("stylesheet", 'link rel="stylesheet"'),
            ("icon", 'link rel="icon"'),
        )
        for page in INDEXED_PAGES:
            if not self.path(page).is_file():
                continue
            parser = self.parse_page(page)
            if parser is None:
                continue
            if not parser.title:
                self.fail(f"{page}: missing or empty <title>")
            for attribute, key, label in required_meta:
                if not self.meta_values(parser, attribute, key):
                    self.fail(f"{page}: missing or empty {label}")
            for rel, label in required_links:
                if not self.link_hrefs(parser, rel):
                    self.fail(f"{page}: missing or empty {label}")

    def check_manifest(self):
        relative = "assets/marks/manifest.json"
        manifest = self.read_json(relative)
        if manifest is None:
            return None
        if not isinstance(manifest, dict):
            self.fail(f"{relative}: expected a JSON object")
            return None

        pairs = list(hash_pairs(manifest))
        if not pairs:
            self.fail(f"{relative}: no path/sha256 entries")
        for path, digest in pairs:
            self.manifest_hash_count += 1
            if not HASH_RE.fullmatch(digest):
                self.fail(f"{relative}: invalid SHA-256 for {path}")
                continue
            if path.startswith("/") or path == ".." or path.startswith("../"):
                self.fail(f"{relative}: {path} is outside the site root")
                continue
            target = self.path(path)
            if not target.is_file():
                self.fail(f"{relative}: {path} is missing")
                continue
            if sha256_file(target) != digest:
                self.fail(f"{relative}: {path} digest does not match")
        return manifest

    def check_release(self, manifest):
        release = self.read_json(RELEASE_PATH)
        if release is None:
            return
        if not isinstance(release, dict):
            self.fail(f"{RELEASE_PATH}: expected a JSON object")
            return

        if release.get("schema_version") != 1:
            self.fail(f"{RELEASE_PATH}: schema_version must be 1")
        if release.get("algorithm") != "sha256":
            self.fail(f'{RELEASE_PATH}: algorithm must be "sha256"')
        if release.get("seal_recipe") != SEAL_RECIPE:
            self.fail(f"{RELEASE_PATH}: seal_recipe does not match the recipe")
        if not isinstance(release.get("edition"), str) or not release["edition"]:
            self.fail(f"{RELEASE_PATH}: edition is missing")

        files = release.get("files")
        if not isinstance(files, dict) or not files:
            self.fail(f"{RELEASE_PATH}: files map is missing or empty")
            return
        self.release_file_count = len(files)

        sealable = {}
        for path, digest in files.items():
            if not isinstance(path, str) or not path:
                self.fail(f"{RELEASE_PATH}: invalid file path {path!r}")
                continue
            if not isinstance(digest, str) or not HASH_RE.fullmatch(digest):
                self.fail(f"{RELEASE_PATH}: invalid SHA-256 for {path}")
                continue
            sealable[path] = digest

            if path.startswith("/") or path == ".." or path.startswith("../"):
                self.fail(f"{RELEASE_PATH}: {path} is outside the site root")
                continue
            target = self.path(path)
            if not target.is_file():
                self.fail(f"{RELEASE_PATH}: {path} is missing")
                continue
            if sha256_file(target) != digest:
                self.fail(f"{RELEASE_PATH}: {path} digest does not match")

        expected = set(public_files(self.root))
        actual = set(files)
        for path in sorted(expected - actual):
            self.fail(f"{RELEASE_PATH}: does not cover {path}")
        for path in sorted(actual - expected, key=str):
            self.fail(f"{RELEASE_PATH}: lists a non-public file {path!r}")

        if len(sealable) == len(files):
            if seal_for(sealable) != release.get("seal"):
                self.fail(f"{RELEASE_PATH}: seal does not match the file list")
        else:
            self.fail(
                f"{RELEASE_PATH}: seal not checked because the file map is invalid"
            )

        if manifest is not None and release.get("edition") != manifest.get("edition"):
            self.fail(
                f"{RELEASE_PATH}: edition {release.get('edition')!r} does not match "
                f"manifest edition {manifest.get('edition')!r}"
            )

    def check_sitemap(self):
        relative = "sitemap.xml"
        if not self.path(relative).is_file():
            self.fail(f"{relative}: required file is missing")
            return
        try:
            tree = ET.parse(self.path(relative))
        except (ET.ParseError, OSError, UnicodeError) as error:
            self.fail(f"{relative}: cannot parse ({error})")
            return
        locs = {
            element.text.strip()
            for element in tree.getroot().iter()
            if isinstance(element.tag, str)
            and element.tag.rsplit("}", 1)[-1] == "loc"
            and element.text
        }
        for url in SITEMAP_URLS:
            if url not in locs:
                self.fail(f"{relative}: missing sitemap URL {url}")

    def check_robots(self):
        relative = "robots.txt"
        if not self.path(relative).is_file():
            self.fail(f"{relative}: required file is missing")
            return
        text = self.read_text(relative)
        if text is None:
            return
        lines = {re.sub(r"\s+", "", line).lower() for line in text.splitlines()}
        expected = re.sub(r"\s+", "", f"Sitemap: {SITE}sitemap.xml").lower()
        if expected not in lines:
            self.fail(f"{relative}: missing the sitemap line for {SITE}sitemap.xml")

    def check_security(self):
        relative = ".well-known/security.txt"
        if not self.path(relative).is_file():
            self.fail(f"{relative}: required file is missing")

    def check_invitation(self):
        relative = "provenance/index.html"
        if not self.path(relative).is_file():
            return
        parser = self.parse_page(relative)
        if parser is None:
            return
        for value in INVITATION_VALUES:
            if value not in parser.code_values:
                self.fail(
                    f'{relative}: missing contiguous <code> value "{value}"'
                )

    def run(self):
        self.check_required_pages()
        self.check_links()
        self.check_ids()
        self.check_aria_current()
        self.check_head()
        manifest = self.check_manifest()
        self.check_release(manifest)
        self.check_sitemap()
        self.check_robots()
        self.check_security()
        self.check_invitation()
        return self.failures


def main():
    checker = SiteCheck(ROOT)
    failures = checker.run()
    if failures:
        print(f"FAIL: {len(failures)} problem(s)")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    print(
        f"PASS: {len(REQUIRED_PAGES)} pages ({len(INDEXED_PAGES)} indexed), "
        f"{checker.link_count} local references, "
        f"{checker.manifest_hash_count} manifest hashes, "
        f"{checker.release_file_count} release files"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
