(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const panel = get('fleet');
  const list = get('fleet-rows');
  const plan = get('f-fleet');
  if (!panel || !list || !plan) return;

  const rub = value => value.toLocaleString('ru-RU') + ' ₽';
  const choices = document.createElement('select');
  choices.className = 'input';
  choices.style.width = '100%';
  choices.add(new Option('Выберите технику', ''));
  document.querySelectorAll('.rate-list').forEach(section => {
    const group = document.createElement('optgroup');
    group.label = section.querySelector('summary').textContent;
    section.querySelectorAll('[data-shift-rate]').forEach(row => {
      const name = row.querySelector('a').textContent;
      const item = new Option(name, name);
      item.dataset.rate = row.dataset.shiftRate;
      group.append(item);
    });
    choices.append(group);
  });

  function transfer(value) {
    plan.value = value;
    get('fleet-plan').hidden = !value;
    plan.dispatchEvent(new Event('input', { bubbles: true }));
  }

  function recalculate() {
    const lines = [];
    let total = 0;
    let unknown = 0;
    let invalid = null;
    const rows = Array.from(list.children);
    rows.forEach((row, index) => {
      row.querySelector('legend').textContent = 'Машина ' + (index + 1);
      row.querySelector('button').hidden = rows.length === 1;
      const select = row.querySelector('select');
      const count = row.querySelector('input');
      const amount = row.querySelector('output');
      const price = Number(select.selectedOptions[0]?.dataset.rate);
      if (!select.value || !count.value || !count.validity.valid) {
        invalid ||= select.value ? count : select;
        amount.textContent = select.value ? 'Укажите от 1 до 60 полных смен.' : 'Выберите технику или удалите строку.';
        return;
      }
      lines.push(select.value + ', смен: ' + count.valueAsNumber);
      if (price) {
        total += price * count.valueAsNumber;
        amount.textContent = rub(price) + ' × ' + count.valueAsNumber + ' = ' + rub(price * count.valueAsNumber);
      } else {
        unknown++;
        amount.textContent = 'Ставка по запросу.';
      }
    });
    get('fleet-add-row').hidden = rows.length >= 10;
    const summary = invalid ? 'Заполните все строки для расчёта.' :
      !total ? 'Стоимость всех выбранных машин уточнит диспетчер.' :
      unknown ? 'Только машины с известной ставкой — ' + rub(total) + '. Без цены ещё ' + unknown + ' из ' + rows.length + '.' :
      'Ориентир за смены всех машин — ' + rub(total) + '.';
    get('fleet-total').textContent = summary + (total && !invalid ? ' Подача и доплаты отдельно.' : '');
    const value = invalid ? '' : lines.join('\n');
    if (plan.value && value !== plan.value) transfer('');
    return { invalid, value };
  }

  function addRow(moveFocus) {
    if (list.children.length >= 10) return;
    const row = document.createElement('fieldset');
    row.style.cssText = 'margin:14px 0 20px;min-width:0;padding:0;border:0';
    row.innerHTML = '<legend style="font-weight:bold"></legend>' +
      '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,205px),1fr));gap:10px">' +
      '<label style="min-width:0">Техника</label><label>Полных смен' +
      '<input class="input" type="number" value="1" min="1" max="60" step="1" inputmode="numeric" required></label></div>' +
      '<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-top:10px">' +
      '<output></output><button type="button" style="font:inherit;color:inherit;text-decoration:underline;cursor:pointer;background:none;border:0;padding:4px">Удалить строку</button></div>';
    const select = choices.cloneNode(true);
    row.querySelector('label').append(select);
    row.querySelector('button').addEventListener('click', () => {
      if (list.children.length < 2) return;
      const neighbor = row.nextElementSibling || row.previousElementSibling;
      row.remove();
      recalculate();
      neighbor.querySelector('select').focus();
    });
    list.append(row);
    recalculate();
    if (moveFocus) select.focus();
  }

  get('fleet-add').addEventListener('click', () => addRow(true));
  list.addEventListener('input', recalculate);
  list.addEventListener('change', recalculate);
  get('fleet-apply').addEventListener('click', event => {
    const {invalid, value} = recalculate();
    if (invalid) {
      event.preventDefault();
      invalid.focus();
      return;
    }
    transfer(value);
  });
  window.addEventListener('pageshow', recalculate);
  addRow(false);
  addRow(false);
  panel.hidden = false;
})();
