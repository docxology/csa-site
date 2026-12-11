# Maintainer guide

The GitHub Pages source is the repository root. The site has seven indexed pages plus a shared 404: [Overview](index.html), [Method](method/index.html), [Charter](charter/index.html), [Software](software/index.html), [Hardware](hardware/index.html), [Provenance](provenance/index.html), [Contact](contact/index.html), and [404.html](404.html). They share [styles.css](styles.css) and files under [assets/](assets/). Keep the root [.nojekyll](.nojekyll) marker and use relative paths for site assets so the project URL and a root-served preview resolve the same files.

Read the [site maintenance guide](docs/site-maintenance.md) before reviewing changes to the site. The [documentation guide](docs/AGENTS.md) explains how to maintain the site guides and routes manuscript edits to the relevant instructions.

Any change to a reader-facing HTML, CSS, JS, or asset file requires both commands from the repository root:

```sh
python3 tools/seal_site.py
python3 tools/check_site.py
```

`python3 tools/seal_site.py` regenerates `assets/release.json`; do not hand-edit that generated record. `python3 tools/check_site.py` is the local gate. Preview with `python3 -m http.server 8000 --bind 127.0.0.1`.

Canonical URLs, the sitemap, social metadata, and QR and Code 128 payloads are pinned to `https://docxology.github.io/csa-site/`. The cutover to `cognitivesecurity.agency` was authorized on 2026-12-11 and the root `CNAME` file names the domain; keep it. Do not change those URLs until DNS points at GitHub Pages and the domain serves the site. On 2026-12-09 the domain still served a Squarespace "Coming Soon" page with `noindex` and had no MX records at the apex. Follow the [custom domain cutover](docs/site-maintenance.md#custom-domain-cutover) steps.

Run manuscript rendering in a separate checkout and keep generated `output/` out of the Pages source.
