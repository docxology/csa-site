# Control matrix — csa-site

Status as of 2026-12-26. Evidence commands from the repository root.

| ID | Control | Status | Evidence / next action |
| --- | --- | --- | --- |
| S-01 | Local gate checks pages, links, metadata, canonical/sharing/JSON-LD | Implemented | `python3 tools/check_site.py` |
| S-02 | Release seal generated and current; CI rejects drift | Implemented | `python3 tools/seal_site.py && git diff --exit-code assets/release.json` |
| S-03 | Invitation record mirrored in JSON and Provenance; gate enforces match | Implemented | `assets/invitation.json`; `check_invitation` in `tools/check_site.py` |
| S-04 | CSP meta with JSON-LD hashes and referrer policy verified by gate | Implemented | `check_security_headers` in `tools/check_site.py` |
| S-05 | Actions pinned to full commit SHAs; least-privilege permissions | Implemented | `.github/workflows/site-check.yml` |
| S-06 | Staged deployment excludes maintainer docs/tools/tests | Implemented in candidate; verify live after push | `tools/stage_site.py --output _site`; workflow deploy job |
| S-07 | Browser verifier limits paths to site assets and validates manifest/release shapes | Implemented | `assets/marks-ui.js`; tests/manual check |
| S-08 | Security.txt canonical/contact/policy/expiry validated | Implemented | `check_security` in `tools/check_site.py` |
| S-09 | Tests cover seal, staging, and invitation record | Implemented | `python3 -m unittest discover -s tests -v` |
| S-10 | Release/manuscript/version checks run in CI | Implemented | workflow steps; PyYAML 6.0.3 pinned |
| S-11 | Branch protection on `main` | Recommended; verify/enable | GitHub settings |
| S-12 | Live post-deploy route and maintainer-path 404 checks | Per-deploy checklist; pending next deploy | `docs/site-maintenance.md#verify-the-published-route` |
| S-13 | Response headers (HSTS, X-Frame-Options, frame-ancestors) | Not configurable on GitHub Pages; documented limitation | `docs/security/static-site-model.md` |
