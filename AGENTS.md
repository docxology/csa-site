# Maintainer guide

The GitHub Pages source is the repository root. Edit the HTML for the page you are changing. [Overview](index.html), [Software](software/index.html), [Hardware](hardware/index.html), [Contact](contact/index.html), and [Provenance](provenance/index.html) share [styles.css](styles.css) and files under [assets/](assets/). Keep the root [.nojekyll](.nojekyll) marker and use relative paths for site assets so the project URL and a root-served preview resolve the same files.

Read the [site maintenance guide](docs/site-maintenance.md) before reviewing changes to the site. The [documentation guide](docs/AGENTS.md) explains how to maintain the site guides and routes manuscript edits to the relevant instructions. Run manuscript rendering in a separate checkout and keep generated output out of the Pages source.
