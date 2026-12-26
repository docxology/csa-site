# Supply chain and deployment

## Repository and access

- Public repository `docxology/csa-site`; default branch `main`.
- GitHub security features observed 2026-12-26: Dependabot security updates,
  secret scanning, and secret scanning push protection enabled; non-provider
  pattern scanning and validity checks disabled.
- Recommended branch protection for `main`: require pull requests, at least
  one review, passing `Site check`, no force pushes, no bypass. Record any
  deliberate deviation.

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
