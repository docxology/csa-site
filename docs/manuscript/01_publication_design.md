# Site and publication design

The repository root contains the page entry point (`index.html`), the stylesheet (`styles.css`), the decorative illustration (`assets/orbit.webp`), and the `.nojekyll` marker. GitHub Pages can publish directly from a branch and directory [@github-pages-source]. The repository uses the root of the `main` branch, so the HTML and assets are already in the shape used by the host.

The browser resolves each stylesheet and image URL against the document URL. When the document is served from the project URL ending in `/csa-site/`, the stylesheet resolves to `/csa-site/styles.css` and the illustration to `/csa-site/assets/orbit.webp`. From a root URL, the same source resolves to `/styles.css` and `/assets/orbit.webp`. The absolute canonical link identifies the hosted page independently of the asset paths [@csa-site-source].

The document uses header, navigation, main and footer landmarks. A skip link moves the keyboard reader to the main content, which starts with the page title and is followed by sections for the work and participation. The work examples are organized under level-three headings. The empty alternative text on the orbit illustration lets assistive technology skip artwork that conveys no additional content [@w3c-decorative].
