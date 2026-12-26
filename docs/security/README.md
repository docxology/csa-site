# csa-site security documentation

The public site is a static publication. This directory documents its security
model in modules; start here and follow the [control matrix](control-matrix.md).

| Module | Purpose |
| --- | --- |
| [Static-site model](static-site-model.md) | Assets, trust boundaries, browser verification, CSP/referrer controls, hosting limits |
| [Supply chain and deployment](supply-chain.md) | Pinned actions, least-privilege CI, staged deploy, gates, repository settings |
| [Release and verification](release-and-verification.md) | Release seal recipe, invitation record, update procedure, what a digest proves |
| [Disclosure](disclosure.md) | Reporting scope, safe harbor, security.txt alignment |
| [Control matrix](control-matrix.md) | Control status, evidence, and open items |

Related repository files: [SECURITY.md](../../SECURITY.md),
[site maintenance](../site-maintenance.md),
[verification](../verification.md), and
[api/README.md](../api/README.md).

## Security summary

- Static GitHub Pages site; no server code, cookies, analytics, forms upload,
  third-party scripts, or third-party fonts.
- All browser verification runs locally; a chosen invitation file is hashed in
  the browser with Web Crypto and is never uploaded.
- Reader-facing pages carry a Content-Security-Policy meta tag with hashes for
  their JSON-LD blocks and a strict-origin-when-cross-origin referrer policy;
  `tools/check_site.py` verifies both.
- The release seal and invitation record are checked by the site gate and by
  the Provenance page; maintainer files are excluded from the deployed artifact.
- Digests confirm bytes, not authorship or truth; the site states this limit
  plainly and does not claim signatures.
