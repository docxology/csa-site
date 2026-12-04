# Maintain the public site

## Preview from the checkout

From the repository root, run:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000/`. Check the Overview, Software, Hardware, Contact, and Provenance from this server. The Overview loads `assets/signal-orbit.webp` and public marks. Hardware and Provenance also load `assets/marks-ui.js`. Each page should find the shared stylesheet and its assets from either site base. To exercise the hosted path, serve a directory containing a clean checkout named `csa-site` and open `http://127.0.0.1:8000/csa-site/`. Inspect the browser's Network panel for the page and asset responses. The local server also exposes other files in its serving directory, so use a directory dedicated to this preview.

## Review navigation and layout

- Start a keyboard-only pass at the top of the page. Tab to **Skip to content**, activate it, and confirm that the focus moves to the main landmark. Tab onward and check that the focused control is visible.
- Follow **Overview**, **Software**, **Hardware**, and **Contact**. Each link opens its page directly, and each of these four pages marks its current navigation link. Provenance marks its link in the footer. On Overview, **Scan and verify** opens Provenance and `#work` links directly to **Across time**. The Software page has links to its four repository groups. The footer links to Participation, Provenance, and this repository.
- Test a narrow viewport and a desktop viewport. Check that the heading, navigation, content cards and links stay readable and that the page has no horizontal overflow.
- Keep one main heading per page and preserve the section headings. The decorative orbital artwork on Overview has an empty `alt` attribute. Its static glitch bands reuse the same asset in [styles.css](../styles.css). Update the image and the bands together if the artwork changes.
- On Provenance, run a file check and compare the result with the manifest. On Hardware, open the print view and check that a single sheet contains the field marks.

## Verify the published route

GitHub Pages serves the root of `main`. The [.nojekyll](../.nojekyll) marker allows the HTML and assets to be served directly. The current canonical URL is the [GitHub Pages project URL](https://docxology.github.io/csa-site/).

After an authorized deployment, open that URL and verify the responses, canonical links, and relative assets for all five pages. Record the deployed revision and the routes inspected when documenting a release. If the published domain changes later, verify that it serves the pages and their assets before updating the canonical tags.
