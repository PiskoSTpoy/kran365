// Сводка для запроса перевозки. Ограничения борта и КМУ проверяет диспетчер.
(function () {
  'use strict';
  const list = document.getElementById('cargo-list');
  const draft = document.getElementById('f-cargo-list');
  if (!list || !draft) return;
  const total = document.getElementById('f-cargo-total');
  const totalLabel = total.dataset.liftDetail;
  const rows = list.querySelector('[data-rows]');
  const status = list.querySelector('[role=status]');
  const transfer = list.querySelector('[data-transfer]');
  const example = list.querySelector('[data-example]');
  const add = list.querySelector('[data-add]');
  const undo = list.querySelector('[data-undo]');
  const template = list.querySelector('template');
  const format = value => value.toLocaleString('ru-RU', { maximumFractionDigits: 3 });
  let removed;
  let sample = false;

  function write(text) {
    if (draft.value === text) return;
    draft.value = text;
    draft.parentElement.hidden = !text;
    // Keep a previously typed total for later, but never copy it alongside a calculated list.
    total.parentElement.hidden = !!text;
    if (text) delete total.dataset.liftDetail;
    else total.dataset.liftDetail = totalLabel;
    draft.dispatchEvent(new Event('input', { bubbles: true }));
  }

  function update() {
    let count = 0;
    let grams = 0;
    let largest = 0;
    const lines = [];
    const errors = [];
    Array.from(rows.children).forEach((row, index) => {
      const [name, qty, weight, dims] = row.querySelectorAll('input');
      const n = index + 1;
      row.querySelector('legend').textContent = 'Группа ' + n;
      row.querySelector('button').setAttribute('aria-label', 'Убрать группу ' + n);
      const q = qty.value.trim();
      const kg = weight.value.trim().replace(',', '.');
      const blank = !q && !kg && !name.value.trim() && !dims.value.trim();
      const validCount = /^\d{1,4}$/.test(q) && Number(q) > 0;
      const validMass = /^\d{1,6}(?:\.\d{1,3})?$/.test(kg) && Number(kg) > 0;
      qty.setAttribute('aria-invalid', String(!blank && !validCount));
      weight.setAttribute('aria-invalid', String(!blank && !validMass));
      if (blank) return;
      if (!validCount || !validMass) {
        errors.push(n);
        return;
      }
      const unit = Math.round(Number(kg) * 1000);
      count += Number(q);
      grams += Number(q) * unit;
      largest = Math.max(largest, unit);
      const size = dims.value.trim() ? ', габариты места (м) ' + dims.value.trim() : '';
      lines.push((name.value.trim() || 'Группа ' + n) + ' — ' + Number(q) +
        ' × ' + format(unit / 1000) + ' кг' + size);
    });
    const ready = lines.length && !errors.length;
    const result = ready ? 'Всего мест — ' + format(count) + '. Масса партии — ' +
      format(grams / 1000) + ' кг. Самое тяжёлое место — ' + format(largest / 1000) +
      ' кг без подъёмной оснастки.' : '';
    status.textContent = errors.length
      ? 'Проверьте группы ' + errors.join(', ') + '. Укажите количество от 1 до 9 999 и массу места в кг больше нуля, до трёх знаков после запятой.'
      : result || 'Заполните количество и массу одного места в каждой группе.';
    const text = result ? [result, ...lines].join('\n') : '';
    if (draft.value && draft.value !== text) write('');
    transfer.hidden = !ready || sample;
    example.disabled = !!lines.length || !!errors.length;
    add.disabled = sample || rows.children.length >= 20;
    undo.hidden = !removed || add.disabled;
    list.querySelector('[data-sample-info]').hidden = !sample;
    return text;
  }

  function append(values = []) {
    const row = template.content.querySelector('fieldset').cloneNode(true);
    row.querySelectorAll('input').forEach((el, i) => { el.value = values[i] || ''; });
    row.querySelector('button').addEventListener('click', () => {
      removed = { row, next: row.nextElementSibling };
      row.remove();
      if (!rows.children.length) sample = false;
      update();
      undo.focus();
    });
    rows.append(row);
    return row;
  }

  function reset() {
    removed = null;
    rows.replaceChildren();
    sample = false;
  }

  rows.addEventListener('input', () => {
    sample = false;
    update();
  });
  add.addEventListener('click', () => {
    const row = append();
    update();
    row.querySelector('input').focus();
  });
  undo.addEventListener('click', () => {
    const { row, next } = removed;
    removed = null;
    rows.insertBefore(row, next);
    update();
    row.querySelector('input').focus();
  });
  example.addEventListener('click', () => {
    reset();
    const values = list.dataset.sample ? JSON.parse(list.dataset.sample) :
      [['Поддоны', '4', '850', '1,2 × 0,8 × 1'], ['Ящик', '1', '1100', '1,5 × 1 × 1,2']];
    values.forEach(row => append(row));
    sample = true;
    rows.querySelectorAll('input').forEach(el => { el.readOnly = true; });
    rows.querySelectorAll('button').forEach(el => { el.disabled = true; });
    update();
  });
  list.querySelector('[data-reset]').addEventListener('click', () => {
    reset();
    append().querySelector('input').focus();
    update();
  });
  transfer.addEventListener('click', event => {
    const text = update();
    if (!text || sample) event.preventDefault();
    else write(text);
  });
  document.getElementById('cargo-detach').addEventListener('click', () => {
    write('');
    total.focus();
  });
  append();
  update();
  list.hidden = false;
})();
