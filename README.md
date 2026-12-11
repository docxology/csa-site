# Cognitive Security Agency public site

The public site introduces CSA and its work across past, present, and future. [GitHub Pages](https://docxology.github.io/csa-site/) serves seven indexed pages plus a shared 404 page:

- [Overview](index.html) is the entry point, with the participation note and public marks.
- [Method](method/index.html) presents the three questions CSA asks of a message: syntax, provenance, and semantics.
- [Charter](charter/index.html) summarizes the working draft of the founding charter for an invitation-only volunteer network.
- [Software](software/index.html) groups the repositories CSA studies.
- [Hardware](hardware/index.html) carries printable field marks in both polarities.
- [Provenance](provenance/index.html) publishes the release record, the founding invitation record, and file verification.
- [Contact](contact/index.html) points to the public issue tracker and explains how to respond to an invitation.

[404.html](404.html) handles unknown addresses. It links with absolute URLs so it resolves at any depth on the host.

Every page header uses the same six-link navigation: Overview, Method, Software, Hardware, Provenance, and Contact. The footer links to Participation, Charter, Provenance, and the GitHub repository. Each indexed page marks exactly one current link with `aria-current="page"`; on Charter the marker is in the footer.

The site uses static HTML and CSS. A small browser script prints the field marks and verifies published files against the SHA-256 manifest and the release seal. Serve this directory with any static HTTP server for local development. For example, run `python3 -m http.server 8000 --bind 127.0.0.1` from the repository root and open `http://127.0.0.1:8000/`.

## Hosting and the custom domain

GitHub Pages serves the root of `main`. Assets use relative paths so the same source can be served under `/csa-site/` or at a domain root. Canonical URLs, the sitemap, the social metadata, and the QR and Code 128 payloads are pinned to `https://docxology.github.io/csa-site/`.

The site is moving to the custom domain `cognitivesecurity.agency`. DAF authorized the cutover on 2026-12-11, and the `CNAME` file naming the domain was added on 2026-12-10; keep it. On 2026-12-09 the domain's DNS still pointed at Squarespace and the apex had no MX records. Until DNS points at GitHub Pages and the domain serves this site, keep canonical URLs and mark payloads on `https://docxology.github.io/csa-site/`. The [custom domain cutover](docs/site-maintenance.md#custom-domain-cutover) section lists the DNS records and the order of work.

## Release record and seal

`assets/release.json` is generated, not hand-edited. It lists a SHA-256 digest for every reader-facing file and a seal over that list. The seal is the SHA-256 of the UTF-8 text formed by concatenating, for paths sorted ascending, `"<path> <sha256>\n"`.

The release covers the HTML pages, the shared stylesheet, the browser script, everything under `assets/` except `assets/release.json` itself, the favicon and touch icon, `robots.txt`, `sitemap.xml`, and `.well-known/security.txt`. It excludes `assets/release.json`, `docs/`, `tools/`, `README.md`, and `AGENTS.md`.

After changing any reader-facing file, regenerate the record and run the local gate from the repository root:

```sh
python3 tools/seal_site.py
python3 tools/check_site.py
```

`tools/seal_site.py` writes `assets/release.json`; edit the page or asset and reseal rather than editing the record. `tools/check_site.py` checks required pages, local links and fragments, unique IDs, one `aria-current` per indexed page, required head metadata, manifest hashes, the release file set and seal, the sitemap, `robots.txt`, the security contact file, and the invitation values.

## Documentation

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

The generator verifies the template commit and the release archive before it runs the encoders. To move the site to another domain, update the public URLs in the pages and generator, then regenerate the marks, the manifest, and the release record.

## Founding invitation record

Provenance publishes the `CSA-INV-2026-06` record so a recipient of the privately shared invitation can compare a copy against the site. The published values are:

- Edition: `CSA-INV-2026-06`
- Document ID: `5463b4b44d9345e4f96844c3ed702570`
- Source SHA-256: `a4e1df7b49c14f05be13d02bf4e412463055b5304c77a8a4a46b4cd4a93add4e`
- Final PDF SHA-256: `adfd54c34325318df223f2216d8e4b70a15cde88a625e6d1ddfdff454a5fad52`
- Scan sheet SHA-256: `d15a69d207e8443babbf2d63b96ebeb1a971444f2267f5100cbc2dfebe534637`
- Timestamp: `2026-12-09 22:19:24 UTC`

When a new invitation edition is issued, update this record and reseal the release. A digest confirms bytes. It is not a signature and does not establish truth or authorship.
