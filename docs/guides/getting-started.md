# Getting started

The public site introduces CSA through the fourfold view of cognitive security—Syntax/Say, Semantics/Mean, Pragmatics/Do, and Spirit/Be—with the tagline **Keep the open seat.** Provenance, integrity, and coherence are the cross-cutting threads; Spirit is the open seat. GitHub Pages serves thirteen indexed pages and a shared 404 page at cognitivesecurity.agency.

## Run the local checks

Install the [test prerequisites](testing.md) first.

```bash
python3 -m unittest discover -s tests -v
python3 tools/seal_site.py
python3 tools/check_site.py
```

Inspect [../verification.md](../verification.md) for what each check proves,
[../security/README.md](../security/README.md) for the security model, and
[../repository-standard.md](../repository-standard.md) for the repository
contract. Preview the staged deploy set with
`python3 tools/stage_site.py --output "$(mktemp -d)"`.
