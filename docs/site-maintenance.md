# Maintain the public site

## Preview from the checkout

From the repository root, run:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000/`. Check the Overview, Cognitive, Security, Agency,
Projects, Software, Hardware, Training, Method, About, Charter, Provenance, and
Contact from this server, plus the 404 page. The Overview loads
`assets/signal-orbit.webp`, `assets/tetrahedron.svg`, and public marks. Method
and Software load `assets/guide.js`. Hardware and Provenance load
`assets/marks-ui.js`. Projects is a direct link beside a native `<details>`
toggle and needs no script. The indexed pages should find the shared
stylesheet, the favicon, the touch icon, and their assets from either preview
base. To exercise the legacy project prefix locally,
serve a directory containing a clean checkout named `csa-site` and open
`http://127.0.0.1:8000/csa-site/`. Inspect the browser's Network panel for the
page and asset responses. The local server also exposes other files in its
serving directory, so use a directory dedicated to this preview.

To preview the GitHub Pages deploy set, stage it in a fresh directory.
Staging accepts a new or empty destination and refuses symlinks and
nonempty directories, including previous previews. Use a fresh directory
each time and remove your temporary preview after you stop the server.

```sh
stage=$(mktemp -d) &&
  python3 tools/stage_site.py --output "$stage" &&
  python3 -m http.server 8000 --directory "$stage" --bind 127.0.0.1
```

The 404 page uses absolute `https://cognitivesecurity.agency/` links for site
pages and assets so they resolve when Pages serves it at an arbitrary depth.
These links point to the live host during local preview.

## Review navigation and layout

- Start a keyboard-only pass at the top of the page. Tab to **Skip to content**, activate it, and confirm that the focus moves to the main landmark. Tab onward and check that the focused control is visible.
- Follow the header navigation: **Cognitive**, **Security**, **Agency**, **Projects**, **Method**, **About**, **Charter**, and **Provenance**. **Projects** opens `/projects/`; its adjacent caret toggles **All projects**, **Software**, **Hardware**, and **Training**; the toggle works with keyboard and closes when activated again. Every indexed page marks exactly one current link with `aria-current="page"`; on Overview the marker is the identity link, Contact marks its footer link, and the other indexed pages mark their header navigation links. The 404 page sets none.
- Check the footer links to Participation, Charter, Provenance, Contact, and the GitHub repository. On Overview, **Scan and verify** opens Provenance, `#fourfold` holds **Say, Mean, Do, Be** plus the tetrahedron diagram and open-seat explanation, and `#work` holds **One warning, four ways**. The Software page links to its four repository groups, now read through Say/Mean/Do/Be. Method links to the Charter and Provenance and includes the cross-cutting threads section. Charter presents seven minimal numbered statements linking to the public work and notes that this initial charter will be refined with members over the years. Provenance's sections are Release record, Founding invitation, Verify a public file, What a digest proves, and Encoded marks.
- On Training, confirm the public-preparation status and request path: `#request` links to the public GitHub training request form for public, non-sensitive requests and directs private or sensitive requests through another agreed channel such as Signal; it warns against posting private information. Confirm the issue template exists in `.github/ISSUE_TEMPLATE/training-request.yml` and is absent from the staged `_site` directory.
- Test a narrow viewport and a desktop viewport. Check that the heading, navigation, content cards and links stay readable and that the page has no horizontal overflow.
- Keep one main heading per page and preserve the section headings. The decorative orbital artwork on Overview has an empty `alt` attribute. Its static glitch bands reuse the same asset in [styles.css](../styles.css). Update the image and the bands together if the artwork changes. The tetrahedron diagram is a described image with meaningful `alt` text; the social card carries the **Keep the open seat.** tagline. Keep the fourfold vocabulary consistent: Syntax/Say, Semantics/Mean, Pragmatics/Do, Spirit/Be; provenance, integrity, and coherence are the cross-cutting threads that hold the tetrahedron in place, and Spirit is the open seat.
- Confirm every page carries the `strict-origin-when-cross-origin` referrer meta and the Content-Security-Policy meta before scripts and styles; the browser console should show no CSP violations while checking the Method checklist, Software search, Hardware print/invert, and Provenance file/release verification.
- On Contact, confirm the four role addresses are present as `mailto:` links: `hello@`, `admin@`, `security@`, and `training@` at `cognitivesecurity.agency`; confirm Training and Security point to `training@` and `security@` for private or sensitive messages.
- On Method, mark a check and reset the checklist. On Software, try a repository name, an empty result and clearing the search. All four categories should return.
- On Provenance, compare an unrelated test file against the invitation. Expect a mismatch. To exercise a match without a private document, substitute the test file digest for the final PDF digest in a local browser test fixture only. Check that choosing a file makes no network request.
- From Participation and Contact, follow **Check your invitation**. The local comparison and manual instructions come before the public hashes. Follow **How to reply** back to Contact. With scripts disabled, the manual instructions and published values remain available.
- On Hardware, switch between both display modes, then open the print view and check that a single sheet contains the field marks in black on white, while the screen shows white on black. On Provenance, run a single-file check and **Verify all release files**, and compare the result with the release record.
- Check [favicon.svg](../favicon.svg), [apple-touch-icon.png](../apple-touch-icon.png), and [assets/social-card.png](../assets/social-card.png). Indexed pages reference the favicon and touch icon, and the social card is the 1200×630 Open Graph and Twitter image.

