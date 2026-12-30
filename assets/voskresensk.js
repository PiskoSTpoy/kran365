// Переезд и ожидание считаются в рабочем времени только по выбору заказчика.
(() => {
  const byId = id => document.getElementById(id);
  const box = byId('vs-calc'), form = byId('orderForm');
  const plan = byId('f-vosk-plan'), kind = byId('f-vosk-kind');
  if (!box || !form || !plan || !kind) return;
  const machine = byId('vs-kind'), result = byId('vs-result'), note = byId('vs-note');
  const apply = byId('vs-apply');
  const fields = ['vs-first', 'vs-second', 'vs-trip', 'vs-wait'].map(byId);

  function store(value) {
    if (plan.value === value) return;
    plan.value = value;
    plan.dispatchEvent(new Event('input', {bubbles: true}));
  }

  function margin(minutes) {
    if (!minutes) return 'ровно по графику, без запаса';
    return (minutes > 0 ? 'запас ' : 'сверх графика ') + Math.abs(minutes) + ' мин';
  }

  function calculate() {
    const valid = fields.every(f => /^\d+$/.test(f.value) && f.validity.valid);
    apply.disabled = !valid;
    apply.textContent = 'В заявку — ' + machine.value.toLowerCase() + ' и график';
    if (!valid) {
      result.textContent = 'Укажите целые минуты до 1440 в каждом поле. На каждой точке нужна хотя бы минута. Если переезда или ожидания нет, укажите 0.';
      return '';
    }
    const [a, b, trip, wait] = fields.map(f => f.valueAsNumber);
    const total = a + b + trip + wait;
    result.textContent = 'Всего ' + total + ' мин. При 8 часах работы — ' + margin(480 - total) +
      '. При 7 рабочих часах и часе подачи — ' + margin(420 - total) + '.';
    return machine.value + '. Первая точка ' + a + ' мин, вторая ' + b + ' мин, переезд ' +
      trip + ' мин, ожидание ' + wait + ' мин. Всего ' + total +
      ' мин. Прошу согласовать график, подачу и условия оплаты переезда и ожидания.';
  }

  function changed() {
    note.textContent = plan.value ? 'Прежний график убран из заявки. Добавьте новый после расчёта.' : '';
    store('');
    calculate();
  }
  fields.forEach(f => f.addEventListener('input', changed));
  machine.addEventListener('change', changed);
  kind.addEventListener('change', () => {
    if (plan.value && kind.value !== machine.value) changed();
  });
  apply.addEventListener('click', () => {
    const text = calculate();
    if (!text) return;
    kind.value = machine.value;
    kind.dispatchEvent(new Event('change', {bubbles: true}));
    store(text);
    note.textContent = 'В заявке выбрана техника «' + machine.value + '» и добавлен график. Укажите адреса и время доступа.';
  });
  function reset() {
    fields.forEach(f => { f.value = ''; });
    changed();
    note.textContent = '';
  }
  byId('vs-reset').addEventListener('click', reset);
  form.addEventListener('reset', reset);
  box.hidden = false;
  calculate();
})();
