# Maintainer guide

The GitHub Pages source is the repository root. Edit [index.html](index.html) for public copy and page structure, [styles.css](styles.css) for layout and presentation, and [assets/](assets/) for imagery. Keep the root [.nojekyll](.nojekyll) marker and use relative paths for site assets so the project URL and a root-served preview resolve the same files.

Read the [site maintenance guide](docs/site-maintenance.md) before reviewing changes to the page. The [documentation guide](docs/AGENTS.md) explains how to maintain the site guides and routes manuscript edits to the relevant instructions. Run manuscript rendering in a separate checkout and keep generated output out of the Pages source.
