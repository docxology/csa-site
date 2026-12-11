# Site documentation maintenance

Keep the [documentation index](README.md) current when guides move. Check relative links from the Markdown file that contains them, including links back to the site source.

Ground changes to the [site maintenance guide](site-maintenance.md) in the checked-in HTML, stylesheet, artwork, release record, and the GitHub Pages publishing route. For a route or layout change, use the guide's root and project-prefix previews and check both the resource responses and keyboard navigation. Record the revision and the viewports checked when reporting results.

After editing any reader-facing site file, regenerate the release record and run the gate from the repository root:

```sh
python3 tools/seal_site.py
python3 tools/check_site.py
```

`assets/release.json` is a generated release record. Regenerate it with `seal_site.py`; never hand-edit its file list or seal. Keep the root `CNAME` file. Do not change canonical URLs until `cognitivesecurity.agency` serves the site; the [cutover steps](site-maintenance.md#custom-domain-cutover) give the order.

Use the [manuscript maintainer guide](manuscript/AGENTS.md) for authoring or rendering changes under `manuscript/`.
