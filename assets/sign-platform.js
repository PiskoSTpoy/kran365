// Дополнительные точки входят в обычный текст заявки. Адреса остаются в форме.
(() => {
  const form = document.getElementById('orderForm');
  const route = document.getElementById('sign-route');
  if (!form || !route) return;
  const rows = document.getElementById('sign-stops');
  const add = document.getElementById('sign-add');
  const template = document.getElementById('sign-row');
  const list = document.getElementById('sign-list');
  const status = document.getElementById('sign-status');
  const names = {address: 'адрес', time: 'время', access: 'доступ', task: 'задача', trip: 'подача'};

  function update() {
    const records = [];
    Array.from(rows.children).forEach((row, index) => {
      const title = 'Точка ' + (index + 2);
      row.querySelector('legend').textContent = title;
      row.querySelector('button').setAttribute('aria-label', 'Убрать точку ' + (index + 2));
      const parts = [];
      for (const field of row.querySelectorAll('[data-part]')) {
        const value = field.value.trim();
        if (value) parts.push(names[field.dataset.part] + ' — ' + value);
      }
      if (parts.length) records.push(title + '. ' + parts.join(', '));
    });
    list.value = records.length ? '\n' + records.join('\n') : '';
    const text = rows.childElementCount ? 'В заявке дополнительных точек — ' + records.length : '';
    if (status.textContent !== text) status.textContent = text;
  }

  add.addEventListener('click', () => {
    rows.append(template.content.cloneNode(true));
    update();
    rows.lastElementChild.querySelector('input').focus();
  });
  rows.addEventListener('click', event => {
    if (!event.target.closest('.sign-remove')) return;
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
