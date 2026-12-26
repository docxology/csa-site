# Disclosure

## Reporting channel

- Public issue tracker: https://github.com/docxology/csa-site/issues — title
  with `security`, reproducible details, no secrets/member data.
- Security contact record:
  https://cognitivesecurity.agency/.well-known/security.txt (Contact points to
  the Contact page security section; Policy points to `SECURITY.md`).
- An agency security email is not active yet; do not trust unverified email
  addresses.

## Scope

In scope: site HTML/CSS/JS, marks manifest and public marks, release seal,
invitation record, browser verification controls, GitHub Actions workflows,
and deploy staging.

Out of scope: GitHub Pages/GitHub/Kagi/Squarespace platforms, denial of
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
`Contact` (apex URL), `Canonical` (apex URL), `Policy` (GitHub `SECURITY.md`),
`Expires` (future ISO timestamp with timezone), `Preferred-Languages`.
Renew `Expires` before it lapses; the gate rejects past dates.
