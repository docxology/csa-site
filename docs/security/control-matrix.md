# Control matrix — csa-site

Status as of 2026-12-27. Evidence commands from the repository root.

| ID | Control | Status | Evidence / next action |
| --- | --- | --- | --- |
| S-01 | Local gate checks pages, links, metadata, canonical/sharing/JSON-LD | Implemented | `python3 tools/check_site.py` |
| S-02 | Release seal generated and current; CI rejects drift | Implemented | `python3 tools/seal_site.py && git diff --exit-code assets/release.json` |
| S-03 | Invitation record mirrored in JSON and Provenance; gate enforces match | Implemented | `assets/invitation.json`; `check_invitation` in `tools/check_site.py` |
| S-04 | CSP meta with JSON-LD hashes and referrer policy verified by gate | Implemented | `check_security_headers` in `tools/check_site.py` |
| S-05 | Actions pinned to full commit SHAs; least-privilege permissions | Implemented | `.github/workflows/site-check.yml` |
| S-06 | Staged deployment excludes maintainer docs/tools/tests | Implemented; live-verified 2026-12-26 at revision `2f9e2e4` | `tools/stage_site.py --output _site`; workflow deploy job; live `/AGENTS.md`, `/docs/README.md`, `/tools/check_site.py`, `/tests/test_site_tools.py` return 404 |
| S-07 | Browser verifier limits paths to site assets and validates manifest/release shapes | Implemented | `assets/marks-ui.js`; tests/manual check |
| S-08 | Security.txt canonical/contacts/policy/expiry validated | Implemented | `check_security` in `tools/check_site.py`; requires `mailto:security@cognitivesecurity.agency` plus an apex Contact URL |
| S-09 | Tests cover seal, staging, and invitation record | Implemented | `python3 -m unittest discover -s tests -v` |
| S-10 | Release/manuscript/version checks run in CI | Implemented | workflow steps; PyYAML 6.0.3 pinned |
| S-11 | Branch protection on `main` | Enabled 2026-12-26: strict required `site-check` (GitHub Actions app 15368), admins included, linear history, no direct pushes/force pushes/deletions; changes via PR after `site-check`; PR review deferred (sole collaborator) | `gh api repos/docxology/csa-site/branches/main/protection` |
| S-12 | Live post-deploy route and maintainer-path 404 checks | Verified 2026-12-26 at revision `2f9e2e4`: seven indexed routes 200 with canonical/CSP/referrer; nested 404; maintainer paths 404; Provenance 38/38 and local invitation digest match | `docs/site-maintenance.md#verify-the-published-route` |
| S-13 | Response headers (HSTS, X-Frame-Options, frame-ancestors) | Not configurable on GitHub Pages; documented limitation | `docs/security/static-site-model.md` |
| S-14 | Training requests route public, non-sensitive requests through the external GitHub issue form and private/sensitive requests through `training@cognitivesecurity.agency` or another agreed channel such as Signal; public-safety warning; no site form data collected | Implemented | `.github/ISSUE_TEMPLATE/training-request.yml`; Training `#request`; `docs/security/static-site-model.md` |
| S-15 | Contact publishes four role email routes and security.txt publishes `security@`; role addresses only, no member identities | Implemented 2026-12-27 | `contact/index.html`; `.well-known/security.txt`; `check_security` in `tools/check_site.py`; `docs/security/static-site-model.md` |
