# Cognitive Security Agency public site

The public site introduces CSA and its work across past, present, and future. The Overview links to Software, Hardware, Contact, and Provenance. [GitHub Pages](https://docxology.github.io/csa-site/)

The site uses static HTML and CSS. A small browser script prints the field marks and verifies published files against the SHA-256 manifest. Serve this directory with any static HTTP server for local development. For example, run `python3 -m http.server 8000` from the repository root and open `http://localhost:8000/`.

GitHub Pages serves the root of `main`. Assets use relative paths so the same source can be served under `/csa-site/` or at a domain root. For a future `cognitivesecurity.agency` cutover, configure the custom domain in GitHub Pages and coordinate the web DNS update in Squarespace. Update the canonical URLs once the domain serves the site.

## Documentation

- [Site maintenance](docs/site-maintenance.md) covers local preview, links, keyboard navigation, and Pages verification.
- [Publication manuscript](docs/manuscript/README.md) documents the static site and how to reproduce its companion PDF and HTML.
- [Documentation index](docs/README.md) maps the site and manuscript source.

## Public marks

The [manifest](assets/marks/manifest.json) lists QR and Code 128 payloads, SHA-256 digests for both polarities, and the exact upstream versions. Pages display white-on-black marks. The Hardware print view and the standard files on Provenance use black-on-white marks for scanners that expect that polarity. The marked artwork PNG contains the public identity JSON and the same record in an unsigned STG3 packet, both in labeled PNG text metadata. GitHub Pages serves the generated files directly.

To regenerate the files, use the pinned `docxology/template` checkout and the Node WASM release archive from `docxology/steganographer`. Run from the site root with Git, `uv`, Node.js, and `curl` installed.

```sh
csa_build=$(mktemp -d)
git clone --filter=blob:none --sparse https://github.com/docxology/template.git "$csa_build/template"
git -C "$csa_build/template" sparse-checkout set infrastructure
git -C "$csa_build/template" checkout --detach 886f31292a1a19383455a371bac2c91af3cc23ed
uv sync --project "$csa_build/template" --locked --no-default-groups --extra steganography
curl --fail --location \
  https://github.com/docxology/steganographer/releases/download/v0.9.1/steganographer-0.9.1-wasm.tar.gz \
  --output "$csa_build/steganographer-0.9.1-wasm.tar.gz"
"$csa_build/template/.venv/bin/python" -B tools/generate_marks.py \
  --template "$csa_build/template" \
  --steganographer-wasm "$csa_build/steganographer-0.9.1-wasm.tar.gz"
```

The generator verifies the template commit and release archive before it runs the encoders. To move the site to another domain, update the public URLs in the pages and generator, then regenerate the marks and manifest.
