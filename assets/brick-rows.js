(() => {
  'use strict';
  const el = id => document.getElementById(id);
  const box = el('brick-rows');
  const mode = el('local-mode');
  const form = el('orderForm');
  if (!box || !mode || !form || form.hidden) return;

  const rows = [...box.querySelectorAll('fieldset')].map(group => [...group.querySelectorAll('input')]);
  const data = el('brick-data');
  const summary = el('brick-summary');
  const result = el('brick-result');
  const single = [el('f-lift-mass'), el('f-lift-reach')];
  const fmt = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 3});
  const number = n => fmt.format(n);
  const hasCrane = () => mode.value === 'crane' || mode.value === 'both';

  // Only a confirmed draft belongs in the message. Keep the original single-load
  // inputs intact but exclude them from the order while the rows replace them.
  function attach(text) {
    data.value = text;
    el('brick-preview').textContent = text;
    summary.hidden = !text;
    if (text) data.dataset.liftDetail = 'Разгрузка кирпича';
    else delete data.dataset.liftDetail;
    for (const field of single) {
      field.disabled = Boolean(text);
      field.closest('.field').style.display = text ? 'none' : '';
    }
    data.dispatchEvent(new Event('input', {bubbles: true}));
    data.dispatchEvent(new Event('change', {bubbles: true}));
  }

  function read() {
    const lines = [];
    for (const [index, fields] of rows.entries()) {
      const values = fields.map(field => field.value.trim().replace(',', '.'));
      if (index === 1 && values.every(v => !v)) continue;
      const invalid = values.findIndex((v, i) => !(i ? /^\d{1,8}(?:\.\d{1,3})?$/ : /^\d{1,6}$/).test(v) || Number(v) <= 0);
      if (invalid >= 0) return {field: fields[invalid], row: index + 1, lines};
      const [qty, gross, gear, truck, reach] = values.map(Number);
      lines.push('Ряд ' + (index + 1) + ' — ' + number(qty) + ' шт. По одному поддону за подъём. Брутто ' +
        number(gross) + ' кг + оснастка ' + number(gear) + ' кг = ' + number(gross + gear) +
        ' кг. Вылет до машины ' + number(truck) + ' м, до места разгрузки ' + number(reach) + ' м.');
    }
    return {lines};
  }

  function refresh(check = false) {
    const {field, row, lines} = read();
    if (data.value && (field || data.value !== lines.join('\n') || !hasCrane())) attach('');
    const notes = [...lines];
    if (field && check) {
      notes.push('Ряд ' + row + '. Заполните поле «' + field.labels[0].textContent + '». ' +
        (field.inputMode === 'numeric' ? 'Введите целое число больше нуля.' : 'Введите число больше нуля, до трёх знаков после запятой.'));
      field.focus();
    } else if (data.value) notes.push('Данные перенесены в заявку.');
    else if (rows.some(fields => fields.some(f => f.value))) notes.push('Чтобы добавить данные в заявку, нажмите «Перенести ряды в заявку».');
    result.textContent = notes.join('\n');
    return field ? '' : lines.join('\n');
  }

  el('brick-apply').addEventListener('click', () => {
    const text = refresh(true);
    if (!text) return;
    if (!hasCrane()) {
      mode.value = mode.value === 'lift' ? 'both' : 'crane';
      mode.dispatchEvent(new Event('change', {bubbles: true}));
    }
    attach(text);
    refresh();
    summary.focus({preventScroll: true});
    summary.scrollIntoView({block: 'center'});
  });

  el('brick-remove').addEventListener('click', () => {
    attach('');
    refresh();
    el('f-phone').focus();
  });
  el('brick-clear').addEventListener('click', () => {
    rows.flat().forEach(field => { field.value = ''; });
    refresh();
    rows[0][0].focus();
  });
  for (const event of ['input', 'change']) {
    box.addEventListener(event, () => refresh());
    mode.addEventListener(event, () => refresh());
  }
  form.addEventListener('reset', () => {
    attach('');
    refresh();
  });
  window.addEventListener('pageshow', () => refresh());
  box.hidden = false;
  refresh();
})();
