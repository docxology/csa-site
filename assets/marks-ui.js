const printButton = document.querySelector('#print-field-marks');

if (printButton) {
  printButton.hidden = false;
  printButton.addEventListener('click', () => window.print());
}

const form = document.querySelector('#verify-artifact');
const submit = form?.querySelector('button[type="submit"]');
const verifyRelease = document.querySelector('#verify-release');

const root = new URL('../', document.baseURI);
const subtle = window.crypto?.subtle;

const toHex = (buffer) => Array.from(
  new Uint8Array(buffer),
  (byte) => byte.toString(16).padStart(2, '0'),
).join('');

const digest = async (bytes) => toHex(await subtle.digest('SHA-256', bytes));

const fetchFile = async (url) => {
  const response = await fetch(url, { cache: 'no-store', redirect: 'error' });
  if (!response.ok) throw new Error(`The file is unavailable (HTTP ${response.status}).`);
  return response;
};

const fetchDigest = async (url) => {
  const response = await fetchFile(url);
  return digest(await response.arrayBuffer());
};

const sealFor = async (files) => {
  const text = Object.keys(files)
    .sort()
    .map((path) => `${path} ${files[path]}\n`)
    .join('');
  return digest(new TextEncoder().encode(text));
};

const safeReleasePath = (path) => typeof path === 'string'
  && path.split('/').every((part) => /^[a-zA-Z0-9._-]+$/.test(part)
    && part !== '.' && part !== '..');

if (form && subtle) {
  const result = document.querySelector('#verify-result');
  const selection = form.elements.namedItem('artifact');
  selection.addEventListener('change', () => {
    result.textContent = '';
  });
  form.hidden = false;

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (submit) submit.disabled = true;
    if (verifyRelease) verifyRelease.disabled = true;
    selection.disabled = true;
    const path = selection.value;
    result.textContent = `Checking ${path}…`;

    try {
      const manifestResponse = await fetchFile(new URL('assets/marks/manifest.json', root));
      const manifest = await manifestResponse.json();
      const marks = manifest.marks.flatMap((mark) => mark.inverse ? [mark, mark.inverse] : [mark]);
      const entries = [manifest.artwork.source, manifest.artwork.identity_copy, ...marks];
      const entry = entries.find((item) => item.path === path);
      const artifact = entry && safeReleasePath(entry.path) && new URL(entry.path, root);
      if (!artifact || !artifact.href.startsWith(new URL('assets/', root).href)
        || !/^[a-f0-9]{64}$/.test(entry.sha256)) {
        throw new Error('The selected file has no valid manifest entry.');
      }

      const actual = await fetchDigest(artifact);
      const state = actual === entry.sha256 ? 'Match' : 'Digest mismatch';
      result.textContent = `${state} for ${path}\nExpected ${entry.sha256}\nReceived ${actual}`;
    } catch (error) {
      result.textContent = `Could not verify the file. ${error.message}`;
    } finally {
      selection.disabled = false;
      if (submit) submit.disabled = false;
      if (verifyRelease) verifyRelease.disabled = false;
    }
  });
}

const releaseSeal = document.querySelector('#release-seal');
const releaseCount = document.querySelector('#release-count');
const releaseOutput = document.querySelector('#release-result');

