# Disclosure

## Reporting channel

- Public issue tracker: https://github.com/docxology/csa-site/issues — title
  with `security`, reproducible details, no secrets/member data.
- Sensitive reports: `security@cognitivesecurity.agency`.
- Security contact record:
  https://cognitivesecurity.agency/.well-known/security.txt (`Contact` lists
  both `mailto:security@cognitivesecurity.agency` and the Contact page security
  section; `Policy` points to `SECURITY.md`).
- Do not include member data, private keys, or live secrets in a public issue.

## Scope

In scope: site HTML/CSS/JS, marks manifest and public marks, release seal,
invitation record, browser verification controls, GitHub Actions workflows,
and deploy staging.

Out of scope: GitHub Pages/GitHub/Tuta/Squarespace platforms, denial of
service, spam, social engineering, automated scanner output without a
reproducible finding, and anything requiring accessing data you do not own.

## Safe harbor and handling

- Good-faith research that avoids privacy violations and disruption is
  welcome; do not retain or publish others' data.
- The owner aims to acknowledge within a few days and share remediation status
  when a fix is planned; best effort, no bug bounty or legal contract implied.
- Allow reasonable time to fix before public disclosure; credit offered on
  request.
- Do not include exploit details that could harm members in public threads;
  coordinate a minimal summary.

## Security.txt

`.well-known/security.txt` fields (validated by `tools/check_site.py`):
`Contact` (the `security@cognitivesecurity.agency` mailto route plus the apex
Contact security section), `Canonical` (apex URL), `Policy` (GitHub
`SECURITY.md`), `Expires` (future ISO timestamp with timezone),
`Preferred-Languages`. Renew `Expires` before it lapses; the gate rejects past
dates.
