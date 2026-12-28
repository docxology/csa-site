# Cognitive Security Agency site documentation

| Task | Guide |
| --- | --- |
| Preview the site or review a page change | [Site maintenance](site-maintenance.md) |
| Regenerate and check the release record | [Release seal and local gate](site-maintenance.md#release-seal-and-local-gate) |
| Compare a copy of the founding invitation | [Provenance invitation record](../provenance/index.html#invitation) |
| Find public routes, JSON formats, and local tool contracts | [API and interface index](api/README.md) |
| Read the publication design and verification record | [Manuscript source](manuscript/README.md) |
| Maintain the live domain and legacy QR redirects | [Custom domain cutover](site-maintenance.md#custom-domain-cutover) |
| Review the static-site security model | [Security documentation](security/README.md) |
| Report or triage a vulnerability | [SECURITY.md](../SECURITY.md) and [disclosure](security/disclosure.md) |
| Render the manuscript | [Manuscript rendering](manuscript-render.md) |
| Maintain the documentation | [Documentation guide](AGENTS.md) |

The site has thirteen indexed pages plus a shared 404 page: [Overview](../index.html), [Cognitive](../cognitive/index.html), [Security](../security/index.html), [Agency](../agency/index.html), [Projects](../projects/index.html), [Software](../software/index.html), [Hardware](../hardware/index.html), [Training](../training/index.html), [Method](../method/index.html), [About](../about/index.html), [Charter](../charter/index.html), [Provenance](../provenance/index.html), [Contact](../contact/index.html), and [404](../404.html). They share [styles.css](../styles.css). The site is organized around the fourfold view: Syntax/Say, Semantics/Mean, Pragmatics/Do, and Spirit/Be, held by the cross-cutting threads provenance, integrity, and coherence, with Spirit as the open seat. The tagline is **Keep the open seat.** Projects is a direct link to `/projects/` beside a native `<details>` toggle. Training is public preparation: public requests go through `.github/ISSUE_TEMPLATE/training-request.yml`, and private or sensitive requests go through `training@cognitivesecurity.agency` or another agreed channel such as Signal; `.github/` is not deployed. Hardware and Provenance use [marks-ui.js](../assets/marks-ui.js) for printing and file verification.

Provenance also publishes the `CSA-INV-2026-12` [founding invitation record](../provenance/index.html#invitation), mirrored in [`assets/invitation.json`](../assets/invitation.json), and links to the generated [release record](../assets/release.json). Contact lists the four CSA role email addresses; `.well-known/security.txt` publishes the security contact and points to the policy. After any reader-facing edit, run `python3 tools/seal_site.py` and `python3 tools/check_site.py` from the repository root. GitHub Pages deployments upload only the staged reader-facing file set produced by `tools/stage_site.py`.

## Repository standard

- [Documentation index](documentation-index.md)
- [Public-repository standard](repository-standard.md)
- [Verification commands](verification.md)
- [API index](api/index.md)
- [Guides](guides/getting-started.md)
