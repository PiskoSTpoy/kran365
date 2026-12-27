// Для каждого дополнительного дома город задаётся в самой строке адреса.
(() => {
  const el = id => document.getElementById(id);
  const route = el('winter-route');
  if (!route) return;
  const form = el('orderForm');
  const rows = el('winter-stops');
  const add = el('winter-add');
  const data = el('winter-list');
  const plan = el('winter-plan');
  const trips = plan.querySelector('select');
  const status = el('winter-status');
  const details = el('winter-row');

  function update() {
    const out = [];
    [...rows.children].forEach((row, i) => {
      const title = 'Дом ' + (i + 2);
      row.querySelector('legend').textContent = title;
      row.querySelector('button').setAttribute('aria-label', 'Убрать дом ' + (i + 2));
      const parts = [];
      for (const input of row.querySelectorAll('[data-part]')) {
        const text = input.value.trim();
        if (text) parts.push(input.dataset.part + ' — ' + text);
      }
      if (parts.length) out.push(title + '. ' + parts.join(', '));
    });
    data.value = out.length ? '\n' + out.join('\n') : '';
    plan.hidden = out.length === 0;
    if (plan.hidden) {
      trips.selectedIndex = 0;
      trips.removeAttribute('data-lift-detail');
    } else {
      trips.dataset.liftDetail = 'Подача к нескольким домам';
    }
    const message = out.length ? 'Дополнительных домов в заявке — ' + out.length +
      '. Число смен выберите отдельно.' : '';
    if (status.textContent !== message) status.textContent = message;
  }

  add.addEventListener('click', () => {
    rows.append(details.content.cloneNode(true));
    update();
    rows.lastElementChild.querySelector('input').focus();
  });
  rows.addEventListener('click', event => {
    const button = event.target.closest('.winter-remove');
    if (!button) return;
    const row = button.closest('fieldset');
    const next = row.nextElementSibling;
    row.remove();
    update();
    data.dispatchEvent(new Event('input', {bubbles:true}));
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

  for (const a of document.querySelectorAll('[data-winter-height]')) {
    a.addEventListener('click', () => {
      const height = el('f-platform-class');
      const shifts = el('f-platform-shifts');
      const hourly = el('f-platform-short');
      hourly.checked = false;
      height.value = a.dataset.winterHeight + ' м';
      shifts.value = a.dataset.shifts;
      for (const input of [hourly, height, shifts]) {
        input.dispatchEvent(new Event('change', {bubbles:true}));
      }
    });
  }
  route.hidden = false;
  update();
})();
