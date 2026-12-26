# API index — csa-site

The site is static HTML/CSS/JS with Python maintainer tools under `tools/`.
The interface summary in [`README.md`](README.md) and the page routes in
`README.md`/`docs/site-maintenance.md` are the reference.

| Interface | Location / contract |
| --- | --- |
| `tools/seal_site.py` | Regenerates `assets/release.json` with per-file SHA-256 digests and the release seal. |
| `tools/check_site.py` | Local site gate: required pages, links/fragments, unique IDs, `aria-current`, head metadata, canonical/sharing/JSON-LD URLs, CSP JSON-LD hashes, referrer policy, CNAME, `.nojekyll`, 404 links, manifest hashes, seal, sitemap, robots, security contact (incl. Policy), invitation record vs Provenance. |
| `tools/site_release.py` | Release record, seal, and deploy file-set helpers shared by the tools. |
| `tools/stage_site.py` | Copies the reader-facing deploy file set into a clean output directory (`--output`). |
| `tools/generate_marks.py` | Regenerates public marks from the pinned upstream toolchain. |
| Browser scripts | `assets/guide.js` (checklist) and `assets/marks-ui.js` (mark display/printing/verification controls). |
| Public data | `assets/release.json` (release seal), `assets/invitation.json` (invitation record), `assets/marks/manifest.json` (mark payloads/hashes). |
| Site pages | `index.html`, `method/`, `charter/`, `software/`, `hardware/`, `provenance/`, `contact/`, `404.html`. |

See [`../site-maintenance.md`](../site-maintenance.md) for the maintenance workflow and
[`../security/README.md`](../security/README.md) for the security model.
