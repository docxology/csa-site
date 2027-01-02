# Site interfaces

The site serves HTML and public files from a static host. The
[route index](../README.md) lists its pages. The
[host verification guide](../site-maintenance.md#verify-the-published-route)
covers current hosting and legacy redirect checks. The security model is in
[security/README.md](../security/README.md).

## Browser controls and public data

| Surface | Behavior and source |
| --- | --- |
| Projects navigation | The shared header links **Projects** directly to `/projects/` beside a native `<details>` toggle; no script. The menu links All projects, Software, Hardware, and Training. |
| Public contact routes | The Contact page publishes the four role addresses on `cognitivesecurity.agency` (`hello@`, `admin@`, `security@`, `training@`) as `mailto:` links; `.well-known/security.txt` lists `mailto:security@cognitivesecurity.agency` and the Contact security section. |
| Public training request | The Training page links to a public GitHub issue form defined by [`.github/ISSUE_TEMPLATE/training-request.yml`](../../.github/ISSUE_TEMPLATE/training-request.yml) for public, non-sensitive requests; private or sensitive requests go through `training@cognitivesecurity.agency` or another agreed channel such as Signal. GitHub hosts the form; the static site collects no field data. The form and page warn against posting private information. |
| Method checklist and Software search | [guide.js](../../assets/guide.js) updates checklist progress and reset controls on Method, and filters the repository groups on Software. |
| Hardware field marks | [marks-ui.js](../../assets/marks-ui.js) changes the display polarity and opens the browser print dialog. |
| Provenance public-file verifier | The browser reads the [marks manifest](../../assets/marks/manifest.json), fetches the selected published artifact, and compares its SHA-256 digest with the manifest. |
| Provenance release verifier | The browser reads the [release record](../../assets/release.json). The record carries its schema version, edition, algorithm, seal recipe, path-to-digest mapping, and seal. The verification control fetches the listed files and checks their digests and the seal against the record. |
| Provenance invitation comparison | The browser reads the chosen file locally without uploading it and compares its SHA-256 digest with the [published invitation record](../../provenance/index.html#invitation). The control accepts files up to 100 MiB. |
| Invitation record JSON | [`assets/invitation.json`](../../assets/invitation.json) mirrors the private sidecar for the current edition (schema 1: edition, document ID, source/final/scan SHA-256, timestamps, source commit, file names). The gate requires its values on the Provenance page. |

The release and public-file checks reject redirects for both records and
files. The release checker accepts a nonempty schema 1 SHA-256 file list.
Paths use letters, digits, dots, underscores and hyphens in nonempty segments
other than `.` and `..`. If the seal changes after the page loads, reload
before comparing the files.

The digest controls require the browser's Web Crypto API. The
[Provenance page](../../provenance/index.html) also provides manual digest
checks and explains what a match establishes.

## Security headers

Each page carries a `Content-Security-Policy` meta tag and a
`strict-origin-when-cross-origin` referrer meta. The CSP allows self-only
resources and hashes for the page's JSON-LD block; `tools/check_site.py`
recomputes and validates the hashes. GitHub Pages response headers are not
configurable; see [static-site-model.md](../security/static-site-model.md).

## Local maintainer tools

| Tool | Input and result |
| --- | --- |
| [`tools/check_site.py`](../../tools/check_site.py) | Checks the tracked site tree, metadata, local links, CSP/referrer, manifest and release hashes, security.txt contacts and Policy, and invitation record. Exits zero when all checks pass, or one and prints findings. |
| [`tools/seal_site.py`](../../tools/seal_site.py) | Reads the public file set in the checkout, writes `assets/release.json`, and prints the file count and seal. |
| [`tools/site_release.py`](../../tools/site_release.py) | Provides file enumeration, deploy file set, SHA-256, seal calculation, and release record builder used by the local tools. |
| [`tools/stage_site.py`](../../tools/stage_site.py) | Copies only the reader-facing deploy file set (release files plus `CNAME`, `.nojekyll`, and `assets/release.json`) into a new or empty directory for Pages. Refuses symlink destinations and preserves existing files. |
| [`tools/generate_marks.py`](../../tools/generate_marks.py) | Maintains the public mark assets and their manifest. |

See the [release workflow](../site-maintenance.md#release-seal-and-local-gate)
for the order of local checks and the [manuscript replay](../manuscript-render.md)
for the separate document build.
