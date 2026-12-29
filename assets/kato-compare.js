(() => {
  'use strict';
  const box = document.getElementById('kato-compare');
  if (!box) return;
  const el = name => document.getElementById('kato-' + name);
  const rub = n => n.toLocaleString('ru-RU') + ' ₽';
  function estimate(side) {
    const output = el(side + '-sum');
    const values = {};
    let missing = false;
    let invalid = false;
    for (const name of ['count', 'rate', 'min', 'out', 'back', 'extra']) {
      const input = el(side + '-' + name);
      const raw = input.value.trim().replace(/[\s\u00a0]+/g, '');
      const positive = ['count', 'min', 'rate'].includes(name);
      const limit = ['count', 'min'].includes(name) ? 9999 : 999999999;
      const valid = /^\d+$/.test(raw) && Number(raw) <= limit && (!positive || Number(raw) > 0);
      input.setAttribute('aria-invalid', String(Boolean(raw) && !valid));
      if (!raw) missing = true;
      else if (!valid) invalid = true;
      values[name] = Number(raw);
    }
    if (invalid || missing) {
      output.textContent = invalid ? 'Укажите целые суммы до 999 999 999 ₽ и от 1 до 9999 смен. Ставка должна быть больше нуля.' : '';
      return null;
    }
    const shifts = Math.max(values.count, values.min);
    const rent = shifts * values.rate;
    const costs = values.out + values.back + values.extra;
    const total = rent + costs;
    output.textContent = 'Смен к оплате — ' + shifts + (values.min > values.count ? ' по минимуму договора' : '') +
      '. Аренда ' + rub(rent) + ', расходы сверх аренды ' + rub(costs) + '. Итого ' + rub(total) + '.';
    return total;
  }

  function compare() {
    const a = estimate('a');
    const b = estimate('b');
    el('diff').textContent = a === null || b === null
      ? 'Для сравнения заполните обе сметы. Суммы в заявку не переносятся.'
      : a === b ? 'Итоговые суммы совпадают.'
      : 'Смета ' + (a < b ? 'А' : 'Б') + ' дешевле на ' + rub(Math.abs(a - b)) + '.';
  }
  box.addEventListener('input', compare);
  window.addEventListener('pageshow', compare);
  el('clear').addEventListener('click', () => {
    box.querySelectorAll('input').forEach(field => { field.value = ''; });
    compare();
    el('a-count').focus();
  });
  compare();
  box.hidden = false;
})();
