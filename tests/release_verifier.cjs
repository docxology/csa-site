// Run the production verifier against local files without a DOM dependency.
const assert = require('node:assert/strict');
const { createHash, webcrypto } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const script = fs.readFileSync(path.join(root, 'assets/marks-ui.js'), 'utf8');
const release = require('../assets/release.json');

async function check() {
  const button = { hidden: true, addEventListener(_, handler) { this.click = handler; } };
  const result = {};
  const elements = {
    '#release-seal': {}, '#release-count': {},
    '#verify-release': button, '#release-result': result,
  };
  const base = 'https://example.org/csa-site/';
  let record = release;
  let fetched = 0;
  const context = {
    URL, TextEncoder, window: { crypto: webcrypto },
    document: { baseURI: base + 'provenance/', querySelector: id => elements[id] },
    async fetch(url, options) {
      assert.equal(options.redirect, 'error');
      assert.ok(url.href.startsWith(base));
      const file = url.href.slice(base.length);
      if (file === 'assets/release.json') return { ok: true, json: () => record };
      fetched++;
      return { ok: true, arrayBuffer: () => fs.readFileSync(path.join(root, file)) };
    },
  };
  // Wait for the initial seal check to reveal the button or report an error.
  vm.runInNewContext(script, context);
  for (let i = 0; i < 200 && button.hidden && !result.textContent; i++) {
    await new Promise(resolve => setTimeout(resolve, 10));
  }
  assert.equal(button.hidden, false, result.textContent);
  await button.click();
  const count = Object.keys(release.files).length;
  assert.equal(result.textContent, `${count} of ${count} files match`);
  assert.equal(fetched, count);
  for (const file of ['../x', 'a//b', 'a/./b', '%2e%2e/x', '/x', 'x?y', 'x#y', 'a\\b', 'https://example.org/']) {
    record = { ...release, files: { [file]: '0'.repeat(64) } };
    await button.click();
    assert.match(result.textContent, /invalid path/);
  }
  record = { ...release, files: {} };
  await button.click();
  assert.match(result.textContent, /no file list/);
  record = { ...release, algorithm: 'unsupported' };
  await button.click();
  assert.match(result.textContent, /Unsupported release format/);
  const hash = release.files['index.html'];
  const seal = createHash('sha256').update(`index.html ${hash}\n`).digest('hex');
  record = { ...release, files: { 'index.html': hash }, seal };
  await button.click();
  assert.match(result.textContent, /release changed/);
  assert.equal(fetched, count);
}

check().catch(error => { console.error(error); process.exitCode = 1; });
