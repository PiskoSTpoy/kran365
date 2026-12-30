// Две сметы за один выезд. Деньги считаем в копейках, цены в заявку не переносим.
(() => {
  const panel = document.getElementById('oq-form');
  if (!panel) return;
  const output = document.getElementById('oq-result');
  const fields = Array.from(panel.querySelectorAll('input'));
  const format = cents => (cents / 100).toLocaleString('ru-RU', {
    minimumFractionDigits: cents % 100 ? 2 : 0, maximumFractionDigits: 2
  }).replace(/\s/g, ' ') + ' ₽';

  function money(text, allowZero) {
    if (!/^(?:\d{1,7}|\d{1,3}(?:[ \u00a0\u202f]\d{3}){1,2})(?:[.,]\d{1,2})?$/.test(text)) return NaN;
    const [rubles, fraction = ''] = text.replace(/\s/g, '').split(/[.,]/);
    const cents = Number(rubles) * 100 + Number(fraction.padEnd(2, '0'));
    return cents > 999999999 || (!allowZero && !cents) ? NaN : cents;
  }

  function offer(key, title) {
    function read(name) {
      const input = document.getElementById('oq-' + name + '-' + key);
      const text = input.value.trim();
      if (!text) return null;
      const value = input.inputMode === 'numeric'
        ? (/^\d{1,2}$/.test(text) && +text >= 1 && +text <= 24 ? +text : NaN)
        : money(text, name === 'delivery');
      if (Number.isNaN(value)) input.setAttribute('aria-invalid', 'true');
      return value;
    }
    const rate = read('rate');
    const included = read('included');
    const hours = read('hours');
    const delivery = read('delivery');
    const overtime = hours && included ? Math.max(0, hours - included) : 0;
    const extra = read('extra');
    if ([rate, included, hours, delivery].includes(null)) return null;
    if (overtime && extra === null) return { missing: title };
    const total = rate + delivery + overtime * (extra || 0);
    const detail = overtime ? 'доплата за ' + overtime + ' ч — ' + format(overtime * extra) : 'без продления';
    return { title, total, line: title + ' — ' + format(total) + ' (' + detail + ').' };
  }

  function calculate() {
    fields.forEach(field => field.removeAttribute('aria-invalid'));
    const a = offer('a', 'С дороги');
    const b = offer('b', 'С заездом на участок');
    if (panel.querySelector('[aria-invalid="true"]')) {
      output.textContent = 'Проверьте значения. Часы от 1 до 24, только целые. Ставки больше 0, подача от 0. Суммы до 9 999 999,99 ₽ с точностью до копейки.';
    } else if (!a || !b) {
      output.textContent = 'Для обеих смет укажите цену смены, часы в ставке, время на объекте и подачу. Если подача включена, укажите 0.';
    } else if (a.missing || b.missing) {
      output.textContent = 'Укажите цену дополнительного часа для варианта «' + (a.missing || b.missing) + '».';
    } else {
      const difference = a.total === b.total ? 'Итоги равны.' :
        (a.total < b.total ? a.title : b.title) + ' дешевле на ' + format(Math.abs(a.total - b.total)) + '.';
      output.textContent = [a.line, b.line, difference].join(' ');
    }
  }

  panel.addEventListener('input', calculate);
  panel.addEventListener('change', calculate);
  document.getElementById('oq-reset').addEventListener('click', () => {
    fields.forEach(field => { field.value = ''; });
    calculate();
  });
  calculate();
  panel.hidden = false;
})();
