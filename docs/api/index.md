# API index — csa-site

The site is static HTML/CSS/JS with Python maintainer tools under `tools/`.
The interface summary in [`README.md`](README.md) and the page routes in
`README.md`/`docs/site-maintenance.md` are the reference.

| Interface | Location / contract |
| --- | --- |
| `tools/seal_site.py` | Regenerates `assets/release.json` with per-file SHA-256 digests and the release seal. |
| `tools/check_site.py` | Local site gate: required pages, links/fragments, unique IDs, `aria-current`, head metadata, canonical/sharing/JSON-LD URLs, CNAME, `.nojekyll`, 404 links, manifest hashes, seal, sitemap, robots, security contact, invitation values. |
| `tools/site_release.py` | Release record and seal helpers shared by the tools. |
| `tools/generate_marks.py` | Regenerates public marks from the pinned upstream toolchain. |
| Browser scripts | `assets/guide.js` (checklist) and `assets/marks-ui.js` (mark display/printing/verification controls). |
| Site pages | `index.html`, `method/`, `charter/`, `software/`, `hardware/`, `provenance/`, `contact/`, `404.html`. |

See [`../site-maintenance.md`](../site-maintenance.md) for the maintenance workflow.
