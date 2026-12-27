# Cognitive Security Agency public site

The public site introduces CSA through a fourfold view of cognitive security—**Syntax, Semantics, Pragmatics, and Spirit**: **Say, Mean, Do, and Be**. The tagline is **Keep the open seat.** The four registers form a tetrahedron held by provenance, integrity, and coherence; Spirit is the open seat. GitHub Pages serves thirteen indexed pages and a shared 404 page at [cognitivesecurity.agency](https://cognitivesecurity.agency/).

- [Overview](index.html) is the entry point: the fourfold view, three lenses, a bridge example, projects, public marks, and participation.
- [Cognitive](cognitive/index.html) shows how attention, memory, inference, and judgment work under pressure.
- [Security](security/index.html) maps threats and defenses across the four registers and says what security is not.
- [Agency](agency/index.html) explains the capacity to speak, understand, act, refuse, and leave.
- [Projects](projects/index.html) is the hub for [Software](software/index.html), [Hardware](hardware/index.html), and [Training](training/index.html).
- [Training](training/index.html) is in public preparation; public requests for study guides, peer reading sessions, workshops, and field practice go through the repository issue form, and private or sensitive requests through another agreed channel such as Signal.
- [Method](method/index.html) presents the fourfold method, the five checks, the cross-cutting threads, and a worked warning.
- [About](about/index.html) covers the network, founder, participation, and public record.
- [Charter](charter/index.html) summarizes the working draft of the founding charter, including the fourfold research scope.
- [Provenance](provenance/index.html) publishes the release record, the founding invitation record, and file verification.
- [Contact](contact/index.html) lists the four CSA role email addresses, points to the public issue tracker, and explains how to respond to an invitation.

[404.html](404.html) handles unknown addresses. It links with absolute URLs so it resolves at any depth on the host.

Every page header uses the same seven-item navigation: **Cognitive**, **Security**, **Agency**, **Projects** (a direct link to `/projects/` beside a native `<details>` toggle with All projects, Software, Hardware, and Training), **Method**, **About**, and **Provenance**. The footer links to Participation, Charter, Provenance, Contact, and the GitHub repository. Each indexed page marks exactly one current link with `aria-current="page"`; the home page marks its identity link, while Charter and Contact mark their footer links.

The site uses static HTML and CSS. Optional browser scripts add the five-question checklist, repository search, field mark display and printing controls, and SHA-256 verification. The Projects link opens `/projects/`; its adjacent native HTML `<details>` toggle opens the project menu and needs no script. Public, non-sensitive training requests open a public GitHub issue form defined in `.github/ISSUE_TEMPLATE/training-request.yml`; private or sensitive requests go through another agreed channel such as Signal; `.github/` is repository metadata and is never served. The invitation checker compares a local file (up to 100 MiB) with the three published invitation digests in the browser. It never uploads the file. A match confirms the bytes, but cannot authenticate the sender. Each page also carries a Content-Security-Policy meta tag (self-only resources plus hashes for the page's JSON-LD block) and a `strict-origin-when-cross-origin` referrer policy, both verified by the site gate. Serve this directory with any static HTTP server for local development. For example, run `python3 -m http.server 8000 --bind 127.0.0.1` from the repository root and open `http://127.0.0.1:8000/`.

## Hosting and the custom domain

GitHub Pages publishes `https://cognitivesecurity.agency/` through the `Site check` workflow. The deploy job runs only after the seal, syntax checks, local gate, manuscript, and staging checks pass. It copies only the reader-facing file set into `_site` with [`tools/stage_site.py`](tools/stage_site.py) — the release-covered HTML/CSS/scripts/assets, `CNAME`, `.nojekyll`, and `assets/release.json`/`assets/invitation.json` — and uploads that artifact. Maintainer docs, tools, tests, scripts, `README.md`, and `AGENTS.md` are not served from the custom domain.

The root [`CNAME`](CNAME) names the apex, HTTPS is enforced, and `www` redirects to the apex. Canonical links, sharing metadata, JSON-LD, the sitemap, the `robots.txt` sitemap directive, the 404 page’s site links, and the security contact record use the apex. Existing printed QR codes encode the legacy [GitHub Pages project URLs](https://docxology.github.io/csa-site/), which redirect to their matching HTTPS pages on the apex. See the [custom domain cutover](docs/site-maintenance.md#custom-domain-cutover) for the active DNS settings and release checks.

## Release record and seal

`assets/release.json` is generated, not hand-edited. It lists a SHA-256 digest for every reader-facing file and a seal over that list. The seal is the SHA-256 of the UTF-8 text formed by concatenating, for paths sorted ascending, `"<path> <sha256>\n"`.

The release covers the HTML pages, the shared stylesheet, the browser scripts, everything under `assets/` except `assets/release.json` itself, the favicon and touch icon, `robots.txt`, `sitemap.xml`, and `.well-known/security.txt`. It excludes `assets/release.json`, `docs/`, `tools/`, `tests/`, `scripts/`, `README.md`, and `AGENTS.md`.

After changing any reader-facing file, regenerate the record and run the local gate from the repository root:

```sh
python3 tools/seal_site.py
python3 tools/check_site.py
```

`tools/seal_site.py` writes `assets/release.json`; edit the page or asset and reseal rather than editing the record. `tools/check_site.py` checks required pages, local links and fragments, unique IDs, one `aria-current` per indexed page, head metadata and apex canonical, sharing and JSON-LD URLs, CSP JSON-LD hashes and referrer policy, the `CNAME` value, the `.nojekyll` marker, apex-origin 404 links, manifest hashes, the release file set and seal, the sitemap URLs and `lastmod` dates, `robots.txt`, the security contact record (including contacts and Policy), the invitation record in `assets/invitation.json` against the Provenance page, and staged deploy file tests. The `Site check` workflow also syntax-checks the browser scripts and maintainer tools before deploying.

## Documentation

- [Security policy](SECURITY.md) and [security documentation](docs/security/README.md) cover the static-site model, supply chain, release verification, disclosure, and control matrix.
- [Site maintenance](docs/site-maintenance.md) covers local preview, links, keyboard navigation, release and seal checks, and Pages verification.
- [Publication manuscript](docs/manuscript/README.md) documents the static site and how to reproduce its companion PDF and HTML.
- [Documentation index](docs/README.md) maps the site and manuscript source.

## Public marks

The [manifest](assets/marks/manifest.json) lists QR and Code 128 payloads, SHA-256 digests for both polarities, and the exact upstream versions. Pages display white-on-black marks. The Hardware print view and the standard files on Provenance use black-on-white marks for scanners that expect that polarity. The marked artwork PNG contains the public identity JSON and the same record in an unsigned STG3 packet, both in labeled PNG text metadata. `assets/archive/` retains previous-edition artwork for comparison; it is covered by the release record but is not current identity material. GitHub Pages serves the generated files directly.

To regenerate the files, use the pinned `docxology/template` checkout and the Node WASM release archive from `docxology/steganographer`. Run from the site root with Git, `uv`, Node.js, and `curl` installed.

```sh
csa_build=$(mktemp -d)
git clone --filter=blob:none --sparse https://github.com/docxology/template.git "$csa_build/template"
git -C "$csa_build/template" sparse-checkout set infrastructure
git -C "$csa_build/template" checkout --detach 886f31292a1a19383455a371bac2c91af3cc23ed
uv sync --project "$csa_build/template" --locked --no-default-groups --extra steganography
curl --fail --location \
  https://github.com/docxology/steganographer/releases/download/v0.9.1/steganographer-0.9.1-wasm.tar.gz \
  --output "$csa_build/steganographer-0.9.1-wasm.tar.gz"
"$csa_build/template/.venv/bin/python" -B tools/generate_marks.py \
  --template "$csa_build/template" \
  --steganographer-wasm "$csa_build/steganographer-0.9.1-wasm.tar.gz"
```

The generator verifies the template commit and the release archive before it runs the encoders. When regenerating the current mark edition, keep the existing QR payload URLs and verify them against the published manifest. The Code 128 mark encodes the edition identifier.

## Founding invitation record

Provenance publishes the `CSA-INV-2026-10` record (machine-readable copy in [`assets/invitation.json`](assets/invitation.json)) so a recipient of the privately shared invitation can compare a copy against the site. The published values are:

- Edition: `CSA-INV-2026-10`
- Document ID: `c256c1d4886d88e9fd41907aa617b1a1`
- Source SHA-256: `1af9b7c6ffe1ea7ba426260c0746af53847804a292fb3c4cf05af43041486668`
- Final PDF SHA-256: `9ec8ce89d6f4500ce5f4e83aab851e19b4e0dd9e2b61adab9d1f018c8235cdec`
- Scan sheet SHA-256: `0262daa7d48dae61f8a093323b223cc49dc4bc6657f22f5581dc8947234c6b1d`
- Timestamp: `2026-12-27 20:29:07 UTC`

Edition 10 supersedes edition 09 and states that the agency address is an alias on the CSA mailbox by default or a full inbox on request, that any member may convene an optional sub-interest group with a named group administrator, and that physical gifts may include business cards, hardware, and other items. It retains the **Keep the open seat.** tagline, fourfold framing, apex-domain links, and marks. When a new invitation edition is issued, update `assets/invitation.json`, the Provenance page, docs, and the release seal; the gate enforces agreement. A digest confirms bytes. It is not a signature and does not establish truth or authorship.

## License and citation

Code and site content are Apache-2.0 ([LICENSE](LICENSE)). Cite the site with [CITATION.cff](CITATION.cff); release history is in [CHANGELOG.md](CHANGELOG.md).

## Tests

The site tools have a unittest suite: run `python3 -m unittest discover -s tests -v`, then `python3 tools/seal_site.py` and `python3 tools/check_site.py` for the local site gate. To validate the deploy artifact locally, run `python3 tools/stage_site.py --output /tmp/csa-site-stage`. CI in `.github/workflows/site-check.yml` runs the same checks and stages `_site` before deployment.
