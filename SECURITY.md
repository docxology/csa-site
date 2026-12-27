# Security policy — csa-site

This repository publishes the Cognitive Security Agency public site at
[`https://cognitivesecurity.agency/`](https://cognitivesecurity.agency/).
It is a static site: HTML, CSS, a small browser script for local file
verification, and public marks. There is no server-side application, no user
accounts, no cookies, no analytics, and no file upload.

## Reporting

For a vulnerability in the site, a reader-facing asset, the release seal, the
invitation record, or the browser verification controls, open an issue in the
public tracker titled `security` with reproducible details and **no** secrets,
private keys, or member information:

- https://github.com/docxology/csa-site/issues

For sensitive reports, email **`security@cognitivesecurity.agency`** instead of
posting publicly. Do not include member data, private keys, or live secrets in
a public issue. The [security contact record](https://cognitivesecurity.agency/.well-known/security.txt)
lists both routes; the [Contact page](contact/index.html#security-title) also
shows the role addresses.

## Scope

In scope: site HTML/CSS/JS, release and invitation records, marks manifest,
browser verification logic, GitHub Actions workflows, and deploy staging.

Out of scope: GitHub Pages, GitHub Actions, and other third-party platforms;
denial of service; automated scanner output without a reproducible finding;
social engineering of members; and findings requiring access to data you do
not own.

## Security documentation

The modular security model is under [docs/security/](docs/security/README.md),
including the static-site threat model, supply-chain controls, release and
verification limits, disclosure policy, and control matrix.

## Invariants

- No reader-facing change ships without `python3 tools/seal_site.py` and
  `python3 tools/check_site.py`.
- `assets/release.json` is generated; never hand-edit it.
- The deploy workflow uploads only the staged reader-facing file set from
  `tools/stage_site.py`, never maintainer docs, tools, tests, or repository
  metadata.
- GitHub Actions are pinned to full commit SHAs with least-privilege
  permissions.
- A digest or seal confirms bytes; it is not a signature and does not establish
  truth or authorship.
