# Changelog

All notable changes to the public CSA site are documented here.

## [Unreleased]

### Changed

- Recipients can check the private invitation from Participation or Contact and find instructions for replying or comparing a file offline.

### Fixed

- Reject empty release lists, ambiguous file paths, unsupported formats and redirects. Ask readers to reload if the release changes during verification.
- Site staging requires a new or empty destination and preserves existing files.
- Manuscript verification checks the bibliography and configuration digests.
- The release check compares the CodeMeta version with the project version.

## [2026.12.29] (planned)

### Changed

- Adopt calendar versions for development and preserve earlier release identifiers.

## [1.10.0] - 2026-12-28

- Add **Charter** to the shared header navigation on every page, with the
  current-page marker on `/charter/`.
- Rewrite the Charter page as seven minimal numbered statements linking to the
  agency’s public work—Cognitive, Security, Agency, Projects, Software,
  Hardware, Training, Method, About, Provenance, and Contact—and state that
  this initial charter will be refined with members over the years.
- Update About, Method, sitemap, maintainer docs, and release metadata to
  1.10.0.

## [1.9.0] - 2026-12-27

- Remove personal founder attribution and personal-work framing from the
  Overview structured data, About page, and Charter; describe CSA’s first work
  as open methods and worked examples that others can inspect, use, and
  improve.
- Mirror founding invitation edition `CSA-INV-2026-12` in Provenance and
  `assets/invitation.json`; the edition speaks in the agency’s voice without a
  personal founder signature.
- Update publication metadata, invitation record docs, release seal, and
  version metadata to 1.9.0.

## [1.8.0] - 2026-12-27

- Mirror founding invitation edition `CSA-INV-2026-11` in Provenance and
  `assets/invitation.json`; the edition gates full member inboxes on
  confirmation, discloses that alias mail is visible in the CSA mailbox, names
  DAF as administrator of the main Signal channel, and states that no one is
  added to a group automatically.
- Update invitation record documentation, release seal, and version metadata
  to 1.8.0.

## [1.7.0] - 2026-12-27

- Mirror founding invitation edition `CSA-INV-2026-10` in Provenance and
  `assets/invitation.json`; the edition makes the agency address model explicit
  (alias by default or full inbox on request), updates optional groups to
  member-convened groups with a named group administrator, and notes optional
  physical gifts.
- Update the invitation record documentation, release seal, and version
  metadata to 1.7.0.

## [1.6.0] - 2026-12-27

- Publish the four CSA role email routes on Contact (`hello@`, `admin@`,
  `security@`, `training@` at `cognitivesecurity.agency`) and route sensitive
  security reports to `security@`.
- Add `mailto:security@cognitivesecurity.agency` to `.well-known/security.txt`;
  the site gate now validates both the mailto contact and an apex Contact URL.
- Update Training, Security, API, maintenance, and security documentation for
  the role email routes; keep member mailbox details out of the public site.
- Bump site release metadata to 1.6.0.

## [1.5.0] - 2026-12-27

- Adopt the tagline **Keep the open seat.** across the site metadata and
  regenerated social card, keeping the fourfold tetrahedron framing and Spirit
  as the open seat.
- Update Training and Contact copy plus the issue template: public,
  non-sensitive training requests go through the repository issue form; private
  or sensitive requests go through another agreed channel such as Signal.
- Mirror founding invitation edition `CSA-INV-2026-09` in Provenance and
  `assets/invitation.json`; update current documentation and version metadata
  to 1.5.0.

## [1.4.0] - 2026-12-27

- Adopt the tagline **The tetrahedron keeps an open seat.** and present the fourfold as a
  tetrahedron held by the cross-cutting threads provenance, integrity, and
  coherence, with Spirit as the open seat.
- Make **Projects** a direct link to `/projects/` beside a native `<details>`
  toggle for All projects, Software, Hardware, and Training.
- Add the tetrahedron diagram, open-seat sections across Overview, Method,
  Security, Agency, Projects, About, Software, Cognitive, Charter, and
  Training, and update the social card to carry the new tagline.
- Mark Training as public preparation and add the public training request path
  via `.github/ISSUE_TEMPLATE/training-request.yml` with a public-safety
  warning; no site form data is collected.
- Update navigation tests, documentation, security model, release seal, and
  version metadata to 1.4.0.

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
