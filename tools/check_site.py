"""Check the public CSA site before release.

Run from the repository root with the standard library only:

    python3 tools/check_site.py
"""

from __future__ import annotations

import base64
import hashlib
import json
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date, datetime, timezone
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
APEX_HOST = "cognitivesecurity.agency"
SITE = f"https://{APEX_HOST}/"
LEGACY_ROOT = "https://docxology.github.io/csa-site"
SITE_ROOTS = (SITE.rstrip("/"), LEGACY_ROOT)

INDEXED_PAGES = (
    "index.html",
    "cognitive/index.html",
    "security/index.html",
    "agency/index.html",
    "projects/index.html",
    "software/index.html",
    "hardware/index.html",
    "training/index.html",
    "method/index.html",
    "about/index.html",
    "charter/index.html",
    "provenance/index.html",
    "contact/index.html",
)
REQUIRED_PAGES = INDEXED_PAGES + ("404.html",)
SITEMAP_URLS = tuple(f"{SITE}{page.removesuffix('index.html')}" for page in INDEXED_PAGES)
PAGE_URLS = dict(zip(INDEXED_PAGES, SITEMAP_URLS))
SOCIAL_CARD_URL = f"{SITE}assets/social-card.png"
SECURITY_TXT_URL = f"{SITE}.well-known/security.txt"
SECURITY_CONTACT_EMAIL = "mailto:security@cognitivesecurity.agency"
DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
INVITATION_RECORD = "assets/invitation.json"
SECURITY_POLICY_URL = "https://github.com/docxology/csa-site/blob/main/SECURITY.md"
REFERRER_POLICY = "strict-origin-when-cross-origin"
HASH_RE = re.compile(r"^[a-f0-9]{64}$")
RECORD_HASH_RE = re.compile(r"^[a-f0-9]{64}$")
DOCUMENT_ID_RE = re.compile(r"^[a-f0-9]{32}$")
COMMIT_RE = re.compile(r"^[a-f0-9]{40}$")
EDITION_RE = re.compile(r"^CSA-INV-\d{4}-\d{2}$")
INLINE_SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.S | re.I)
ATTR_SRC_RE = re.compile(r"\bsrc\s*=", re.I)
LD_JSON_RE = re.compile(r"\btype\s*=\s*[\"']?application/ld\+json\b", re.I)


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
        self.json_ld = []
        self.code_values = []
        self._code_depth = 0
        self._code_parts = []
        self._title_depth = 0
        self._title_parts = []
        self._script_is_json_ld = False
        self._script_parts = []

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
        if tag == "script":
            self._script_is_json_ld = (
                attributes.get("type", "").strip().lower() == "application/ld+json"
            )
            self._script_parts = []

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data):
        if self._title_depth:
            self._title_parts.append(data)
        if self._code_depth:
            self._code_parts.append(data)
        if self._script_is_json_ld:
            self._script_parts.append(data)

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
        if tag == "script" and self._script_is_json_ld:
            self.json_ld.append("".join(self._script_parts).strip())
            self._script_is_json_ld = False
            self._script_parts = []


def uses_legacy_origin(value):
    """Return True when a URL points at the legacy GitHub Pages origin."""
    lower = value.strip().lower()
    return lower == LEGACY_ROOT or lower.startswith(f"{LEGACY_ROOT}/")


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


