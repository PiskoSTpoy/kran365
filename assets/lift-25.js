(() => {
  const form = document.querySelector('#bill25');
  if (!form) return;
  const get = id => document.getElementById('bill25-' + id);
  const cash = n => n.toLocaleString('ru-RU') + ' ₽';
  const read = name => get(name).validity.valid ? get(name).valueAsNumber : NaN;
  const result = get('result');
  const prompt = 'Заполните оба варианта. Часы от 1 до 24, суммы в целых рублях.';
  function compare() {
    const time = read('time'), included = read('included');
    const over = time > included ? time - included : 0;
    get('more').hidden = !over;
    get('extra').disabled = !over;
    if (!form.checkValidity()) {
      result.textContent = over && !Number.isFinite(read('extra'))
        ? 'Укажите цену продления на ' + over + ' ч по условиям сметы.'
        : prompt;
      return;
    }
    const hours = Math.max(time, read('min'));
    const a = hours * read('rate') + read('trip');
    const b = read('base') + read('travel') + (over ? over * read('extra') : 0);
    const diff = a === b ? 'Стоимость одинакова.' :
      (a < b ? 'Почасовая оплата' : 'Смена') + ' дешевле на ' + cash(Math.abs(a - b)) + '.';
    result.textContent = 'По часам (' + hours + ' ч) с подачей — ' + cash(a) + '. Смена' +
      (over ? ' с продлением на ' + over + ' ч' : '') + ' с подачей — ' + cash(b) + '. ' + diff;
  }
  form.addEventListener('submit', e => e.preventDefault());
  form.addEventListener('input', compare);
  form.addEventListener('reset', () => {
    get('more').hidden = true;
    get('extra').disabled = true;
    result.textContent = prompt;
  });
  form.hidden = false;
  compare();
})();
