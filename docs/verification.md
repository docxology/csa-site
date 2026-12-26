# Verification — csa-site

Run from the repository root with Python 3 and Node.js for the browser-script syntax check:

```bash
python3 -m unittest discover -s tests -v
python3 tools/seal_site.py
git diff --exit-code assets/release.json
python3 tools/check_site.py
for file in assets/guide.js assets/marks-ui.js; do node --check "$file"; done
python3 -m py_compile tools/*.py
```

| Surface | Verified by |
| --- | --- |
| Site tools/tests | `python3 -m unittest discover -s tests -v` |
| Release seal freshness | `tools/seal_site.py` then `git diff --exit-code assets/release.json` |
| Site gate | `tools/check_site.py` (pages, links, metadata, seal, sitemap, security contact) |
| Browser scripts | `node --check assets/guide.js assets/marks-ui.js` |
| Manuscript | `docs/manuscript/config.yaml` lists the four existing placeholder-free sections |
| Versioning | `1.0.0` across `pyproject.toml`, `CITATION.cff`, and `CHANGELOG.md` |
| CI/deploy | `.github/workflows/site-check.yml` runs these checks before the Pages deploy job |

## Expected results

All commands exit 0, `assets/release.json` is unchanged after resealing, and
`check_compliance.py --root .` reports all required checks passed.
