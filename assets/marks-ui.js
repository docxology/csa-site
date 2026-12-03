const printButton = document.querySelector('#print-field-marks');

if (printButton) {
  printButton.hidden = false;
  printButton.addEventListener('click', () => window.print());
}

const form = document.querySelector('#verify-artifact');

if (form && window.crypto?.subtle) {
  const result = document.querySelector('#verify-result');
  const submit = form.querySelector('button[type="submit"]');
  const root = new URL('../', document.baseURI);
  form.hidden = false;

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    submit.disabled = true;
    result.textContent = 'Checking the published file…';

    try {
      const selection = form.elements.namedItem('artifact');
      const path = [...selection.options].find((option) => option.selected)?.value;
      const manifestResponse = await fetch(new URL('assets/marks/manifest.json', root));
      if (!manifestResponse.ok) throw new Error('The manifest is unavailable.');

      const manifest = await manifestResponse.json();
      const marks = manifest.marks.flatMap((mark) => mark.inverse ? [mark, mark.inverse] : [mark]);
      const entries = [manifest.artwork.source, manifest.artwork.identity_copy, ...marks];
      const entry = entries.find((item) => item.path === path);
      const artifact = entry && new URL(entry.path, root);
      if (!artifact || !artifact.href.startsWith(new URL('assets/', root).href)
        || !/^[a-f0-9]{64}$/.test(entry.sha256)) {
        throw new Error('The selected file has no valid manifest entry.');
      }

      const artifactResponse = await fetch(artifact);
      if (!artifactResponse.ok) throw new Error('The published file is unavailable.');

      const digest = await crypto.subtle.digest('SHA-256', await artifactResponse.arrayBuffer());
      const actual = Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, '0')).join('');
      const state = actual === entry.sha256 ? 'Match' : 'Digest mismatch';
      result.textContent = `${state}\nExpected ${entry.sha256}\nReceived ${actual}`;
    } catch (error) {
      result.textContent = `Could not verify the file. ${error.message}`;
    } finally {
      submit.disabled = false;
    }
  });
}
