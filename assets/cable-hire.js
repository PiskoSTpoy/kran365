(function () {
  'use strict';
  const get = id => document.getElementById('cable-' + id);
  const field = document.getElementById('f-cable-sheet');
  if (!field || !get('sheet')) return;
  const rows = get('rows');
  const fmt = n => n.toLocaleString('ru-RU', {maximumFractionDigits: 3}).replace(/\s/g, ' ');
  let summary = '';

  function setSheet(value) {
    if (field.value === value) return;
    field.value = value;
    field.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function remove() {
    setSheet('');
    get('summary').textContent = '';
    get('attached').hidden = true;
  }
  function calculate() {
    remove();
    summary = '';
    get('attach').hidden = true;
    const groups = [];
    let count = 0, grams = 0, largest = 0;
    for (const row of rows.children) {
      const [qty, weight] = Array.from(row.querySelectorAll('input'), el => el.value.trim());
      if (!qty && !weight) continue;
      const kg = Number(weight.replace(',', '.'));
      if (!/^\d{1,5}$/.test(qty) || !Number(qty) || !/^\d{1,6}([.,]\d{1,3})?$/.test(weight) || !(kg > 0)) {
        get('result').textContent = 'Укажите целое количество от 1 до 99 999 и массу одного барабана от 0,001 до 999 999,999 кг. Пустые строки можно пропустить.';
        return;
      }
      count += Number(qty);
      grams += Number(qty) * Math.round(kg * 1000);
      largest = Math.max(largest, kg);
      groups.push(Number(qty) + ' шт. по ' + fmt(kg) + ' кг');
    }
    if (!count) {
      get('result').textContent = 'Введите количество и массу одного барабана.';
      return;
    }
    summary = groups.join(' + ') + '. Всего ' + count + ' шт. Масса партии — ' +
      fmt(grams / 1000) + ' кг. Самый тяжёлый барабан — ' + fmt(largest) + ' кг.';
    get('result').textContent = summary;
    get('attach').hidden = false;
  }
  function addRow() {
    const n = rows.childElementCount + 1;
    const row = document.createElement('div');
    row.style.cssText = 'display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:8px;align-items:end;margin-bottom:12px';
    for (const [key, mode, label] of [['qty','numeric','Штук'], ['mass','decimal','Кг за 1 шт.']]) {
      const cell = document.createElement('div');
      cell.className = 'field';
      const title = document.createElement('label');
      const input = document.createElement('input');
      input.id = title.htmlFor = 'cable-' + key + '-' + n;
      input.className = 'input ym-disable-keys';
      input.autocomplete = 'off';
      input.inputMode = mode;
      input.setAttribute('aria-label', label + ', группа ' + n);
      title.textContent = label;
      cell.append(title, input);
      row.append(cell);
    }
    rows.append(row);
    get('add').hidden = n >= 20;
    if (n > 1) row.querySelector('input').focus();
  }
  get('add').addEventListener('click', addRow);
  rows.addEventListener('input', calculate);
  get('attach').addEventListener('click', () => {
    calculate();
    if (!summary) return;
    setSheet(summary);
    get('summary').textContent = summary;
    get('attached').hidden = false;
  });
  get('remove').addEventListener('click', remove);
  get('skip').addEventListener('click', remove);
  window.addEventListener('pageshow', event => { if (!event.persisted) calculate(); });
  addRow();
  calculate();
  get('sheet').hidden = false;
})();
