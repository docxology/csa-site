# Site interfaces

The site serves HTML and public files from a static host. The
[route index](../README.md) lists its pages. The
[host verification guide](../site-maintenance.md#verify-the-published-route)
covers current hosting and legacy redirect checks.

## Browser controls and public data

| Surface | Behavior and source |
| --- | --- |
| Method checklist and Software search | [guide.js](../../assets/guide.js) updates checklist progress and reset controls on Method, and filters the repository groups on Software. |
| Hardware field marks | [marks-ui.js](../../assets/marks-ui.js) changes the display polarity and opens the browser print dialog. |
| Provenance public-file verifier | The browser reads the [marks manifest](../../assets/marks/manifest.json), fetches the selected published artifact, and compares its SHA-256 digest with the manifest. |
| Provenance release verifier | The browser reads the [release record](../../assets/release.json). The record carries its schema version, edition, algorithm, seal recipe, path-to-digest mapping, and seal. The verification control fetches the listed files and checks their digests and the seal against the record. |
| Provenance invitation comparison | The browser reads the chosen file locally without uploading it and compares its SHA-256 digest with the [published invitation record](../../provenance/index.html#invitation). The control accepts files up to 100 MiB. |

The digest controls require the browser's Web Crypto API. The
[Provenance page](../../provenance/index.html) also provides manual digest
checks and explains what a match establishes.

## Local maintainer tools

| Tool | Input and result |
| --- | --- |
| [`tools/check_site.py`](../../tools/check_site.py) | Checks the tracked site tree, metadata, local links, manifest and release hashes, and publication records. Exits zero when all checks pass, or one and prints findings. |
| [`tools/seal_site.py`](../../tools/seal_site.py) | Reads the public file set in the checkout, writes `assets/release.json`, and prints the file count and seal. |
| [`tools/site_release.py`](../../tools/site_release.py) | Provides the internal file enumeration, SHA-256, seal calculation and release record builder used by the local tools. |
| [`tools/generate_marks.py`](../../tools/generate_marks.py) | Maintains the public mark assets and their manifest. |

See the [release workflow](../site-maintenance.md#release-seal-and-local-gate)
for the order of local checks and the [manuscript replay](../manuscript-render.md)
for the separate document build.
