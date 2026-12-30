// Сравниваем полные смены, не назначая их по длительности работы.
(() => {
  const get = id => document.getElementById(id);
  const block = get('lobnya-facade');
  const form = get('orderForm');
  const plan = get('f-lobnya-plan');
  const kind = get('f-lobnya-kind');
  if (!block || !form || !plan || !kind) return;

  const rate = Number(block.dataset.rate);
  if (!Number.isSafeInteger(rate) || rate <= 0) return;
  const fields = ['lf-yard', 'lf-street', 'lf-extra'].map(get);
  const result = get('lf-result');
  const status = get('lf-status');
  const apply = get('lf-apply');
  const rub = value => value.toLocaleString('ru-RU').replace(/\s/g, ' ') + ' ₽';
  const shift = 480;

  function writePlan(text) {
    if (plan.value === text) return;
    plan.value = text;
    plan.dispatchEvent(new Event('input', {bubbles:true}));
  }

  function calculate() {
    const raw = fields.map(field => field.value.trim());
    const [yard, street, extra] = raw.map(Number);
    const total = yard + street + extra;
    if (!raw.every(value => /^[0-9]+$/.test(value)) ||
        !Number.isSafeInteger(total) || yard < 1 || street < 1) {
      result.textContent = 'Заполните все три поля. Для каждого фасада укажите не менее 1 минуты, для дополнительных затрат времени — 0 или больше.';
      apply.disabled = true;
      return '';
    }

    let timing;
    if (total > shift) {
      timing = 'Лимит одной смены превышен на ' + (total - shift) +
        ' мин. Уточните график и стоимость дополнительного времени.';
    } else if (total === shift) {
      timing = 'Ровно 8 часов, без запаса времени.';
    } else {
      timing = 'До конца 8-часовой смены остаётся ' + (shift - total) + ' мин.';
    }
    const summary = 'Автовышка 28 м. Со двора ' + yard + ' мин, с улицы ' + street +
      ' мин, дополнительно ' + extra + ' мин. Всего ' + total + ' мин. ' + timing;
    const comparison = 'Для сравнения по ставке за 8 часов с оператором и топливом. Одна полная смена — ' +
      rub(rate) + ', две полные смены — ' + rub(2 * rate) +
      '. Подача оплачивается при каждом выезде отдельно. Количество смен и итоговую цену согласуем по адресу и графику.';
    result.textContent = summary + ' ' + comparison;
    apply.disabled = false;
    return summary + ' Прошу сравнить варианты графика с учётом подачи каждого выезда. ' + comparison;
  }

  function changed() {
    const saved = !!plan.value;
    writePlan('');
    status.textContent = saved ? 'Прежний план удалён из заявки. Внесите обновлённый план.' : '';
    calculate();
  }

  fields.forEach(field => field.addEventListener('input', changed));
  kind.addEventListener('change', () => {
    if (plan.value && !['Автовышка', 'Обе машины'].includes(kind.value)) {
      writePlan('');
      status.textContent = 'План автовышки удалён из заявки при смене техники.';
    }
  });
  apply.addEventListener('click', () => {
    const text = calculate();
    if (!text) return;
    if (!kind.value) {
      kind.value = 'Автовышка';
      kind.dispatchEvent(new Event('change', {bubbles:true}));
    }
    if (!['Автовышка', 'Обе машины'].includes(kind.value)) {
      writePlan('');
      status.textContent = 'План не добавлен. Выберите в заявке «Автовышка» или «Обе машины».';
      return;
    }
    writePlan(text);
    status.textContent = 'План добавлен в заявку. Укажите адрес и время доступа к каждой стороне дома.';
  });

  function clear() {
    fields.forEach(field => { field.value = ''; });
    writePlan('');
    status.textContent = '';
    calculate();
  }
  get('lf-clear').addEventListener('click', clear);
  form.addEventListener('reset', clear);
  block.hidden = false;
  changed();
})();
