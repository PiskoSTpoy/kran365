// Суммируем только известные количества. График и число смен задаёт заказчик.
(() => {
  const form = document.getElementById('orderForm');
  const route = document.getElementById('light-zones');
  if (!form || !route) return;
  const rows = document.getElementById('light-rows');
  const add = document.getElementById('light-add');
  const template = document.getElementById('light-row');
  const list = document.getElementById('light-list');
  const status = document.getElementById('light-status');
  const names = {area:'место', count:'светильников', height:'высота', offset:'отступ', access:'доступ'};

  function update() {
    const records = [];
    let total = 0;
    let missing = 0;
    Array.from(rows.children).forEach((row, index) => {
      const title = 'Зона ' + (index + 1);
      row.querySelector('legend').textContent = title;
      row.querySelector('button').setAttribute('aria-label', 'Убрать зону ' + (index + 1));
      const parts = [];
      for (const field of row.querySelectorAll('[data-part]')) {
        const value = field.value.trim();
        if (value) parts.push(names[field.dataset.part] + ' — ' + value +
          (['height','offset'].includes(field.dataset.part) && /\d$/.test(value) ? ' м' : ''));
      }
      if (!parts.length) return;
      const count = row.querySelector('[data-part=count]').value.trim();
      if (/^\d{1,6}$/.test(count) && Number(count) > 0) total += Number(count);
      else missing++;
      records.push(title + '. ' + parts.join(', '));
    });
    const text = records.length ? 'Зон в заявке — ' + records.length +
      (total ? '. Указано светильников — ' + total : '') +
      (missing ? '. Уточнить количество светильников в зонах — ' + missing : '') : '';
    list.value = records.length ? text + '\n' + records.join('\n') : '';
    if (status.textContent !== text) status.textContent = text;
  }

  add.addEventListener('click', () => {
    rows.append(template.content.cloneNode(true));
    update();
    rows.lastElementChild.querySelector('input').focus();
  });
  rows.addEventListener('click', event => {
    if (!event.target.closest('.light-remove')) return;
    const row = event.target.closest('fieldset');
    const next = row.nextElementSibling;
    row.remove();
    update();
    list.dispatchEvent(new Event('input', {bubbles: true}));
    (next ? next.querySelector('input') : add).focus();
  });
  rows.addEventListener('input', update);
  rows.addEventListener('change', update);
  form.addEventListener('submit', update, true);
  form.addEventListener('reset', () => {
    rows.replaceChildren();
    update();
  });
  window.addEventListener('pageshow', update);
  route.hidden = false;
})();
