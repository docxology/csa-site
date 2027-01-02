# Verification — csa-site

Run from the repository root with Python 3.11+, Node.js, and PyYAML 6.0.3
(see the [testing guide](guides/testing.md) for setup).

```bash
python3 -m unittest discover -s tests -v
python3 tools/seal_site.py
git diff --exit-code assets/release.json
python3 tools/check_site.py
python3 tools/stage_site.py --output "$(mktemp -d)"
for file in assets/guide.js assets/marks-ui.js; do node --check "$file"; done
python3 -m py_compile tools/*.py
python3 scripts/check_versioning.py
uv run --no-project --with pyyaml==6.0.3 python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run --no-project --with pyyaml==6.0.3 python scripts/render_manuscript.py --check
```

| Surface | Verified by |
| --- | --- |
| Site tools/tests (seal, deploy set, staging, invitation record) | `python3 -m unittest discover -s tests -v` |
| Documentation links and edition consistency | `tests/test_docs_links.py` (run by the suite) |
| Release seal freshness | `tools/seal_site.py` then `git diff --exit-code assets/release.json` |
| Site gate | `tools/check_site.py` (pages, links, metadata, canonical/sharing/JSON-LD, CSP JSON-LD hashes, referrer policy, CNAME, `.nojekyll`, 404 links, manifest hashes, seal, sitemap, robots, security.txt contacts and Policy, invitation record) |
| Deploy staging | `tools/stage_site.py --output _site` requires a new or empty directory and copies only reader-facing files plus `CNAME`, `.nojekyll`, and `assets/release.json` |
| Browser scripts | Syntax checks above and the offline release verifier in `tests/release_verifier.cjs`, run by the Python suite with Node.js 18+ |
| Manuscript | `--check` verifies the section, bibliography, configuration and output digests against the render manifest |
| Versioning | `2026.12.29` across `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, and `codemeta.json` when present |
| CI/deploy | `.github/workflows/site-check.yml` pins actions to SHAs, runs these checks, stages `_site`, and deploys only after success |

## Expected results

All commands exit 0; `assets/release.json` is unchanged after resealing; the
gate reports 14 pages (13 indexed) with all local references, manifest hashes,
and release files; the staged directory excludes `docs/`, `tools/`, `tests/`,
and `AGENTS.md` and includes `CNAME`, `.nojekyll`, and
`.well-known/security.txt`. After deployment, verify the published route as
described in [site-maintenance.md](site-maintenance.md#verify-the-published-route).
