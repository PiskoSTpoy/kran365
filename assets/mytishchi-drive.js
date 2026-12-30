// Расходы на дорогу остаются в калькуляторе. В заявку передаём только вариант подачи.
(() => {
  const get = id => document.getElementById(id);
  const calc = get('my-calc');
  const form = get('orderForm');
  const mode = get('local-mode');
  const overnight = get('local-overnight');
  const quote = get('local-quote');
  const plan = get('f-my-plan');
  if (!calc || !form || !mode || !overnight || !quote || !plan) return;

  const kind = get('my-kind');
  const fields = ['single', 'parking', 'toll-one', 'double', 'toll-two'].map(key => get('my-' + key));
  const result = get('my-result');
  const status = get('my-status');
  const stay = get('my-stay');
  const again = get('my-return');
  const format = n => n.toLocaleString('ru-RU').replace(/\s/g, ' ') + ' ₽';
  let previousKind = kind.value;
  let selected = null;

  function notify(field) {
    for (const name of ['input', 'change']) field.dispatchEvent(new Event(name, {bubbles: true}));
  }

  function clear() {
    const old = selected;
    selected = null;
    get('my-applied').hidden = true;
    if (!plan.value) return;
    plan.value = '';
    if (old?.parking && overnight.value === old.parking) {
      overnight.value = '';
      notify(overnight);
    }
    notify(plan);
    status.textContent = 'Вариант подачи убран из заявки. При необходимости выберите его заново.';
  }

  function read(field) {
    const raw = field.value.trim();
    const valid = /^(?:\d{1,7}|\d{1,3}(?:[ \u00a0\u202f]\d{3}){1,2})$/.test(raw);
    const amount = valid ? Number(raw.replace(/\s/g, '')) : NaN;
    const invalid = !valid || amount > 9999999;
    field.setAttribute('aria-invalid', String(invalid && !!raw));
    return !raw ? null : invalid ? NaN : amount;
  }

  function update() {
    if (kind.value !== previousKind) {
      previousKind = kind.value;
      fields.forEach(field => { field.value = ''; });
    }
    const costs = fields.map(read);
    const complete = costs.every(Number.isInteger);
    stay.disabled = again.disabled = !complete;
    if (!complete) {
      result.textContent = costs.some(Number.isNaN)
        ? 'Проверьте суммы. Нужны целые рубли от 0 до 9 999 999.'
        : 'Заполните все пять сумм. Для уже включённых расходов укажите 0.';
      return false;
    }
    const base = Number(kind.selectedOptions[0].dataset.base);
    const [single, parking, tollOne, twice, tollTwo] = costs;
    const a = base + single + parking + tollOne;
    const b = base + twice + tollTwo;
    const difference = a === b ? 'Итоги равны.' :
      (a < b ? 'Со стоянкой' : 'С повторным выездом') + ' дешевле на ' + format(Math.abs(a - b)) + '.';
    result.textContent = [
      'Две смены — ' + format(base) + '. По вашим данным получаются такие суммы.',
      'Со стоянкой — ' + format(a) + '.',
      'С повторным выездом — ' + format(b) + '.',
      difference
    ].join('\n');
    return true;
  }

  function compatible() {
    const type = kind.value;
    return mode.value === type &&
      get('local-' + type + '-class').value === kind.selectedOptions[0].dataset.class &&
      get('local-' + type + '-shifts').value === '2' && quote.value.includes('₽');
  }

  function verify() {
    if (selected && (!compatible() || (selected.parking && selected.parking !== overnight.value))) clear();
  }

  function transfer(park) {
    if (!update()) return;
    clear();
    const type = kind.value;
    mode.value = type;
    get('local-' + type + '-class').value = kind.selectedOptions[0].dataset.class;
    get('local-' + type + '-shifts').value = '2';
    if (type === 'crane') overnight.selectedIndex = park ? 1 : 2;
    notify(mode);
    if (!compatible()) {
      if (type === 'crane') {
        overnight.value = '';
        notify(overnight);
      }
      status.textContent = 'Проверьте параметры в заявке. Нужен подбор техники, вариант подачи не добавлен.';
      return;
    }
    selected = {parking: type === 'crane' ? overnight.value : ''};
    plan.value = (park ? 'Со стоянкой на объекте. Прошу уточнить стоимость ночной стоянки.' :
      'С повторным выездом. Прошу согласовать время второго въезда.') +
      ' Укажите подачу и возврат за два дня, отдельно уточните, включён ли проезд по хорде.';
    get('my-applied').hidden = false;
    notify(plan);
    status.textContent = 'Вариант подачи добавлен в заявку.';
    get('order').scrollIntoView({block: 'start'});
  }

  for (const name of ['input', 'change']) {
    calc.addEventListener(name, () => { clear(); update(); });
    form.addEventListener(name, verify);
  }
  stay.addEventListener('click', () => transfer(true));
  again.addEventListener('click', () => transfer(false));
  get('my-remove').addEventListener('click', clear);
  get('my-reset').addEventListener('click', () => {
    fields.forEach(field => { field.value = ''; });
    clear();
    update();
  });
  form.addEventListener('submit', verify, true);
  form.addEventListener('reset', clear);
  window.addEventListener('pageshow', () => {
    if (!update() || !selected) clear();
    else verify();
  });
  update();
  calc.hidden = false;
})();
