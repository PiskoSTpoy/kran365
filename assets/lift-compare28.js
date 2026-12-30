(() => {
  const byId = id => document.getElementById(id);
  const field = name => byId('c28-' + name);
  const box = byId('compare28');
  const form = byId('orderForm');
  const shifts = byId('f-platform-shifts');
  const place = byId('f-platform-place');
  if (!box || !form || !shifts || !place) return;
  const days = field('days');
  const request = field('request');
  const rate = Number(box.dataset.rate) * 100;
  const format = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 2});
  const money = n => format.format(n / 100).replace(/\u00a0/g, ' ') + ' ₽';
  function amount(name) {
    const raw = field(name).value.trim().replace(/[ \u00a0\u202f]/g, '');
    if (raw === '') return null;
    if (!/^\d{1,8}([,.]\d{1,2})?$/.test(raw)) return NaN;
    return Math.round(Number(raw.replace(',', '.')) * 100);
  }
  const note = field('note');
  const apply = field('apply');
  const base = field('base');
  const diff = field('diff');
  let quote = '';
  let lastDays = days.value;
  function calculate() {
    if (lastDays !== days.value.trim()) {
      lastDays = days.value.trim();
      if (field('trip').value || field('extra').value) {
        field('trip').value = '';
        field('extra').value = '';
        note.textContent = 'Срок изменился. Уточните расходы на дорогу и доплаты за весь новый срок.';
      }
    }
    const n = Number(days.value);
    const trip = amount('trip');
    const price = amount('price');
    const hour = amount('hour');
    const extra = amount('extra');
    apply.disabled = true;
    quote = diff.textContent = '';
    if (!/^[1-9]\d{0,3}$/.test(days.value.trim())) {
      base.textContent = 'Укажите от 1 до 9999 целых смен.';
      return;
    }
    if (Number.isNaN(trip)) {
      base.textContent = 'Введите подачу и доплаты в рублях, до двух знаков после запятой.';
      return;
    }
    apply.disabled = false;
    const total = rate * n + trip;
    base.textContent = 'КРАН365 за ' + n * 8 + ' ч на объекте — ' +
      (trip === null ? money(rate * n) + ' без подачи и доплат. Уточните их по адресу.' :
        money(rate * n) + ' + ' + money(trip) + ' = ' + money(total) + ' по вашим данным.');
    quote = trip === null ? 'Уточните подачу и доплаты за весь срок.' :
      'По моим данным, подача и доплаты за весь заказ ' + money(trip) +
      '. Подтвердите итог с ними ' + money(total) + '.';
    if ([price, hour, extra].some(Number.isNaN) || price === 0) {
      diff.textContent = 'Проверьте суммы. Цена смены должна быть больше нуля, доплаты могут быть нулевыми.';
    } else if ([price, hour, extra].includes(null)) {
      diff.textContent = 'Укажите ставку 7+1, стоимость восьмого часа и прочие доплаты.';
    } else {
      const other = (price + hour) * n + extra;
      const delta = other - total;
      diff.textContent = '7+1 за те же ' + n * 8 + ' ч работы — ' + money(other) + '. ' +
        (trip === null ? 'Для сравнения нужна сумма подачи и доплат КРАН365.' :
          delta === 0 ? 'По введённым данным суммы равны.' :
          'По введённым данным ' + (delta > 0 ? 'КРАН365' : 'вариант 7+1') +
          ' дешевле на ' + money(Math.abs(delta)) + '.');
    }
  }
  function clearQuote() {
    if (!request.value) return;
    request.value = '';
    request.dispatchEvent(new Event('input', {bubbles:true}));
    note.textContent = 'Условия изменились. Перенесите обновлённый расчёт ещё раз.';
  }
  function allowed() {
    return byId('f-platform-class').value === '28 м' && !byId('f-platform-short').checked &&
      !byId('platform-total').hasAttribute('data-review');
  }
  const route = ['place', 'address', 'time', 'return'].map(s => byId('f-platform-' + s));
  route.push(byId('f-route-quote'));
  const saved = new Map(route.filter(Boolean).map(el => [el, el.value.trim()]));
  function sync(event) {
    const el = event?.target;
    if (el === request) return;
    const changed = saved.get(el) && saved.get(el) !== el.value.trim();
    if (saved.has(el) && event.type === 'change') saved.set(el, el.value.trim());
    if (changed) {
      field('trip').value = '';
      field('extra').value = '';
    }
    if (changed || el === shifts || el?.id === 'f-platform-class' || !allowed()) clearQuote();
    if (!event || el === shifts) days.value = shifts.value.trim() || '1';
    calculate();
  }
  box.addEventListener('input', e => {
    if (e.target === days || e.target === field('trip')) clearQuote();
    calculate();
  });
  form.addEventListener('input', sync);
  form.addEventListener('change', sync);
  apply.addEventListener('click', () => {
    calculate();
    if (!quote) return;
    if (!allowed()) {
      note.textContent = 'В заявке другие условия. Расчёт доступен для одной стандартной вышки 28 м на полные смены.';
      return;
    }
    shifts.value = days.value.trim();
    shifts.dispatchEvent(new Event('change', {bubbles:true}));
    if (!allowed() || !quote) return;
    for (const el of saved.keys()) saved.set(el, el.value.trim());
    request.value = quote;
    request.dispatchEvent(new Event('input', {bubbles:true}));
    note.textContent = 'Расчёт добавлен в черновик. Укажите адрес и время работы в заявке.';
    byId('order').scrollIntoView({block:'start'});
  });
  box.hidden = false;
  sync();
})();