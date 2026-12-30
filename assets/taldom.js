// План двух адресов. Заказчик задаёт время сам, число смен в форме не меняем.
(() => {
  const el = id => document.getElementById(id);
  const form = el('orderForm');
  const place = el('f-platform-place');
  const route = el('f-taldom-route');
  const box = el('td-calc');
  const first = el('td-first');
  const second = el('td-second');
  const address = el('td-address');
  const result = el('td-result');
  const apply = el('td-apply');
  const fields = ['td-work-a', 'td-work-b', 'td-travel', 'td-setup'].map(el);
  if (!form || !place || !route || !box || !first || !second || !address ||
      !result || !apply || fields.some(field => !field)) return;

  const rate = Number(box.dataset.rate);
  const money = sum => sum.toLocaleString('ru-RU').replace(/\s/g, ' ') + ' ₽';
  const key = value => value.trim().toLowerCase().replace(/ё/g, 'е').replace(/\s+/g, ' ');
  const towns = new Map(Array.from(first.options, option => [key(option.value), option.value]));
  const signal = input => input.dispatchEvent(new Event('input', {bubbles:true}));

  function transfer(text) {
    el('td-in-order').hidden = !text;
    if (route.value === text) return;
    route.value = text;
    signal(route);
  }

  function calculate() {
    const town = place.value.trim();
    const times = fields.map((field, index) => {
      const raw = field.value.trim();
      const valid = /^[0-9]{1,4}$/.test(raw) && (index >= 2 || Number(raw) > 0);
      field.setAttribute('aria-invalid', String(Boolean(raw) && !valid));
      return valid ? Number(raw) : null;
    });
    apply.disabled = true;
    if (!town || !second.value) {
      result.textContent = 'Укажите оба населённых пункта. Для другого места подачи заполните поле в заявке.';
      return '';
    }
    if (times.includes(null)) {
      result.textContent = 'Введите целые минуты во всех четырёх полях. Для работ на каждом адресе — от 1 минуты, для остальных полей — от 0. Максимум 9 999 минут в каждом поле.';
      return '';
    }

    const [a, b, travel, setup] = times;
    const available = Math.max(0, 480 - travel - setup);
    const balance = 480 - travel - setup - a - b;
    const gap = balance < 0 ? 'Не хватает ' + (-balance) + ' мин.' :
      balance === 0 ? 'Запаса времени нет.' : 'Запас ' + balance + ' мин.';
    const summary = 'На работу остаётся ' + available + ' мин из 480. Бригаде нужно ' +
      (a + b) + ' мин. ' + gap;
    result.textContent = summary + ' Для сравнения, автовышка 28 м на одну смену — ' +
      money(rate) + ', на два выезда по полной смене — ' + money(2 * rate) +
      '. Подача и дополнительные расходы отдельно.' + (balance < 0 ?
        ' Уточните стоимость продления или отдельного выезда.' : '');
    apply.disabled = false;
    const detail = address.value.trim();
    return town + ' → ' + second.value + (detail ? ' (' + detail + ')' : '') +
      '. Работа на первом адресе ' + a + ' мин, на втором ' + b + ' мин. Переезд ' +
      travel + ' мин, установка, перестановки и ожидание ' + setup + ' мин. ' +
      summary + ' Прошу сравнить общий выезд и два отдельных с учётом подачи.';
  }

  function update() {
    first.value = towns.get(key(place.value)) || '';
    const plan = calculate();
    if (route.value && route.value !== plan) transfer('');
  }

  first.addEventListener('change', () => {
    if (!first.value) {
      first.value = towns.get(key(place.value)) || '';
      place.focus();
      return;
    }
    place.value = first.value;
    signal(place);
    place.dispatchEvent(new Event('change', {bubbles:true}));
  });
  second.addEventListener('change', () => {
    address.value = '';
    update();
  });
  place.addEventListener('input', update);
  place.addEventListener('change', update);
  for (const field of [...fields, address]) field.addEventListener('input', update);
  apply.addEventListener('click', () => {
    const text = calculate();
    transfer(text);
    if (text) (el('order') || form).scrollIntoView({block:'start'});
  });
  function clear() {
    for (const field of fields) field.value = '';
    address.value = '';
    transfer('');
    update();
  }
  el('td-clear').addEventListener('click', clear);
  el('td-remove').addEventListener('click', () => transfer(''));
  form.addEventListener('submit', update, true);
  form.addEventListener('reset', () => setTimeout(clear, 0));
  window.addEventListener('pageshow', update);
  el('td-picker').hidden = false;
  box.hidden = false;
  update();
})();
