// Запрашиваем подбор одной вышки. Не складываем стоимость двух альтернатив.
(() => {
  const el = id => document.getElementById(id);
  const panel = el('rt-choice');
  const form = el('orderForm');
  const mode = el('local-mode');
  const model = el('local-lift-class');
  const town = el('f-order-area');
  const shifts = el('local-lift-shifts');
  const height = el('f-local-height');
  if (!panel || !form || !mode || !model || !town || !shifts || !height) return;

  const selected = document.createElement('div');
  selected.id = 'rt-selected';
  selected.hidden = true;
  const label = document.createElement('span');
  label.setAttribute('role','status');
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.dataset.liftDetail = 'Подбор вышки';
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.textContent = 'Убрать сравнение';
  selected.append(label, remove, detail);
  model.closest('.field').after(selected);

  function display(text) {
    if (detail.value === text) return;
    selected.hidden = !text;
    label.textContent = detail.value = text;
    detail.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function update() {
    const warning = panel.dataset.warning;
    if (warning) {
      display(warning + ' Сравнение 21 и 28 м отложено до уточнения параметров.');
      return;
    }
    const days = Number(shifts.value);
    let text = 'Нужна одна вышка. Сравните 21 и 28 м для одной точки по диаграммам и укажите подачу каждой отдельно.';
    if (days > 0) {
      const price = size => Number(model.querySelector('option[value="' + size + '"]').dataset.price);
      const amount = v => (v * days).toLocaleString('ru-RU') + ' ₽';
      const low = price(21), high = price(28);
      if (low && high) text += ' Смен — ' + days + '. Без подачи и доплат 21 м от ' + amount(low) +
        ', 28 м по 8 часов за смену — ' + amount(high) +
        '. Разница при такой же длительности и стартовой цене 21 м — ' + amount(high - low) +
        '. Подтвердите длительность и цену смены для 21 м.';
    } else text += ' Цены уточнить по графику.';
    display(text);
  }
  const clear = () => display('');
  function sync(event) {
    if (selected.hidden || event.target === detail) return;
    if (event.target === town || model.value || mode.value === 'crane' || !mode.value) clear();
    else update();
  }
  form.addEventListener('input', sync);
  form.addEventListener('change', sync);
  form.addEventListener('submit', sync, true);
  form.addEventListener('reset', clear);
  remove.addEventListener('click', clear);
  el('rt-apply').addEventListener('click', () => {
    if (mode.value !== 'both') mode.value = 'lift';
    model.value = '';
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    update();
    height.closest('details').open = true;
    el('local-lift').scrollIntoView({block:'start'});
    model.focus({preventScroll:true});
  });
  panel.hidden = false;
  const timing = el('rt-timing');
  if (!timing) return;
  const fields = ['rt-a', 'rt-b', 'rt-c', 'rt-d'].map(el);
  const summary = el('rt-summary');
  const send = el('rt-send');
  const schedule = el('local-lift-when');
  const duration = mins => Math.floor(mins / 60) + ' ч ' + (mins % 60) + ' мин';
  let inserted = '';

  // Никогда не заменяем график, введённый заказчиком вручную.
  function clearTiming() {
    if (inserted && inserted === schedule.value) {
      schedule.value = '';
      schedule.dispatchEvent(new Event('input', {bubbles:true}));
    }
    inserted = '';
  }
  function calculate() {
    send.hidden = true;
    const [a,b,c,d] = fields.map(f => f.valueAsNumber / 60000);
    if (fields.some(f => !f.value || !f.validity.valid)) {
      summary.textContent = 'Заполните все четыре поля времени.';
      return;
    }
    if (a >= b || c >= d || b > c) {
      summary.textContent = 'Проверьте порядок работы. Время у двух входов не должно пересекаться.';
      return;
    }
    const total = d - a, gap = c - b;
    const note = total > 480 ? 'Сверх восьми часов — ' + duration(total - 480) + '. Уточните доплату или стоимость двух выездов.'
      : total === 480 ? 'Ровно 8 часов без запаса.' : 'До восьми часов остаётся ' + duration(480 - total) + '.';
    summary.textContent = 'У двух входов — ' + duration(total - gap) +
      '. Между работами — ' + duration(gap) + '. От начала до выезда — ' + duration(total) + '. ' +
      note + (gap ? ' Согласуйте время перестановки с оператором.' : ' Времени на перестановку нет. Измените график, если нужен переезд.');
    if (!gap) return;
    if (schedule.value && schedule.value !== inserted) {
      summary.textContent += ' В заявке уже есть свой график. Чтобы перенести эти часы, очистите поле «График этой машины» у вышки.';
      return;
    }
    send.hidden = false;
    send.textContent = total > 480 ? 'В заявку с расчётом по графику' : 'В заявку на одну смену';
    return total;
  }
  fields.forEach(field => field.addEventListener('input', () => {
    clearTiming();
    calculate();
  }));
  schedule.addEventListener('input', calculate);
  town.addEventListener('input', clearTiming);
  town.addEventListener('change', clearTiming);
  form.addEventListener('reset', () => {
    inserted = '';
    fields.forEach(field => field.value = '');
    calculate();
  });
  send.addEventListener('click', () => {
    const minutes = calculate();
    if (!minutes) return;
    mode.value = ['crane','both'].includes(mode.value) ? 'both' : 'lift';
    shifts.value = minutes > 480 ? '' : '1';
    const [a,b,c,d] = fields.map(f => f.value);
    inserted = 'Вход 1 — ' + a + '–' + b + ', вход 2 — ' + c + '–' + d + ' МСК. Уточнить перестановку и ожидание.';
    schedule.value = inserted;
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    shifts.dispatchEvent(new Event('change', {bubbles:true}));
    schedule.dispatchEvent(new Event('input', {bubbles:true}));
    schedule.focus();
  });
  calculate();
  timing.hidden = false;
})();
