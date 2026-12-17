# Verification and archival record

A repeatable site review starts from a named Git revision. From the repository root, regenerate and then check the release record:

```sh
python3 tools/seal_site.py
python3 tools/check_site.py
```

`tools/seal_site.py` writes `assets/release.json` and prints the covered-file count and seal; run it after any reader-facing change and do not hand-edit the generated record. `tools/check_site.py` is the local gate: it checks required pages, local links and fragments, unique IDs, one `aria-current` per indexed page, required head metadata, manifest hashes, the release file set and seal, the sitemap, `robots.txt`, the security contact file, and the invitation values. Record the revision, both command results, and the working-tree state that produced them.

Serve the checkout over local HTTP at the root and under the project prefix. At each indexed route check that its shared and page-specific assets load and follow the navigation and in-page links. Check the shared error page's absolute site links separately against the custom domain. On Overview, confirm the artwork and public marks appear. On Method and Charter, confirm the three-question sections and the charter text. On Software, follow the four repository groups. On Hardware, open the print preview and check that a single sheet contains the field marks in black on white while the screen shows white on black. On Provenance, run a single-file digest check and **Verify all release files**, compare the displayed seal and file count with `assets/release.json`, and follow the release-record, invitation, limits, and encoded-mark sections. Without JavaScript, download a file and run `shasum -a 256 <file>` (or `sha256sum <file>`) against the published digest.

Check that the skip link focuses the main landmark and that the focused control stays visible. Confirm that every indexed page marks one current navigation link, that Charter's marker is in the footer, and that the shared error page sets none. Test narrow and wide viewport widths and check that navigation, headings, and content remain readable without horizontal overflow. Request an unknown address on the published host and open `/404.html` in local preview. Confirm that the error page's absolute site links use the custom domain in both cases. Record the routes, browser version, dimensions, and tested conditions.

The release seal covers the reader-facing HTML pages, `styles.css`, the browser scripts, files under `assets/` except `assets/release.json`, `favicon.svg`, `apple-touch-icon.png`, `robots.txt`, `sitemap.xml`, and `.well-known/security.txt`. It excludes `assets/release.json`, `docs/`, `tools/`, `README.md`, and `AGENTS.md`. A matching seal shows that the listed bytes match the record. It does not show that the record is true or trustworthy, that the host serves the same revision locally reviewed, or that a file reached the reader unchanged before comparison. The record uses SHA-256 hashes, not signatures. The founding invitation record follows the same limit: its digests confirm bytes, not authorship.

An archival copy can be generated from the tracked files using `git archive` [@git-archive]. Record the Git revision and a SHA-256 checksum of the saved archive so another reader can identify the inputs, and keep a copy of `assets/release.json` with its seal so the file list can be rechecked later. Verify the published site separately after a deployment, since a local preview cannot establish which revision the host serves. Record the observed URL and the deployment revision when that evidence is available.

The companion PDF and HTML are generated from this manuscript and its bibliography with the pinned Template renderer. Keep those products with a record of the renderer revision, converter versions and output checksums. The rendered manuscript and the GitHub Pages site have separate entry points.
