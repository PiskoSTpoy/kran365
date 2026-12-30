// Считаем время на складе. Срок аренды и класс вышки выбирает заказчик в форме.
(() => {
  const el = id => document.getElementById(id);
  const form = el('orderForm');
  const place = el('f-platform-place');
  const plan = el('f-podolsk-gates');
  const town = el('pg-town');
  const result = el('pg-result');
  const apply = el('pg-apply');
  const fields = ['pg-start-a', 'pg-start-b', 'pg-work-a', 'pg-work-b', 'pg-move'].map(el);
  if (!form || !place || !plan || !town || !result || !apply || fields.some(f => !f)) return;

  const key = value => value.trim().toLowerCase().replace(/ё/g, 'е').replace(/\s+/g, ' ');
  const towns = new Map(Array.from(town.options, o => [key(o.value), o.value]));
  const signal = field => field.dispatchEvent(new Event('input', {bubbles: true}));
  const pad = n => String(n).padStart(2, '0');
  const time = n => pad(Math.floor(n / 60)) + ':' + pad(n % 60);

  function transfer(text) {
    el('pg-in-order').hidden = !text;
    if (plan.value === text) return;
    plan.value = text;
    signal(plan);
  }

  function calculate() {
    const values = fields.map((field, i) => {
      const raw = field.value.trim();
      let value = null;
      if (i < 2) {
        if (/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(raw)) {
          const [h, m] = raw.split(':').map(Number);
          value = h * 60 + m;
        }
      } else if (/^\d{1,4}$/.test(raw) && Number(raw) <= 1440 && (i === 4 || Number(raw) > 0)) {
        value = Number(raw);
      }
      field.setAttribute('aria-invalid', String(Boolean(raw) && value === null));
      return value;
    });
    apply.disabled = true;
    const location = place.value.trim();
    if (!location || values.includes(null)) {
      result.textContent = !location ? 'Укажите место подачи.' :
        'Укажите оба времени и целые минуты работы у каждой рампы от 1 до 1440. Для переезда допустимо от 0 до 1440 минут.';
      return '';
    }
    const [start, opens, first, second, move] = values;
    if (opens < start) {
      result.textContent = 'Укажите рампы в порядке доступности в течение одного дня.';
      return '';
    }
    const ready = start + first + move;
    const wait = Math.max(0, opens - ready);
    const next = ready + wait;
    const end = next + second;
    if (end > 1440) {
      result.textContent = 'Работа переходит на следующий день. Укажите даты и часы обеих рамп в комментарии к заявке.';
      return '';
    }
    const total = end - start;
    const margin = 480 - total;
    const balance = margin < 0 ? 'Сверх 8 часов — ' + (-margin) + ' мин.' :
      margin === 0 ? 'Ровно 8 часов, без запаса.' : 'Запас ' + margin + ' мин до конца 8 часов.';
    const summary = 'Ожидание ' + wait + ' мин. Вторая рампа с ' + time(next) + ' до ' +
      time(end) + '. Всего ' + total + ' мин. ' + balance;
    result.textContent = summary + ' При двух подачах работа займёт ' + first + ' и ' + second +
      ' мин без учёта дороги.' + (next > opens ? ' Уточните, останется ли вторая рампа свободна к ' + time(next) + '.' : '');
    apply.disabled = false;
    return location + '. Первая рампа с ' + time(start) + ' до ' + time(start + first) +
      ' (' + first + ' мин). Переезд ' + move + ' мин. Вторая доступна с ' + time(opens) +
      ', работа ' + second + ' мин. ' + summary +
      ' Прошу сравнить один выезд с ожиданием и две отдельные подачи. Укажите оплату ожидания, продления, минимум заказа и цену каждой подачи.';
  }

  function update() {
    town.value = towns.get(key(place.value)) || '';
    const text = calculate();
    if (plan.value && plan.value !== text) transfer('');
  }

  town.addEventListener('change', () => {
    if (!town.value) {
      town.value = towns.get(key(place.value)) || '';
      place.focus();
      return;
    }
    place.value = town.value;
    signal(place);
    place.dispatchEvent(new Event('change', {bubbles: true}));
  });
  for (const field of [...fields, place]) {
    field.addEventListener('input', update);
    field.addEventListener('change', update);
  }
  apply.addEventListener('click', () => {
    const text = calculate();
    transfer(text);
    if (text) (el('order') || form).scrollIntoView({block:'start'});
  });
  function clear() {
    for (const field of fields) field.value = '';
    transfer('');
    update();
  }
  el('pg-clear').addEventListener('click', clear);
  el('pg-remove').addEventListener('click', () => transfer(''));
  form.addEventListener('submit', update, true);
  form.addEventListener('reset', () => setTimeout(clear, 0));
  window.addEventListener('pageshow', update);
  el('pg-calc').hidden = false;
  update();
})();