if (subtle && releaseSeal && releaseCount && verifyRelease && releaseOutput) {
  const readRelease = async () => {
    const response = await fetchFile(new URL('assets/release.json', root));
    const release = await response.json();
    if (release?.schema_version !== 1 || release.algorithm !== 'sha256') {
      throw new Error('Unsupported release format or digest algorithm.');
    }
    const files = release?.files;
    if (!files || typeof files !== 'object' || Array.isArray(files) || !Object.keys(files).length) {
      throw new Error('The release record has no file list.');
    }
    if (typeof release.seal !== 'string' || !/^[a-f0-9]{64}$/.test(release.seal)) {
      throw new Error('The release record has no valid seal.');
    }
    for (const [path, expected] of Object.entries(files)) {
      if (!safeReleasePath(path)) {
        throw new Error(`The release record has an invalid path ${path}.`);
      }
      if (typeof expected !== 'string' || !/^[a-f0-9]{64}$/.test(expected)) {
        throw new Error(`The release record has an invalid digest for ${path}.`);
      }
    }

    return { release, seal: await sealFor(files) };
  };

  const showRelease = async () => {
    try {
      const { release, seal } = await readRelease();
      if (seal !== release.seal) {
        releaseSeal.textContent = 'Seal mismatch';
        releaseCount.textContent = 'Unavailable';
        releaseOutput.textContent = 'The release record failed verification: its seal does not match the file list.';
        return;
      }

      releaseSeal.textContent = seal;
      releaseCount.textContent = `${Object.keys(release.files).length} files`;
      verifyRelease.hidden = false;
    } catch (error) {
      releaseSeal.textContent = 'Unavailable';
      releaseCount.textContent = 'Unavailable';
      releaseOutput.textContent = `Could not read the release record. ${error.message}`;
    }
  };

  verifyRelease.addEventListener('click', async () => {
    verifyRelease.disabled = true;
    if (submit) submit.disabled = true;
    releaseOutput.textContent = 'Checking the release files…';

    try {
      const { release, seal } = await readRelease();
      if (seal !== release.seal) {
        throw new Error('The release seal does not match the file list.');
      }
      if (seal !== releaseSeal.textContent) {
        throw new Error('The release changed. Reload this page to check the new release.');
      }

      const entries = Object.entries(release.files);
      const results = await Promise.all(entries.map(async ([path, expected]) => {
        try {
          const artifact = new URL(path, root);
          if (!artifact.href.startsWith(root.href)) {
            throw new Error('The path is outside the site.');
          }
          const actual = await fetchDigest(artifact);
          return { path, expected, actual };
        } catch (error) {
          return { path, expected, actual: null, error: error.message };
        }
      }));

      const mismatches = results.filter((item) => item.actual !== item.expected);
      if (!mismatches.length) {
        releaseOutput.textContent = `${results.length} of ${results.length} files match`;
      } else {
        const details = mismatches.map((item) => item.actual === null
          ? `${item.path}: ${item.error}`
          : `${item.path}: expected ${item.expected}, received ${item.actual}`);
        releaseOutput.textContent = `${results.length - mismatches.length} of ${results.length} files match.\nMismatches:\n${details.join('\n')}`;
      }
    } catch (error) {
      releaseOutput.textContent = `Could not verify the release. ${error.message}`;
    } finally {
      verifyRelease.disabled = false;
      if (submit) submit.disabled = false;
    }
  });

  showRelease();
}

const invert = document.querySelector('#invert');
if (invert) {
  invert.hidden = false;
  invert.addEventListener('click', () => {
    const standard = document.querySelector('#field-marks').classList.toggle('standard');
    invert.textContent = standard ? 'Show white on black' : 'Show black on white';
  });
}

const localCheck = document.querySelector('#local-check');
if (localCheck && subtle) {
  const input = localCheck.querySelector('input');
  const output = localCheck.querySelector('output');
  const records = Array.from(document.querySelectorAll('#invitation dt'))
    .filter((term) => term.textContent.endsWith(' SHA-256'))
    .map((term) => ({
      name: term.textContent.replace(' SHA-256', ''),
      hash: term.nextElementSibling.textContent.trim(),
    }));

  localCheck.hidden = false;
  input.addEventListener('change', async () => {
    const [file] = input.files;
    output.textContent = '';
    delete output.dataset.match;
    if (!file) return;
    if (file.size > 100 * 1024 * 1024) {
      output.textContent = 'For files over 100 MiB, use the manual SHA-256 instructions below.';
      return;
    }
    input.disabled = true;
    output.textContent = 'Computing SHA-256…';
    try {
      const hash = await digest(await file.arrayBuffer());
      const match = records.find((record) => record.hash === hash);
      output.dataset.match = String(Boolean(match));
      const message = match ? `Matches the published digest (${match.name}).`
        : 'No match for this edition. Check that you chose the original file. If you’re unsure, ask the sender for a fresh copy.';
      output.textContent = `${message}\nSHA-256 ${hash}`;
    } catch {
      output.textContent = 'Unable to read this file. Choose another copy or check it manually.';
    } finally {
      input.disabled = false;
    }
  });
}
