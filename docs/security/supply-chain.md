# Supply chain and deployment

## Repository and access

- Public repository `docxology/csa-site`; default branch `main`.
- GitHub security features observed 2026-12-26: Dependabot security updates,
  secret scanning, and secret scanning push protection enabled; non-provider
  pattern scanning and validity checks remain disabled (PATCH returned
  `disabled`).
- Branch protection is enabled on `main` as of 2026-12-26: strict required
  `site-check` check from GitHub Actions (app 15368), admins included, linear
  history required, direct pushes/force pushes/deletions blocked. Changes merge
  through a pull request after `site-check` passes. Pull-request review is not
  required while `docxology` is the sole collaborator; enable a required review
  when a second maintainer is added.

## CI workflow (`Site check`)

`.github/workflows/site-check.yml`:

- All actions pinned to full commit SHAs:
  `actions/checkout@3d3c42e…` (v7.0.1), `actions/setup-python@6d4fd22b…`
  (v7.1.0), `actions/configure-pages@983d7736…` (v5),
  `actions/upload-pages-artifact@56afc609…` (v3),
  `actions/deploy-pages@d6db9016…` (v4).
- Top-level `permissions: contents: read`. The `deploy` job alone receives
  `pages: write` and `id-token: write`; it depends on `site-check` and runs
  only on `main`.
- Checkout uses `persist-credentials: false` in both jobs.
- `site-check` runs: unittest suite; `node --check` on browser scripts;
  `python3 -m py_compile tools/*.py`; `tools/seal_site.py` then
  `git diff --exit-code assets/release.json`; `tools/check_site.py`;
  `scripts/check_versioning.py`; manuscript render/check with PyYAML pinned
  to 6.0.3; and staging validation (`tools/stage_site.py --output _site` plus
  checks that `CNAME`, `.nojekyll`, and `.well-known/security.txt` exist and
  maintainer files do not).
 - `deploy` stages `_site` and uploads only that directory, so the custom
   domain never serves `docs/`, `tools/`, `tests/`, `scripts/`, `README.md`, or
   `AGENTS.md`.

Observed 2026-12-26: `Site check` run `52024603783` at revision `2f9e2e4`
passed `site-check` and `deploy`; GitHub Pages `status` is `built`; live
checks confirmed seven indexed routes, edition 07 Provenance and
`assets/invitation.json`, 38/38 release digests, legacy/www redirects, and
404 responses for maintainer paths.

## Local gates

From the repository root:

```bash
python3 -m unittest discover -s tests -v
python3 tools/seal_site.py
python3 tools/check_site.py
node --check assets/guide.js && node --check assets/marks-ui.js
python3 -m py_compile tools/*.py
python3 scripts/check_versioning.py
uv run --no-project --with pyyaml==6.0.3 python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run --no-project --with pyyaml==6.0.3 python scripts/render_manuscript.py --root . --check
```

`assets/release.json` is generated; never hand-edit it. The gate verifies
links, metadata, CSP hashes, referrer policy, invitation record, security.txt,
manifest hashes, release file set, and seal.

## Build inputs

| Input | Control |
| --- | --- |
| Node/Python tooling | Standard library for site tools; PyYAML 6.0.3 for manuscript render; `node --check` for browser scripts |
| Public marks | `tools/generate_marks.py` pinned to template commit `886f312…` and Steganographer v0.9.1 archive SHA-256 `243f2d07…5bbe19`; manifest records pins |
| Action pins | Full commit SHAs; bump via reviewed PR updating the pin and comment |
| Release seal | Deterministic recipe over sorted `"<path> <sha256>\n"`; reproducible via `tools/seal_site.py` |

## Deployment checks after merge

1. Confirm `Site check` workflow success at the deployed revision.
2. Verify `https://cognitivesecurity.agency/` routes, canonical URLs, 404.
3. Confirm legacy `https://docxology.github.io/csa-site/` and `www` redirect to
   the apex.
4. Confirm maintainer paths (`/tools/check_site.py`, `/docs/README.md`,
   `/AGENTS.md`) return 404.
5. Verify the release seal and invitation record on Provenance and compare
   with `assets/release.json` and `assets/invitation.json`.

Deployment record (2026-12-26): revision `2f9e2e4da78ec6652369b48b67083436d0439b8d`,
run `52024603783`, Pages deployment `8871096445`; all five checks passed,
including browser verification of 38/38 release files and comparison of the
private invitation PDF (SHA-256 `878d8de9…75b1bd44`) against the live record.