## Release seal and local gate

`assets/release.json` is generated by [tools/seal_site.py](../tools/seal_site.py),
which builds the file list and seal through [tools/site_release.py](../tools/site_release.py).
The seal is the SHA-256 of the UTF-8 text formed by concatenating, for paths
sorted ascending, `"<path> <sha256>\n"`. The release covers HTML pages,
`styles.css`, browser scripts, files under `assets/` except `assets/release.json`,
`favicon.svg`, `apple-touch-icon.png`, `robots.txt`, `sitemap.xml`, and
`.well-known/security.txt`. It excludes `assets/release.json`, `docs/`, `tools/`,
`tests/`, `scripts/`, `README.md`, and `AGENTS.md`.

GitHub Pages deployments upload only the staged reader-facing file set from
[tools/stage_site.py](../tools/stage_site.py): the release-covered files plus
`CNAME`, `.nojekyll`, and `assets/release.json`. Maintainer docs, tools, tests,
scripts, and repository metadata are never served from the custom domain.

After any reader-facing change, run from the repository root:

```sh
python3 tools/seal_site.py
python3 tools/check_site.py
```

`seal_site.py` rewrites `assets/release.json`; do not hand-edit that generated
file. `check_site.py` verifies the required pages, local links and fragments,
unique IDs, `aria-current`, head metadata and apex canonical, sharing and
JSON-LD URLs, CSP script hashes and referrer policy, the `CNAME` value, the
`.nojekyll` marker, apex-origin 404 links, manifest hashes, the release file set
and seal, the sitemap URLs and `lastmod` dates, `robots.txt`, the security
contact record (including `Policy`), and the invitation record in
`assets/invitation.json` against the Provenance page. In the browser, Provenance
shows the seal and covered-file count and its **Verify all release files**
control rechecks every listed digest.

When JSON-LD changes, the gate reports the new `'sha256-…'` hash; update that
page's CSP `script-src` meta value. In the browser, the console should show no
CSP violations after the change.

The `Site check` workflow runs both commands on every pull request and push to
`main`. Branch protection requires the `site-check` check before merging,
blocks direct pushes, force pushes, deletions, and merge commits on `main`, and
requires linear history; open a pull request and merge only after `site-check`
passes (review is not required while `docxology` is the sole collaborator). The
workflow also syntax-checks the browser scripts with `node --check`, compiles
the maintainer tools, pins PyYAML 6.0.3 for the manuscript checks, and validates
the staged `_site` file set (required marker files present, maintainer files
absent). The deploy job runs only on `main`, only after `site-check`, and
uploads `_site`.