def json_ld_values(node, keys):
    """Yield every (key, string value) pair for the selected JSON-LD keys."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in keys and isinstance(value, str):
                yield key, value
            yield from json_ld_values(value, keys)
    elif isinstance(node, list):
        for value in node:
            yield from json_ld_values(value, keys)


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
                if page == "404.html" and uses_legacy_origin(value):
                    self.fail(
                        f'{page}: <{tag} {attribute}="{value}"> '
                        f"must use the apex origin {SITE}"
                    )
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
            ("name", "twitter:image", 'meta name="twitter:image"'),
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
            expected_url = PAGE_URLS[page]
            if not parser.title:
                self.fail(f"{page}: missing or empty <title>")
            for attribute, key, label in required_meta:
                if not self.meta_values(parser, attribute, key):
                    self.fail(f"{page}: missing or empty {label}")
            for rel, label in required_links:
                if not self.link_hrefs(parser, rel):
                    self.fail(f"{page}: missing or empty {label}")
            for href in self.link_hrefs(parser, "canonical"):
                if href != expected_url:
                    self.fail(
                        f'{page}: canonical href {href!r} must be {expected_url!r}'
                    )
            expected_meta = (
                ("property", "og:url", expected_url, "page URL"),
                ("property", "og:image", SOCIAL_CARD_URL, "social card"),
                ("name", "twitter:image", SOCIAL_CARD_URL, "social card"),
            )
            for attribute, key, expected, label in expected_meta:
                for value in self.meta_values(parser, attribute, key):
                    if value != expected:
                        self.fail(
                            f"{page}: {key} ({label}) content {value!r} "
                            f"must be {expected!r}"
                        )
            self.check_json_ld(page, parser, expected_url)

    def check_security_headers(self):
        for page in REQUIRED_PAGES:
            if not self.path(page).is_file():
                continue
            parser = self.parse_page(page)
            if parser is None:
                continue
            for tag, attributes in parser.tags:
                for name in attributes:
                    if name.lower().startswith("on"):
                        self.fail(f"{page}: inline event handler attribute {name!r} on <{tag}> is not allowed")
                    if name.lower() == "style":
                        self.fail(f"{page}: inline style attribute on <{tag}> is not allowed")
            referrers = self.meta_values(parser, "name", "referrer")
            if referrers != [REFERRER_POLICY]:
                self.fail(
                    f'{page}: meta name="referrer" must be exactly {REFERRER_POLICY!r}'
                )
            csp_values = self.meta_values(
                parser, "http-equiv", "content-security-policy"
            )
            if len(csp_values) != 1:
                self.fail(
                    f"{page}: expected exactly one Content-Security-Policy meta tag"
                )
                continue
            directives = {}
            for part in csp_values[0].split(";"):
                tokens = part.strip().split()
                if tokens:
                    directives[tokens[0].lower()] = tokens[1:]
            expected_directives = (
                ("default-src", ["'self'"]),
                ("style-src", ["'self'"]),
                ("font-src", ["'self'"]),
                ("connect-src", ["'self'"]),
                ("object-src", ["'none'"]),
                ("base-uri", ["'self'"]),
                ("form-action", ["'self'"]),
                ("frame-src", ["'none'"]),
            )
            for name, expected in expected_directives:
                if directives.get(name) != expected:
                    self.fail(
                        f"{page}: CSP {name} must be {' '.join(expected)!r}, "
                        f"found {directives.get(name)!r}"
                    )
            image_sources = directives.get("img-src", [])
            if "'self'" not in image_sources and "self" not in image_sources:
                self.fail(f"{page}: CSP img-src must allow 'self'")
            script_sources = directives.get("script-src", [])
            if "'self'" not in script_sources:
                self.fail(f"{page}: CSP script-src must allow 'self'")
            csp_hashes = {
                token
                for token in script_sources
                if token.startswith("'sha256-") and token.endswith("'")
            }
            text = self.read_text(page)
            if text is None:
                continue
            inline_hashes = set()
            for attrs, body in INLINE_SCRIPT_RE.findall(text):
                if ATTR_SRC_RE.search(attrs):
                    continue
                if not LD_JSON_RE.search(attrs):
                    self.fail(
                        f"{page}: inline <script> without src or ld+json type is not allowed"
                    )
                    continue
                digest = base64.b64encode(
                    hashlib.sha256(body.encode("utf-8")).digest()
                ).decode("ascii")
                inline_hashes.add(f"'sha256-{digest}'")
            for digest in sorted(inline_hashes - csp_hashes):
                self.fail(f"{page}: CSP script-src is missing JSON-LD hash {digest}")
            for digest in sorted(csp_hashes - inline_hashes):
                self.fail(f"{page}: CSP script-src has stale JSON-LD hash {digest}")

    def check_json_ld(self, page, parser, expected_url):
        if not parser.json_ld:
            self.fail(f"{page}: missing JSON-LD block")
            return
        found_page_url = False
        for block in parser.json_ld:
            try:
                data = json.loads(block)
            except json.JSONDecodeError as error:
                self.fail(f"{page}: invalid JSON-LD ({error})")
                continue
            for key, value in json_ld_values(data, ("url", "@id")):
                if not value.startswith(SITE):
                    self.fail(
                        f"{page}: JSON-LD {key} {value!r} must use {SITE!r}"
                    )
                if key == "url" and value == expected_url:
                    found_page_url = True
        if not found_page_url:
            self.fail(
                f"{page}: JSON-LD must include the page URL {expected_url!r}"
            )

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
        today = datetime.now(timezone.utc).date()
        locs = {}
        for node in tree.getroot().iter():
            if not isinstance(node.tag, str):
                continue
            if node.tag.rsplit("}", 1)[-1] != "url":
                continue
            loc = None
            lastmod = None
            for child in node:
                if not isinstance(child.tag, str):
                    continue
                name = child.tag.rsplit("}", 1)[-1]
                text = (child.text or "").strip()
                if name == "loc":
                    loc = text
                elif name == "lastmod":
                    lastmod = text
            if not loc:
                self.fail(f"{relative}: <url> entry is missing <loc>")
                continue
            if loc in locs:
                self.fail(f"{relative}: duplicate sitemap URL {loc}")
                continue
            locs[loc] = lastmod
        for url in SITEMAP_URLS:
            if url not in locs:
                self.fail(f"{relative}: missing sitemap URL {url}")
        for url in sorted(locs):
            if url not in SITEMAP_URLS:
                self.fail(f"{relative}: unexpected sitemap URL {url}")
        for url, lastmod in locs.items():
            if lastmod is None:
                self.fail(f"{relative}: {url} is missing <lastmod>")
            elif not DAY_RE.fullmatch(lastmod):
                self.fail(f"{relative}: {url} has invalid <lastmod> {lastmod!r}")
            else:
                try:
                    modified = date.fromisoformat(lastmod)
                except ValueError:
                    self.fail(f"{relative}: {url} has invalid <lastmod> {lastmod!r}")
                else:
                    if modified > today:
                        self.fail(
                            f"{relative}: {url} has future <lastmod> {lastmod!r}"
                        )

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

    def check_cname(self):
        relative = "CNAME"
        if not self.path(relative).is_file():
            self.fail(f"{relative}: required file is missing")
            return
        text = self.read_text(relative)
        if text is None:
            return
        value = text.strip()
        if value != APEX_HOST:
            self.fail(f"{relative}: expected {APEX_HOST!r}, found {value!r}")

    def check_nojekyll(self):
        if not self.path(".nojekyll").is_file():
            self.fail(".nojekyll: required Pages marker is missing")

    def check_security(self):
        relative = ".well-known/security.txt"
        if not self.path(relative).is_file():
            self.fail(f"{relative}: required file is missing")
            return
        text = self.read_text(relative)
        if text is None:
            return
        fields = {}
        contacts = []
        current = None
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if raw_line[:1].isspace() and current:
                if current == "Contact":
                    if not contacts:
                        self.fail(f"{relative}: contact continuation without Contact")
                    else:
                        contacts[-1] = f"{contacts[-1]} {line}".strip()
                else:
                    fields[current] = f"{fields[current]} {line}".strip()
                continue
            if ":" not in line:
                self.fail(f"{relative}: malformed line {raw_line!r}")
                current = None
                continue
            name, value = line.split(":", 1)
            name = name.strip()
            value = value.strip()
            current = name
            if name == "Contact":
                contacts.append(value)
            else:
                fields[name] = (
                    f"{fields[name]} {value}".strip() if name in fields else value
                )
        canonical = fields.get("Canonical")
        if canonical != SECURITY_TXT_URL:
            self.fail(
                f"{relative}: Canonical {canonical!r} must be {SECURITY_TXT_URL!r}"
            )
        if not contacts:
            self.fail(f"{relative}: missing Contact")
        else:
            if not any(contact.startswith(SITE) for contact in contacts):
                self.fail(
                    f"{relative}: Contact must include a URL using {SITE!r}"
                )
            if SECURITY_CONTACT_EMAIL not in contacts:
                self.fail(
                    f"{relative}: Contact must include {SECURITY_CONTACT_EMAIL!r}"
                )
        policy = fields.get("Policy")
        if policy != SECURITY_POLICY_URL:
            self.fail(
                f"{relative}: Policy {policy!r} must be {SECURITY_POLICY_URL!r}"
            )
        expires = fields.get("Expires")
        if not expires:
            self.fail(f"{relative}: missing Expires")
        else:
            try:
                expires_at = datetime.fromisoformat(expires.replace("Z", "+00:00"))
            except ValueError:
                self.fail(f"{relative}: invalid Expires {expires!r}")
            else:
                if expires_at.tzinfo is None:
                    self.fail(f"{relative}: Expires must include a timezone")
                elif expires_at <= datetime.now(timezone.utc):
                    self.fail(f"{relative}: Expires {expires!r} is not in the future")
        if not fields.get("Preferred-Languages"):
            self.fail(f"{relative}: missing Preferred-Languages")

    def check_invitation(self):
        record = self.read_json(INVITATION_RECORD)
        if record is None:
            return
        if not isinstance(record, dict):
            self.fail(f"{INVITATION_RECORD}: expected a JSON object")
            return
        if record.get("schema_version") != 1:
            self.fail(f"{INVITATION_RECORD}: schema_version must be 1")
        edition = record.get("edition")
        if not isinstance(edition, str) or not EDITION_RE.fullmatch(edition):
            self.fail(f"{INVITATION_RECORD}: invalid edition {edition!r}")
        for field in ("source_file", "secure_pdf", "scan_sheet"):
            if not isinstance(record.get(field), str) or not record[field]:
                self.fail(f"{INVITATION_RECORD}: missing {field}")
        for field in ("document_id",):
            value = record.get(field)
            if not isinstance(value, str) or not DOCUMENT_ID_RE.fullmatch(value):
                self.fail(f"{INVITATION_RECORD}: invalid {field} {value!r}")
        for field in ("source_sha256", "final_pdf_sha256", "scan_sheet_sha256"):
            value = record.get(field)
            if not isinstance(value, str) or not RECORD_HASH_RE.fullmatch(value):
                self.fail(f"{INVITATION_RECORD}: invalid {field} {value!r}")
        commit = record.get("source_commit")
        if not isinstance(commit, str) or not COMMIT_RE.fullmatch(commit):
            self.fail(f"{INVITATION_RECORD}: invalid source_commit {commit!r}")
        timestamp = record.get("timestamp")
        timestamp_utc = record.get("timestamp_utc")
        if not isinstance(timestamp, str):
            self.fail(f"{INVITATION_RECORD}: invalid timestamp {timestamp!r}")
        else:
            try:
                parsed = datetime.fromisoformat(timestamp)
            except ValueError:
                self.fail(f"{INVITATION_RECORD}: invalid timestamp {timestamp!r}")
            else:
                if parsed.tzinfo is None:
                    self.fail(f"{INVITATION_RECORD}: timestamp must include a timezone")
                else:
                    expected_utc = parsed.astimezone(timezone.utc).strftime(
                        "%Y-%m-%d %H:%M:%S UTC"
                    )
                    if timestamp_utc != expected_utc:
                        self.fail(
                            f"{INVITATION_RECORD}: timestamp_utc {timestamp_utc!r} "
                            f"must be {expected_utc!r}"
                        )
        relative = "provenance/index.html"
        if not self.path(relative).is_file():
            self.fail(f"{relative}: required page is missing")
            return
        parser = self.parse_page(relative)
        if parser is None:
            return
        values = (
            edition,
            record.get("document_id"),
            record.get("source_sha256"),
            record.get("final_pdf_sha256"),
            record.get("scan_sheet_sha256"),
            timestamp_utc,
        )
        for value in values:
            if not isinstance(value, str) or value not in parser.code_values:
                self.fail(
                    f'{relative}: missing contiguous <code> value "{value}"'
                )

    def run(self):
        self.check_required_pages()
        self.check_nojekyll()
        self.check_links()
        self.check_ids()
        self.check_aria_current()
        self.check_head()
        manifest = self.check_manifest()
        self.check_release(manifest)
        self.check_sitemap()
        self.check_robots()
        self.check_cname()
        self.check_security_headers()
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
