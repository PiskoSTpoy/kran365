(() => {
  const get = id => document.getElementById(id);
  const form = get('orderForm');
  const road = get('road');
  const cls = get('f-platform-class');
  const place = get('f-platform-place');
  const shifts = get('f-platform-shifts');
  const short = get('f-platform-short');
  const summary = get('platform-total');
  const saved = get('road-request');
  const apply = get('road-apply');
  const info = get('road-info');
  const mode = get('road-mode');
  const away = get('road-out');
  const back = get('road-back');
  const rate = get('road-rate');
  const trip = get('road-trip');
  const stay = get('road-stay');
  const work = get('road-work');
  const once = get('road-once');
  const daily = get('road-daily');
  const diff = get('road-diff');
  const fields = [[get('road-place'), place], [get('road-height'), cls], [get('road-shifts'), shifts]];
  const height = get('road-height');
  for (const option of cls.options) height.append(option.cloneNode(true));
  const number = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 2});
  const coins = new Intl.NumberFormat('ru-RU', {minimumFractionDigits:2, maximumFractionDigits:2});
  const rub = kopecks => (kopecks % 100 ? coins : number).format(kopecks / 100) + ' ₽';
  const amount = input => {
    const raw = input.value.trim().replace(/[ \u00a0\u202f]/g, '');
    return /^\d{1,7}([,.]\d{1,2})?$/.test(raw) ? Math.round(Number(raw.replace(',', '.')) * 100) : null;
  };
  const inputs = [away, back, rate, trip, stay];
  let previousPlace = place.value;
  let previousClass = cls.value;
  const address = get('f-platform-address');
  let previousAddress = address.value;
  let draft = '';
  function render() {
    const n = /^[1-9]\d{0,3}$/.test(shifts.value) ? Number(shifts.value) : 0;
    const selected = cls.selectedOptions[0];
    const price = Number(selected?.dataset.rate);
    const km = mode.value === 'km';
    const fixed = selected?.dataset.shiftHours === '8';
    const prefix = fixed ? '' : 'ориентир от ';
    const active = n && price && !short.checked && !summary.hasAttribute('data-review');
    for (const [a,b] of fields) if (a.value !== b.value) a.value = b.value;
    // Existing .field styles set display explicitly even on a hidden wrapper.
    function hide(input, flag) {
      input.parentElement.hidden = flag;
      input.parentElement.style.display = flag ? 'none' : '';
    }
    for (const input of [away,back,rate]) hide(input, !km);
    hide(trip, km);
    hide(stay, n <= 1);
    if (place.value !== previousPlace || (previousAddress && previousAddress !== address.value)) {
      for (const input of inputs) input.value = '';
    } else if (previousClass !== cls.value) {
      rate.value = trip.value = stay.value = '';
    }
    previousAddress = address.value;
    previousPlace = place.value;
    previousClass = cls.value;
    apply.disabled = true;
    work.textContent = daily.textContent = once.textContent = diff.textContent = draft = '';
    if (!active) {
      work.textContent = short.checked ? 'Для короткого выезда уточните минимальную оплату в заявке.' :
        !n ? 'Укажите целое число смен от 1 до 9999.' :
        'Цена по запросу. Уточните комплектацию и условия подачи в заявке.';
      return;
    }
    const base = price * 100 * n;
    work.textContent = 'Без подачи и доплат — ' + prefix + rub(base) + '. Число смен — ' + n +
      (fixed ? ' (по 8 часов)' : '') + '.';
    const [out, ret, perKm, flat, parking] = inputs.map(amount);
    const route = km ? [away, back, rate] : [trip];
    if (n > 1) route.push(stay);
    if (route.some(el => el.value.trim() && amount(el) === null)) {
      diff.textContent = 'Введите неотрицательные числа, до двух цифр после запятой.';
      return;
    }
    if (km && (out === null || ret === null)) {
      diff.textContent = 'Заполните оба направления. Если возврат включён, укажите 0 км обратно.';
      return;
    }
    const mileage = km ? out + ret : 0;
    if (km && (mileage > 1000000 || perKm > 10000000)) {
      diff.textContent = 'Проверьте длину маршрута и ставку за километр.';
      return;
    }
    const kmLabel = count => km ? number.format(mileage * count / 100) + ' км, ' : '';
    const byTrip = km ? (perKm === null ? null : Math.round(mileage * perKm / 100)) : flat;
    const label = n > 1 ? 'Выезд на каждую смену' : 'Один выезд';
    if (byTrip === null) {
      daily.textContent = label + ' — ' + kmLabel(n) + 'стоимость подачи по запросу.';
      if (n > 1 && km) once.textContent = 'Со стоянкой — ' + kmLabel(1) + 'плюс расходы на перерыв.';
      return;
    }
    const many = base + byTrip * n;
    daily.textContent = label + ' — ' + kmLabel(n) + prefix + rub(many) + '.';
    if (n > 1) {
      const saving = byTrip * (n - 1);
      if (parking === null) {
        once.textContent = 'Со стоянкой — ' + kmLabel(1) + prefix + rub(base + byTrip) + ' плюс стоянка и ожидание.';
        diff.textContent = 'Чтобы узнать разницу, укажите расходы за перерыв. Если их нет, поставьте 0.';
      } else {
        once.textContent = 'Со стоянкой — ' + kmLabel(1) + prefix + rub(base + byTrip + parking) + '.';
        diff.textContent = saving === parking ? 'Оба варианта стоят одинаково.' :
          (saving > parking ? 'Со стоянкой дешевле на ' : 'С ежедневным выездом дешевле на ') +
          rub(Math.abs(saving - parking)) + '.';
      }
    }
    const terms = km ? number.format(out/100) + ' км туда и ' + number.format(ret/100) + ' км обратно по ' +
      rub(perKm) + '/км' : rub(flat) + ' за выезд с возвратом';
    draft = terms + (n > 1 && parking !== null ? ', расходы за перерыв ' + rub(parking) : '') +
      '. ' + daily.textContent + (n > 1 ? ' ' + once.textContent : '') + ' Прошу проверить условия и итог.';
    apply.disabled = false;
  }
  function update() {
    render();
    if (saved.value && saved.value !== draft) {
      saved.value = '';
      info.textContent = 'Условия изменились. Добавьте новый расчёт в заявку, если он нужен.';
      saved.dispatchEvent(new Event('input', {bubbles:true}));
    }
  }
  for (const [a,b] of fields) {
    const sync = () => {
      if (a.value === b.value) return;
      b.value = a.value;
      b.dispatchEvent(new Event('input', {bubbles:true}));
      if (b === cls) b.dispatchEvent(new Event('change', {bubbles:true}));
    };
    a.addEventListener('input', sync);
    a.addEventListener('change', sync);
  }
  apply.addEventListener('click', () => {
    update();
    if (!draft) return;
    saved.value = draft;
    saved.dispatchEvent(new Event('input', {bubbles:true}));
    info.textContent = 'Расчёт добавлен. Проверьте адрес и дату в заявке.';
    get('order').scrollIntoView({block:'start'});
  });
  for (const event of ['input','change']) {
    road.addEventListener(event, update);
    form.addEventListener(event, update);
  }
  form.addEventListener('submit', update, true);
  window.addEventListener('pageshow', update);
  update();
  road.hidden = false;
})();
