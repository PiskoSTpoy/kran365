(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const panel = get('lot-panel');
  const brief = get('lot-brief');
  if (!panel || !brief) return;
  const format = n => n.toLocaleString('ru-RU', {maximumFractionDigits: 3}).replace(/\u00a0/g, ' ');
  const kg = n => format(n / 1000) + ' кг';
  const rows = Array.from(panel.querySelectorAll('[data-lot-row]'));
  const transfer = get('lot-transfer');
  const output = get('lot-result');

  function attach(value) {
    if (brief.value === value) return;
    brief.value = value;
    get('lot-preview').hidden = !value;
    brief.dispatchEvent(new Event('input', {bubbles: true}));
  }

  function calculate() {
    let grams = 0;
    let max = 0;
    const parts = [];
    transfer.disabled = true;
    for (const row of rows) {
      const [qty, weight] = row.querySelectorAll('input');
      const count = qty.value.trim();
      if (!count || /^0+$/.test(count)) continue;
      const mass = weight.value.trim().replace(',', '.') || weight.placeholder;
      if (!/^\d{1,5}$/.test(count) || !/^\d{1,6}(\.\d{1,3})?$/.test(mass) || Number(mass) <= 0) {
        output.textContent = row.dataset.lotRow + ' — укажите целое количество и массу больше нуля в кг (до трёх знаков после запятой).';
        return '';
      }
      const item = Math.round(Number(mass) * 1000);
      grams += Number(count) * item;
      max = Math.max(item, max);
      parts.push(row.dataset.lotRow + ' × ' + Number(count) + ' по ' + kg(item) +
        (weight.value.trim() ? '' : ' (справочно)'));
    }
    if (!parts.length) {
      output.textContent = 'Введите количество для расчёта.';
      return '';
    }
    const total = 'Всего ' + kg(grams) + '. Масса самой тяжёлой единицы без оснастки — ' + kg(max) + '.';
    output.textContent = total;
    transfer.disabled = false;
    const note = get('lot-note');
    return [get('lot-mode').value, ...parts, total, note.value.trim() &&
      note.closest('label').textContent.trim() + ' — ' + note.value.trim()].filter(Boolean).join('\n');
  }

  function refresh() {
    const updated = calculate();
    if (brief.value) attach(updated);
  }
  panel.addEventListener('input', refresh);
  panel.addEventListener('change', refresh);
  get('lot-remove').addEventListener('click', () => attach(''));
  transfer.addEventListener('click', () => {
    attach(calculate());
    if (brief.value) location.hash = 'order';
  });
  panel.hidden = false;
  window.addEventListener('pageshow', refresh);
  refresh();
})();
