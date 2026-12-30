// Две независимые сметы. Все вычисления в копейках, без связи с формой заказа.
(() => {
  const get = id => document.getElementById(id);
  const panel = get('rt-totals');
  if (!panel) return;
  const result = get('rt-total-result');
  const amounts = Array.from(panel.querySelectorAll('input'));
  const format = cents => (cents / 100).toLocaleString('ru-RU', {
    minimumFractionDigits: cents % 100 ? 2 : 0, maximumFractionDigits: 2
  }).replace(/\s/g, ' ') + ' ₽';

  function read(input) {
    const text = input.value.trim();
    if (!text) return null;
    if (!/^(?:\d{1,7}|\d{1,3}(?:[ \u00a0\u202f]\d{3}){1,2})(?:[.,]\d{1,2})?$/.test(text)) return NaN;
    const [whole, fraction = ''] = text.replace(/\s/g, '').split(/[.,]/);
    const cents = Number(whole) * 100 + Number(fraction.padEnd(2, '0'));
    if (cents > 999999999 || (!cents && input.id.startsWith('rt-rate-'))) return NaN;
    return cents;
  }

  function calculate() {
    const values = amounts.map(read);
    amounts.forEach((input, index) => input.setAttribute('aria-invalid', String(Number.isNaN(values[index]))));
    if (values.some(Number.isNaN)) {
      result.textContent = 'Проверьте суммы. Ставка должна быть больше 0, расходы — от 0. Предел 9 999 999,99 ₽, до двух знаков после запятой.';
      return;
    }
    const shifts = [21, 28].map(height => Number(get('rt-count-' + height).value));
    if (values.includes(null) || !shifts.every(count => count === 1 || count === 2)) {
      result.textContent = 'Введите обе ставки и расходы для каждой вышки. Если расходов нет, укажите 0.';
      return;
    }

    const [rate21, extra21, rate28, extra28] = values;
    const a = rate21 * shifts[0] + extra21;
    const b = rate28 * shifts[1] + extra28;
    const difference = a === b ? 'Итоги равны.' :
      'Вышка ' + (a < b ? '21' : '28') + ' м дешевле на ' + format(Math.abs(a - b)) + '.';
    result.textContent = '21 м — ' + format(a) + ', 28 м — ' + format(b) + '. ' + difference;
  }

  panel.addEventListener('input', calculate);
  panel.addEventListener('change', calculate);
  get('rt-total-reset').addEventListener('click', () => {
    amounts.forEach(input => { input.value = ''; });
    panel.querySelectorAll('select').forEach(select => { select.value = '1'; });
    calculate();
  });
  calculate();
  panel.hidden = false;
})();
