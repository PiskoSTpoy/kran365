// В форму переносится только текст о технике и сроке. Расходы не сохраняем.
(() => {
  const get = id => document.getElementById(id);
  const block = get('company-calc');
  const order = get('orderForm');
  const plan = get('f-company-plan');
  if (!block || !order || !plan || !order.contains(plan)) return;

  const mode = get('company-mode');
  const result = get('company-result');
  const apply = get('company-apply');
  const machines = ['lift', 'crane'].map(key => {
    const box = get('company-' + key);
    return {
      key, box, title:box.dataset.title, rate:Number(box.dataset.rate),
      shifts:get(box.id + '-shifts'), extra:get(box.id + '-extra')
    };
  });
  const rub = value => value.toLocaleString('ru-RU').replace(/\s/g, ' ') + ' ₽';

  function duration(n) {
    const digit = n % 10;
    const word = n >= 11 && n <= 14 ? 'смен' :
      digit === 1 ? 'смена' : digit >= 2 && digit <= 4 ? 'смены' : 'смен';
    return n + ' ' + word + ' по 8 ч';
  }

  function expenses(raw) {
    const value = raw.trim();
    if (!value) return null;
    if (!/^(?:\d{1,7}|\d{1,3}(?:[ \u00a0\u202f]\d{3}){1,2})$/.test(value)) return NaN;
    const amount = Number(value.replace(/\s/g, ''));
    return amount <= 9999999 ? amount : NaN;
  }

  function setPlan(value) {
    if (plan.value === value) return;
    plan.value = value;
    plan.dispatchEvent(new Event('input', {bubbles:true}));
  }

  function calculate() {
    let base = 0;
    let extras = 0;
    let badCount = false;
    let badSum = false;
    const missing = [];
    const items = [];
    for (const machine of machines) {
      const {box, key, title, rate, shifts, extra} = machine;
      box.hidden = mode.value !== 'both' && mode.value !== key;
      if (box.hidden) continue;
      const raw = shifts.value.trim();
      const n = Number(raw);
      const valid = /^\d{1,2}$/.test(raw) && n >= 1 && n <= 31;
      const amount = expenses(extra.value);
      shifts.setAttribute('aria-invalid', String(!valid));
      extra.setAttribute('aria-invalid', String(Number.isNaN(amount)));
      if (!valid) badCount = true;
      if (Number.isNaN(amount)) badSum = true;
      if (amount === null) missing.push(title);
      else extras += amount;
      if (valid) {
        base += rate * n;
        items.push(title + ' — ' + duration(n));
      }
    }

    let message;
    if (badCount || !items.length) {
      message = 'Укажите от 1 до 31 полной смены для каждой выбранной машины.';
    } else if (badSum) {
      message = 'Проверьте суммы подачи и доплат. Нужны целые рубли от 0 до 9 999 999.';
    } else {
      message = 'Стоимость смен — ' + rub(base) + '. ';
      message += missing.length
        ? 'Не указаны подача и доплаты для ' + missing.map(title => '«' + title + '»').join(' и ') + '.'
        : 'Итого по вашим данным — ' + rub(base + extras) + '.';
    }
    result.textContent = message;
    apply.disabled = badCount || badSum || !items.length;
    const next = apply.disabled ? '' : items.join('. ');
    if (plan.value && plan.value !== next) setPlan('');
    return next;
  }

  block.addEventListener('input', calculate);
  block.addEventListener('change', calculate);
  apply.addEventListener('click', () => {
    const next = calculate();
    if (!next) return;
    setPlan(next);
    (get('order') || order).scrollIntoView({block:'start'});
  });
  get('company-reset').addEventListener('click', () => {
    mode.value = 'lift';
    machines.forEach(machine => {
      machine.shifts.value = '1';
      machine.extra.value = '';
    });
    setPlan('');
    calculate();
  });
  calculate();
  block.hidden = false;
})();
