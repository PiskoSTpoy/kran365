// График поставки ферм не задаёт срок аренды техники.
(() => {
  const id = key => document.getElementById(key);
  const plan = id('truss-plan');
  if (!plan) return;
  const form = id('orderForm');
  const trips = id('truss-trips');
  const last = id('truss-last');
  const mode = id('local-mode');
  const model = id('local-crane-class');
  const days = id('local-lift-shifts');
  const parking = id('truss-lift-stay');

  // Место для отдельного расчёта не меняет адрес крана и разгрузки ферм.
  const source = form.querySelector('[data-ram-lights]');
  const pick = id('ram-light-place');
  const link = id('ram-light-link');
  if (source && pick && link) {
    function lighting() {
      // Общая форма уже исключила свободный текст и неподходящий класс.
      const params = new URLSearchParams(source.hash.replace(/^#order\?/, ''));
      if (pick.value) params.set('place', pick.value);
      const name = params.get('place');
      id('ram-light-status').textContent = name ? 'В расчёт перейдёт место подачи — ' + name + '.' :
        'Название вне списка. Введите его повторно в форме освещения.';
      link.href = source.pathname + (params.size ? '#order?' + params : '#order');
    }
    new MutationObserver(lighting).observe(source, {attributes:true, attributeFilter:['href']});
    pick.addEventListener('change', lighting);
    id('f-order-area').addEventListener('input', () => {
      pick.value = '';
      lighting();
    });
    window.addEventListener('pageshow', lighting);
    id('ram-light-choice').hidden = false;
    lighting();
  }

  const panel = id('ram-panel');
  if (panel) {
    const lift = id('local-lift-class');
    const rate = Number(lift.querySelector('[value="28"][data-shift-hours="8"]').dataset.price);
    const note = id('ram-plan');
    const surface = id('ram-area');
    const amount = n => n.toLocaleString('ru-RU', {maximumFractionDigits:2}).replace(/\s/g,' ');
    const rub = n => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' ₽';
    // Целые сотые доли м² исключают лишнюю смену при делении десятичных дробей.
    function units(field) {
      const raw = field.value.trim();
      return /^\d{1,7}([.,]\d{1,2})?$/.test(raw) ? Math.round(Number(raw.replace(',', '.')) * 100) : 0;
    }
    const options = ['free', 'busy'].map((key, i) => ({
      pace:id('ram-' + key), output:id('ram-' + key + '-result'),
      use:id('ram-' + key + '-use'), label:i ? 'С перерывами у ворот' : 'Свободный фасад'
    }));
    function calculate() {
      const area = units(surface);
      for (const opt of options) {
        const pace = units(opt.pace);
        const count = area && pace ? Math.ceil(area / pace) : 0;
        opt.count = count <= 60 ? count : 0;
        opt.use.parentElement.hidden = !opt.count;
        let result = '';
        if (count > 60) result = 'Больше 60 смен. Запросите условия длительной аренды.';
        else if (count) {
          const cost = count * rate;
          result = 'Смен — ' + count + ' (по 8 часов). Аренда — ' + rub(cost) +
            ', ' + (cost * 100 < area ? 'менее 1 ₽' : 'около ' + rub(cost * 100 / area)) + ' за м² без подачи.';
        } else if ((!area && surface.value) || (!pace && opt.pace.value)) {
          result = 'Укажите площадь и выработку больше нуля, до двух знаков после запятой.';
        }
        opt.output.textContent = result;
      }
      const [a, b] = options.map(o => o.count);
      id('ram-difference').textContent = a && b ? (a === b ? 'Стоимость аренды одинакова.' :
        'Разница в аренде за весь срок — ' + rub(Math.abs(a-b)*rate) + ' без подачи.') : '';
    }
    function removePlan() {
      note.value = '';
      id('ram-graph').hidden = true;
      note.dispatchEvent(new Event('input', {bubbles:true}));
    }
    id('ram-remove').addEventListener('click', removePlan);
    panel.addEventListener('input', () => {
      if (note.value) removePlan();
      calculate();
    });
    for (const opt of options) {
      opt.use.addEventListener('click', () => {
        calculate();
        if (!opt.count) return;
        note.value = opt.label + ', ' + amount(units(surface)/100) + ' м², ' +
          amount(units(opt.pace)/100) + ' м² за смену';
        note.dataset.days = days.value = String(opt.count);
        id('ram-graph').hidden = false;
        lift.value = '28';
        mode.value = ['crane', 'both'].includes(mode.value) ? 'both' : 'lift';
        mode.dispatchEvent(new Event('change', {bubbles:true}));
        days.focus();
      });
    }
    form.addEventListener('change', () => {
      if (note.value && (days.value !== note.dataset.days || lift.value !== '28' ||
          !['lift','both'].includes(mode.value))) removePlan();
    });
    form.addEventListener('reset', () => {
      for (const field of panel.querySelectorAll('input')) field.value = '';
      id('ram-graph').hidden = true;
      calculate();
    });
    panel.hidden = false;
    window.addEventListener('pageshow', calculate);
    calculate();
  }

  function sync() {
    last.hidden = !trips.value;
    for (const field of last.querySelectorAll('input,select')) field.disabled = last.hidden;
    parking.disabled = !(Number(days.value) > 1 || days.value === 'long');
    parking.parentElement.hidden = parking.disabled;
    parking.parentElement.style.display = parking.disabled ? 'none' : '';
    if (parking.disabled) parking.value = '';
  }
  function clearLast() {
    if (!trips.value) {
      for (const field of last.querySelectorAll('input,select')) field.value = '';
    }
  }
  trips.addEventListener('change', clearLast);
  form.addEventListener('input', sync, true);
  form.addEventListener('change', sync, true);
  window.addEventListener('pageshow', sync);
  form.addEventListener('reset', () => queueMicrotask(() => {
    mode.dispatchEvent(new Event('change', {bubbles:true}));
  }));
  id('truss-reset').addEventListener('click', () => {
    for (const field of plan.querySelectorAll('input,select')) field.value = '';
    trips.dispatchEvent(new Event('change', {bubbles:true}));
    trips.focus();
  });
  document.querySelector('[data-truss-open]')?.addEventListener('click', event => {
    if (event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    if (!mode.value && !model.value) model.value = '32';
    mode.value = ['both','lift'].includes(mode.value) ? 'both' : 'crane';
    plan.open = true;
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    trips.focus();
  });
  sync();
})();
