# Static-site security model

Last reviewed 2026-12-27.

## Assets and trust boundaries

| Asset | Boundary | Control |
| --- | --- | --- |
| HTML, CSS, assets, marks, scripts | GitHub repo → Actions → Pages → browser | Pinned actions, local gate, staged deploy, release seal |
| Release record `assets/release.json` | Build → reader | Per-file SHA-256 + seal, checked by gate and browser |
| Invitation record `assets/invitation.json` + Provenance HTML | Private repo → public site → reader | Gate requires both to match; copied values from the private sidecar |
| Browser verification | Local file → browser memory | Web Crypto SHA-256; no network upload; 100 MiB limit |
| Domain/DNS | Registrar/DNS → GitHub Pages | Apex A records, `www` CNAME, ownership TXT, HTTPS enforced |
| `security.txt` | Reader → reporting channel | Apex canonical URL, `mailto:security@cognitivesecurity.agency`, contact page URL, policy link, expiry validated by gate |
| Email contact routes | Reader → CSA role mailbox | Four role addresses on `cognitivesecurity.agency` (`hello@`, `admin@`, `security@`, `training@`) exposed as `mailto:` links on Contact and `security@` in `security.txt`; role routes only, no member identities published |
| Training requests | Reader → public GitHub Issues or role mailbox/private agreed channel | Public requests through `.github/ISSUE_TEMPLATE/training-request.yml`; private or sensitive requests through `training@cognitivesecurity.agency` or another agreed channel such as Signal; public-safety warning in template and on Training/Contact; no site form or field collection |

## Threat model (site-specific)

| Threat | Mitigation | Residual |
| --- | --- | --- |
| Defacement via unreviewed change | Local gate + tests + CI before deploy; deploy only on `main`; branch protection enabled 2026-12-26 (strict required `site-check`, admins included, linear history, direct pushes/force pushes/deletions blocked; changes via PR; review deferred while sole collaborator) | A compromised maintainer/account can still change files |
| Malicious dependency / action tag hijack | Actions pinned to full commit SHAs; least-privilege job permissions; no secrets exposed to PRs | GitHub platform compromise out of scope |
| Stale or hand-edited release record | `seal_site.py` regenerates; `check_site.py` + CI `git diff --exit-code` reject drift | — |
| Invitation record drift from private sidecar | `assets/invitation.json` validated by `check_site.py`; Provenance `<code>` values must match it | Manual update per edition; gate catches mismatch |
| Wrong invitation values shipped | Tests + gate + private verifier; update procedure in [release-and-verification.md](release-and-verification.md) | Human transcription risk reduced by JSON check |
| Reader misled by hash | Provenance page explains limits; release record unsigned; no claim of authorship | No signature; TOFU/user judgement |
| Maintainer files exposed on custom domain | `tools/stage_site.py` stages only reader-facing set + `CNAME` + `.nojekyll`; workflow uploads `_site` | Mitigated; live-verified 2026-12-26: `/AGENTS.md`, `/docs/README.md`, `/tools/check_site.py`, `/tests/test_site_tools.py` return 404 on the apex |
| Injection into pages | Static authoring; no user input rendered; CSP meta limits resources to self plus hashed JSON-LD | Meta CSP cannot set `frame-ancestors`/HSTS; GitHub Pages controls headers |
| Clickjacking | Documented limitation: GitHub Pages does not allow custom headers; no sensitive actions on site | Low impact; no auth/payment/forms |
| Third-party requests/leaks | No external scripts/fonts/analytics; `referrer` policy `strict-origin-when-cross-origin`; no `target=_blank` links | Outbound links to GitHub reveal origin only |
| Client-side file check reading data | File processed locally only; bounded size; no upload/fetch of chosen file | Browser memory only; Web Crypto required for control |
| Sensitive data posted in a public training request | Issue template and Training/Contact pages direct public, non-sensitive requests to the repository and private or sensitive requests to `training@cognitivesecurity.agency` or another agreed channel such as Signal; no site field collection | Reader may still post private data publicly; CSA must not accept sensitive details in public issues |

## Content Security Policy

Every page includes a meta CSP placed in `<head>` before scripts and styles:

```
default-src 'self'; script-src 'self' 'sha256-<page JSON-LD hashes>'; style-src 'self';
img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none';
base-uri 'self'; form-action 'self'; frame-src 'none'
```

- The gate computes the SHA-256 of each inline `<script type="application/ld+json">`
  block from the file bytes and requires its hash in the page's CSP.
- Inline event handlers, inline `<style>`, and inline executable scripts are
  rejected by the gate and the policy.
- External scripts/styles/fonts are not used; `connect-src 'self'` restricts
  the fetch calls in `marks-ui.js` to same-origin assets.
- Limitations: `frame-ancestors`, `X-Frame-Options`, and HSTS cannot be set via
  meta tags; GitHub Pages does not allow custom response headers. The site has
  no authenticated or state-changing server actions, so clickjacking impact is
  low; HTTPS is enforced in GitHub Pages settings.

## Browser verification controls

`assets/marks-ui.js`:

- requires `crypto.subtle`; hides verification controls when unavailable;
- compares local invitation files against the three published digests parsed
  from the Provenance page; the file stays in the browser (100 MiB cap);
- verifies manifest entries only inside `assets/` with 64-hex digests;
- validates release record paths (relative, no scheme, no `..`) and 64-hex
  digests before fetching and hashing all release files;
- handles failures with visible messages rather than silent success.

The 404 page uses absolute apex URLs so it resolves at any depth and sets no
`aria-current`.

## Privacy

No analytics, cookies, local storage, or server logs beyond GitHub Pages
standard request handling. Browser verification never uploads the chosen file.
The static site has no forms; public, non-sensitive training requests use an
external public GitHub issue form whose template warns against private details,
while private or sensitive requests are directed to
`training@cognitivesecurity.agency` or another agreed channel such as Signal.
Contact publishes four role email addresses; opening a mailto link leaves the
site for the reader's mail client, and the site collects no message data.
Outbound links go to the public GitHub repository; the referrer policy sends
only the origin to external sites.
