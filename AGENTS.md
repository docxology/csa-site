# Maintainer guide

The GitHub Pages source is the repository root. The site has seven indexed pages plus a shared 404: [Overview](index.html), [Method](method/index.html), [Charter](charter/index.html), [Software](software/index.html), [Hardware](hardware/index.html), [Provenance](provenance/index.html), [Contact](contact/index.html), and [404.html](404.html). They share [styles.css](styles.css) and files under [assets/](assets/). Keep the root [.nojekyll](.nojekyll) marker and use relative paths for page assets in root and legacy project-prefix previews. The 404 uses absolute apex URLs so its links resolve at any depth.

Read the [site maintenance guide](docs/site-maintenance.md) before reviewing changes to the site. The [documentation guide](docs/AGENTS.md) explains how to maintain the site guides and routes manuscript edits to the relevant instructions. Security rules are in [SECURITY.md](SECURITY.md) and [docs/security/](docs/security/README.md).

Any change to a reader-facing HTML, CSS, JS, or asset file requires both commands from the repository root:

```sh
python3 tools/seal_site.py
python3 tools/check_site.py
```

`python3 tools/seal_site.py` regenerates `assets/release.json`; do not hand-edit that generated record. `python3 tools/check_site.py` is the local gate. Preview with `python3 -m http.server 8000 --bind 127.0.0.1`.

Security invariants:

- Every page keeps a `strict-origin-when-cross-origin` referrer meta and a Content-Security-Policy meta. If you change a page's JSON-LD block, the gate names the new `'sha256-…'` hash to paste into `script-src`; do not weaken the policy instead.
- Update `assets/invitation.json` and the Provenance `<code>` values together when a new invitation edition is issued; the gate rejects mismatches.
- The deploy workflow uploads only the staged file set from `tools/stage_site.py`; never stage `docs/`, `tools/`, `tests/`, scripts, or `AGENTS.md`.
- GitHub Actions stay pinned to full commit SHAs with least-privilege job permissions.
- `main` is protected: changes merge through a pull request with a passing `site-check`; direct pushes, force pushes, deletions, and merge commits are rejected. Review is not required while `docxology` is the sole collaborator.

GitHub Pages serves `https://cognitivesecurity.agency/` with HTTPS enforced. Keep the root [`CNAME`](CNAME) and use the apex for canonical links, sharing metadata, JSON-LD, sitemap and robots URLs, and the security contact record. Preserve the existing QR payloads and their matching redirects from `https://docxology.github.io/csa-site/`. The [custom domain cutover](docs/site-maintenance.md#custom-domain-cutover) records the active DNS settings and verification steps.

Run manuscript rendering in a separate checkout and keep generated `output/` out of the Pages source.
