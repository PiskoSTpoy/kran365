// Короткий выезд и две смены вышки. Время и суммы остаются в заявке.
(() => {
  const el = id => document.getElementById(id);
  const panel = el('kl-compare');
  const form = el('orderForm');
  if (!panel || !form) return;
  const fees = ['kl-first', 'kl-night', 'kl-again'].map(el);
  const plan = el('kl-plan');
  const summary = el('kl-result');
  const apply = el('kl-apply');
  const mode = el('local-mode');
  const town = el('f-order-area');
  const height = el('local-lift-class');
  const count = el('local-lift-shifts');
  const short = el('kl-short');
  if (short) {
    const start = el('kl-start');
    const end = el('kl-end');
    const hours = el('kl-hours');
    const timeNote = el('kl-time-note');
    const compare = el('local-time-compare');

    function updateTime() {
      const active = (mode.value === 'lift' || mode.value === 'both') && count.value === 'short';
      short.hidden = !active;
      start.disabled = end.disabled = !active;
      if (!active) start.value = end.value = '';
      const a = start.value;
      const b = end.value;
      let interval = '';
      if (a && b && a !== b) {
        const minutes = (1440 + (end.valueAsNumber - start.valueAsNumber) / 60000) % 1440;
        interval = 'Доступ с ' + a + ' до ' + b + (b < a ? ' следующего дня' : '') +
          ' МСК. На площадке ' + Math.floor(minutes / 60) + ' ч ' + minutes % 60 + ' мин.';
      } else if (a && b) {
        interval = 'Начало и конец совпадают (' + a + ' МСК). Уточните время выезда.';
      } else if (a || b) {
        interval = a ? 'Въезд с ' + a + ' МСК. Уточните время выезда.'
          : 'Освободить площадку к ' + b + ' МСК. Уточните время въезда.';
      }
      hours.textContent = interval || (active ? 'Укажите время въезда и выезда, чтобы узнать длительность доступа.' : '');
      // Общая форма уже просит две сметы при отмеченном сравнении.
      const request = compare?.checked
        ? 'Для сравнения возьмите смену 8 ч. В обоих расчётах учтите ожидание и переезды.'
        : 'Прошу сравнить короткий выезд с учётом минимальной оплаты и смену 8 ч. ' +
          'В обоих расчётах учтите подачу, ожидание и переезды.';
      timeNote.value = interval ? interval + ' ' + request : '';
    }

    // Ссылки каталога меняют срок программно и отправляют change на выбор техники.
    for (const event of ['input', 'change', 'submit']) form.addEventListener(event, updateTime, true);
    form.addEventListener('reset', () => queueMicrotask(updateTime));
    window.addEventListener('pageshow', updateTime);
    el('kl-hours-pick')?.addEventListener('click', event => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      requestAnimationFrame(() => {
        if (!short.hidden) short.scrollIntoView({block:'center', behavior:'instant'});
      });
    });
    updateTime();
  }
  const base = Number(panel.dataset.rate) * 2;
  const amount = n => n.toLocaleString('ru-RU') + ' ₽';
  const box = document.createElement('div');
  box.id = 'kl-applied';
  box.hidden = true;
  const note = document.createElement('span');
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.dataset.liftDetail = 'Автовышка между сменами';
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.textContent = 'Убрать сравнение из заявки';
  box.append(note, detail, remove);
  el('local-total').after(box);

  function price(field) {
    const raw = field.value.trim();
    const valid = /^(?:\d{1,9}|\d{1,3}(?:[ \u00a0\u202f]\d{3}){1,2})$/.test(raw);
    field.setAttribute('aria-invalid', String(!!raw && !valid));
    return valid ? Number(raw.replace(/\s/g, '')) : null;
  }
  function check() {
    const [first, night, again] = fees.map(price);
    const invalid = fees.find(f => f.getAttribute('aria-invalid') === 'true');
    apply.disabled = !!invalid;
    if (invalid) {
      summary.textContent = 'Укажите сумму в целых рублях от нуля или оставьте поле пустым.';
      return '';
    }
    const lines = [];
    const part = (name, fee) => {
      const value = fee === null ? 'уточнить' : amount(fee);
      const total = first !== null && fee !== null ? '. Две смены с подачей от ' + amount(base + first + fee) : '';
      return name + ' — ' + value + total + '.';
    };
    if (plan.selectedIndex !== 2) lines.push(part('Ночная стоянка', night));
    if (plan.selectedIndex !== 1) lines.push(part('Повторная подача', again));
    if (!plan.selectedIndex && night !== null && again !== null) {
      lines.push(night === again ? 'Стоимость вариантов одинакова.' :
        (night < again ? 'Со стоянкой' : 'С повторной подачей') +
        ' дешевле на ' + amount(Math.abs(night - again)) + '.');
    }
    if (first === null) lines.unshift('Первая подача — уточнить.');
    else lines.unshift('Первая подача — ' + amount(first) + '.');
    summary.textContent = lines.join('\n');
    return plan.value + '. Расчёт только для вышки 28 м на две смены по данным заказчика, без других доплат.\n' +
      summary.textContent;
  }

  const fields = [mode, town, height, count, el('local-crane-class'), el('local-crane-shifts')];
  const selection = () => fields.map(f => f.value).join('|');
  let previous = selection();
  function clear(reset) {
    if (reset) {
      fees.forEach(field => { field.value = ''; });
      plan.selectedIndex = 0;
    }
    if (detail.value) {
      detail.value = note.textContent = '';
      box.hidden = true;
      detail.dispatchEvent(new Event('input', {bubbles:true}));
    }
    check();
  }
  function reconcile() {
    if (previous !== selection() || (!box.hidden && !el('local-lift-check').hidden)) {
      previous = selection();
      clear(true);
    }
  }
  panel.addEventListener('input', () => clear(false));
  panel.addEventListener('change', () => clear(false));
  remove.addEventListener('click', () => clear(true));
  form.addEventListener('change', reconcile);
  form.addEventListener('input', reconcile);
  form.addEventListener('submit', reconcile, true);
  form.addEventListener('reset', () => clear(true));
  apply.addEventListener('click', () => {
    const text = check();
    if (!text) return;
    mode.value = mode.value === 'both' ? 'both' : 'lift';
    height.value = '28';
    count.value = '2';
    previous = selection();
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    if (!el('local-lift-check').hidden) {
      const point = el('f-local-height');
      point.closest('details').open = true;
      point.focus();
      return;
    }
    note.textContent = detail.value = text;
    box.hidden = false;
    el('order').scrollIntoView({block:'start'});
    (el('local-summary') || height).focus({preventScroll:true});
  });
  panel.hidden = false;
  check();
})();
