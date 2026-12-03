# Cognitive Security Agency public site

The public landing page introduces CSA and its work across past, present, and future. [GitHub Pages](https://docxology.github.io/csa-site/)

The site uses static HTML and CSS. Serve this directory with any static HTTP server for local development. For example, run `python3 -m http.server 8000` from the repository root and open `http://localhost:8000/`.

GitHub Pages serves the root of `main`. Assets use relative paths so the same source can be served under `/csa-site/` or at a domain root. For a future `cognitivesecurity.agency` cutover, configure the custom domain in GitHub Pages and coordinate the web DNS update in Squarespace. Update the canonical URL in `index.html` once the domain serves this site.

## Documentation

- [Site maintenance](docs/site-maintenance.md) covers local preview, links, keyboard navigation, and Pages verification.
- [Publication manuscript](docs/manuscript/README.md) documents the static site and how to reproduce its companion PDF and HTML.
- [Documentation index](docs/README.md) maps the site and manuscript source.
