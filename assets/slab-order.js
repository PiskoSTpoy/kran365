(function () {
  'use strict';
  const mode = document.getElementById('f-slab-mode');
  document.querySelectorAll('[data-slab-mode]').forEach(function (link) {
    link.addEventListener('click', function (event) {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      mode.selectedIndex = Number(link.dataset.slabMode);
      mode.dispatchEvent(new Event('input', { bubbles: true }));
      mode.dispatchEvent(new Event('change', { bubbles: true }));
    });
  });

  const el = id => document.getElementById(id);
  const cost = el('slab-cost');
  if (!cost) return;
  const count = el('slab-count');
  const rate = Number(cost.dataset.rate);
  const transfer = el('slab-transfer');
  const attached = el('f-slab-count');
  const rub = new Intl.NumberFormat('ru-RU', {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const valid = () => /^[1-9]\d{0,5}$/.test(count.value.trim());

  function attach(value) {
    attached.value = value;
    el('slab-attached').hidden = !value;
    el('slab-attached-text').textContent = value ? 'Всего плит в партии — ' + value + ' шт. ' : '';
    attached.dispatchEvent(new Event('input', {bubbles: true}));
    attached.dispatchEvent(new Event('change', {bubbles: true}));
  }

  function refresh() {
    const value = count.value.trim();
    if (attached.value && attached.value !== value) attach('');
    transfer.hidden = !valid() || el('orderForm').hidden;
    let text = '';
    if (valid()) {
      const unit = multiplier => rub.format(rate * multiplier / Number(value)) + ' ₽';
      text = 'Доля аренды дорожного автокрана 25 т на одну плиту без подачи и доплат. ' +
        'Одна смена — ' + unit(1) + ', две смены — ' + unit(2) + '.';
    } else if (value) {
      text = 'Введите целое число плит от 1 до 999 999.';
    }
    el('slab-result').textContent = text;
  }

  count.addEventListener('input', refresh);
  count.addEventListener('change', refresh);
  transfer.addEventListener('click', event => {
    if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (valid()) attach(count.value.trim());
    else event.preventDefault();
  });
  el('slab-remove').addEventListener('click', () => {
    attach('');
    mode.focus();
  });
  el('orderForm').addEventListener('reset', () => attach(''));
  window.addEventListener('pageshow', refresh);
  cost.hidden = false;
  refresh();
})();
