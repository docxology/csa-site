# Maintain the public landing page

## Preview from the checkout

From the repository root, run:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000/`. The page should load `styles.css` and `assets/orbit.webp` from the same base URL. To exercise the hosted path, serve a directory containing a clean checkout named `csa-site` and open `http://127.0.0.1:8000/csa-site/`. Inspect the browser's Network panel for the HTML, CSS and WebP responses. The local server also exposes other files in its serving directory, so use a directory dedicated to this preview.

## Review navigation and layout

- Start a keyboard-only pass at the top of the page. Tab to **Skip to content**, activate it, and confirm that the focus moves to the main landmark. Tab onward and check that the focused control is visible.
- Follow **The work**, **Explore the work**, **Participation**, and the site-title links. Their targets are `#work`, `#participation`, and `#top`. The footer's GitHub link points to this repository.
- Test a narrow viewport and a desktop viewport. Check that the heading, navigation, content cards and links stay readable and that the page has no horizontal overflow.
- Keep the single page heading and the section headings. The orbit illustration is decorative and has an empty alternative text attribute. Revisit that choice if a replacement conveys information.

## Verify the published route

GitHub Pages serves the root of `main`. The [.nojekyll](../.nojekyll) marker allows the HTML and assets to be served directly. The current canonical URL is the [GitHub Pages project URL](https://docxology.github.io/csa-site/).

After an authorized deployment, open that URL and verify the response, the canonical link and both relative assets. Record the deployed revision and the routes inspected when documenting a release. If the published domain changes later, verify that it serves the page and its assets before updating the canonical tag.
