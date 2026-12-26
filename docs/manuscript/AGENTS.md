# Manuscript maintenance

Keep the [manuscript index](README.md) aligned with the numbered sections. Put public source citations in [references.bib](references.bib), and use the site revision or the maintained publication documentation to support statements about the page and host. Report local observations with the routes and conditions tested.

Follow the [pinned render procedure](../manuscript-render.md) from an indexed, disposable site checkout. Run Template's stage 03 renderer and stage 04 validator, then open the combined PDF and HTML to check the section order, citations, and title. Keep generated `output/` products outside the Pages source.

The site's release record is generated, not hand-edited. After any reader-facing site change, run from the repository root:

```sh
python3 tools/seal_site.py
python3 tools/check_site.py
```

Regenerate `assets/release.json` with `seal_site.py`; `check_site.py` is the local gate for links, metadata and apex URLs, CSP JSON-LD hashes, referrer policy, the `CNAME` value, the `.nojekyll` marker, apex-origin 404 links, manifest hashes, the release seal, the sitemap and robots files, the security contact file including `Policy`, and the invitation record in `assets/invitation.json` against the Provenance page. The `Site check` workflow pins actions to commit SHAs, syntax-checks the browser scripts and maintainer tools, validates the staged `_site` deploy set, and deploys only after the gate passes. Keep the root `CNAME` set to `cognitivesecurity.agency`, and keep canonical, sharing, JSON-LD, sitemap, robots, and security contact URLs on the apex, matching the root maintainer guide.
