const controls = document.querySelector('#check-controls');
if (controls) {
  const boxes = Array.from(document.querySelectorAll('.checklist li'), (item) => {
    const label = document.createElement('label');
    const box = document.createElement('input');
    box.type = 'checkbox';
    label.append(box, ...item.childNodes);
    item.append(label);
    return box;
  });

  const reset = controls.querySelector('button');
  const update = () => {
    const count = boxes.filter((box) => box.checked).length;
    controls.querySelector('output').textContent = `${count} of ${boxes.length} reviewed`;
    reset.disabled = count === 0;
  };
  reset.addEventListener('click', () => {
    for (const box of boxes) box.checked = false;
    update();
    boxes[0].focus();
  });
  for (const box of boxes) box.addEventListener('change', update);
  window.addEventListener('pageshow', update);
  controls.hidden = false;
  update();
}

const search = document.querySelector('#repository-search');
if (search) {
  const query = search.querySelector('input');
  const links = document.querySelectorAll('.page-intro nav a');
  const groups = Array.from(links, (link) => {
    const section = document.querySelector(link.hash);
    const rows = Array.from(section.querySelectorAll('li'), (row) => ({
      row,
      text: `${link.textContent} ${row.textContent}`.toLowerCase().replace(/\s+/g, ' '),
    }));
    return { section, rows, link };
  });

  const filter = () => {
    const terms = query.value.trim().toLowerCase().split(/\s+/);
    let count = 0;
    for (const { section, rows, link } of groups) {
      const before = count;
      for (const { row, text } of rows) {
        row.hidden = !terms.every((term) => text.includes(term));
        if (!row.hidden) count++;
      }
      section.hidden = link.hidden = before === count;
    }
    search.querySelector('output').textContent = count
      ? `${count} ${count === 1 ? 'repository' : 'repositories'}`
      : 'No matches. Try another term or clear the search.';
  };
  query.addEventListener('input', filter);
  window.addEventListener('pageshow', filter);
  search.hidden = false;
  filter();
}