When a reader-facing page changes, update its `<lastmod>` in
[sitemap.xml](../sitemap.xml) to the date of the last significant change before
resealing. The local gate rejects duplicate or unexpected sitemap entries and
validates each `lastmod` date, including rejecting future dates.

The release also covers `assets/archive/`, which retains previous-edition
artwork for comparison. Those files are not current identity material. When a
new invitation edition is issued, update `assets/invitation.json`, the
Provenance invitation values, README/docs references, reseal the release, and
run the gate; the public record must match the private invitation sidecar.

## Verify the published route

GitHub Pages publishes the root of `main` at
[cognitivesecurity.agency](https://cognitivesecurity.agency/). The `Site check`
workflow runs on every pull request, and branch protection requires `site-check`
before merge. After a change reaches `main`, the workflow's `deploy` job stages
and uploads the reader-facing set and runs only when `site-check` succeeds.
Keep **Settings > Pages > Source** set to **GitHub Actions** so the legacy
branch builder cannot publish an ungated commit. The root [`CNAME`](../CNAME)
names that domain, and the root [`.nojekyll`](../.nojekyll) marker remains
checked by the gate.

After a deployment, check the following.

- All thirteen indexed pages serve over HTTPS with apex canonical links, sharing
  URLs, and JSON-LD site URLs. Check the shared assets and the visible
  Canonical site URL on Provenance; inspect response headers (GitHub Pages
  controls them; meta CSP/referrer are in the HTML).
- The Provenance invitation values and `assets/invitation.json` match the
  current private sidecar edition, document ID, three digests, and UTC
  timestamp; the release seal matches `assets/release.json`.
- A nested missing URL returns HTTP 404, and the 404 page’s site links and
  assets resolve on the apex.
- The [sitemap](https://cognitivesecurity.agency/sitemap.xml) lists the thirteen
  apex URLs. [Robots.txt](https://cognitivesecurity.agency/robots.txt) allows
  crawling and points to that sitemap. The
  [security contact record](https://cognitivesecurity.agency/.well-known/security.txt)
  names its own URL as `Canonical`, includes `mailto:security@cognitivesecurity.agency`
  and the [security reporting section](https://cognitivesecurity.agency/contact/#security-title)
  in `Contact`, and points `Policy` to `SECURITY.md`.
- Maintainer paths return HTTP 404 on the custom domain (for example
  `/AGENTS.md`, `/docs/README.md`, `/tools/check_site.py`, `/tests/test_site_tools.py`)
  because they are not in the staged artifact.
- HTTP requests upgrade to HTTPS, and `https://www.cognitivesecurity.agency/software/`
  redirects to the apex Software page. Test the
  [legacy project homepage](https://docxology.github.io/csa-site/) and its
  Software, Hardware, Contact, and Provenance routes. Each must reach its
  matching HTTPS page because printed QR codes use these URLs.

Record the deployed revision, the Pages build result, and the routes inspected.

## Custom domain cutover

The cutover is complete. Squarespace DNS publishes these GitHub Pages website
records.

| Type | Name | Value |
| --- | --- | --- |
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| CNAME | `www` | `docxology.github.io` |
| TXT | `_github-pages-challenge-docxology` | GitHub Pages ownership verification (keep) |

In GitHub **Settings > Pages**, keep the custom domain set to
`cognitivesecurity.agency` and **Enforce HTTPS** enabled. Keep the root
[`CNAME`](../CNAME) and Squarespace’s `_github-pages-challenge-docxology`
ownership TXT record. Preserve nameservers and unrelated records, including any
email configuration, when maintaining website DNS. Use explicit hostnames and
avoid wildcard DNS records. [GitHub custom-domain guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)

The current edition’s route QR codes encode the original GitHub Pages URLs listed in the [mark manifest](../assets/marks/manifest.json). Preserve those payloads in the [generator](../tools/generate_marks.py) and keep the redirects working for printed copies. Follow the [published-route checks](#verify-the-published-route) after changes to hosting or redirects.
