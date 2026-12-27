# Changelog

All notable changes to the public CSA site are documented here.

## [Unreleased]

## [1.3.0] - 2026-12-27

- Reorganize the public site around the fourfold view of cognitive security:
  Syntax (Say), Semantics (Mean), Pragmatics (Do), and Spirit (Be).
- Add Cognitive, Security, Agency, Projects, Training, and About pages.
- Replace the header with Cognitive, Security, Agency, Projects (native
  `<details>` dropdown for All projects, Software, Hardware, Training), Method,
  About, and Provenance; add Contact to the footer.
- Update Method, Charter, Software, Hardware, Overview, and release/gate
  documentation for the fourfold architecture; preserve existing Software,
  Hardware, Contact, and Provenance routes and QR payloads.

## [1.2.0] - 2026-12-26

- Mirror founding invitation edition `CSA-INV-2026-08` in Provenance and
  `assets/invitation.json`; the gate validates both.
- Update public documentation and readme values for the edition 08 record,
  which reflects the one-main-Signal-channel plus optional opt-in sub-interest
  group model.

## [1.1.0] - 2026-12-26

- Mirror founding invitation edition `CSA-INV-2026-07` in Provenance and
  `assets/invitation.json`; the gate validates both.
- Add Content-Security-Policy meta tags with per-page JSON-LD hashes and a
  `strict-origin-when-cross-origin` referrer policy; the gate verifies them.
- Stage GitHub Pages deployments with `tools/stage_site.py` so only
  reader-facing files are served; add staging tests and validate in CI.
- Pin GitHub Actions to full commit SHAs, disable persisted checkout
  credentials, pin PyYAML 6.0.3 for manuscript checks, and add `Policy` to
  `security.txt`.
- Add SECURITY.md and modular security documentation under `docs/security/`.
- Correct `pyproject.toml` license metadata to Apache-2.0 to match LICENSE,
  CITATION.cff, and README.

## [1.0.0] - 2026-12-25

- Establish the seven-page public site with shared styles, marks, legal/provenance pages, site checker, release seal, and documentation.
- Add project license, citation metadata, site-tool regression tests, and CI test step.
