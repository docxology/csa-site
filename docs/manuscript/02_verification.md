# Verification and archival record

A repeatable site review starts from a named Git revision. Serve the checkout over local HTTP at the root and under the project prefix. At each route, check that the HTML, stylesheet and illustration load and that the in-page links resolve. Check that the skip link focuses the main landmark and that navigation, headings and content remain readable at narrow and wide viewport widths. Record the routes, browser version and dimensions used. These observations cover the tested conditions only.

An archival copy can be generated from the tracked files using `git archive` [@git-archive]. Record the Git revision and a SHA-256 checksum of the saved archive so another reader can identify the inputs. Verify the published site separately after a deployment, since a local preview cannot establish which revision the host serves. Record the observed URL and the deployment revision when that evidence is available.

The companion PDF and HTML are generated from this manuscript and its bibliography with the pinned Template renderer. Keep those products with a record of the renderer revision, converter versions and output checksums. The rendered manuscript and the GitHub Pages landing page have separate entry points.
