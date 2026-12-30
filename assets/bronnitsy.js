// Один въезд, сначала кран, затем автовышка. Все интервалы в минутах МСК.
(() => {
  const get = id => document.getElementById(id);
  const calc = get('br-calc');
  const start = get('br-start');
  const end = get('br-end');
  const durations = ['br-crane', 'br-gap', 'br-lift'].map(get);
  const result = get('br-result');
  const apply = get('br-apply');
  const status = get('br-status');
  const kind = get('f-br-kind');
  const saved = get('f-br-plan');
  const box = get('br-applied');
  const remove = get('br-remove');
  if (!calc || !kind || !saved || !box || !remove) return;

  function clock(minutes) {
    const pad = n => String(n).padStart(2, '0');
    const day = Math.floor(minutes / 1440);
    const suffix = !day ? '' : day === 1 ? ' следующего дня' : ' (+' + day + ' сут.)';
    return pad(Math.floor(minutes / 60) % 24) + ':' + pad(minutes % 60) + suffix;
  }

  function schedule() {
    if (!start.value || !end.value || !start.validity.valid || !end.validity.valid) {
      return {error: 'Укажите, когда въезд открывается и когда обе машины должны покинуть объект.'};
    }
    const from = start.valueAsNumber / 60000;
    const until = end.valueAsNumber / 60000;
    if (from === until) return {error: 'Начало и конец совпадают. Укажите интервал короче суток.'};
    if (durations.some(el => !/^\d+$/.test(el.value) || !el.validity.valid)) {
      return {error: 'Укажите целые минуты от 1 до 1 440 для каждой машины. Для паузы можно указать 0.'};
    }
    const [crane, gap, lift] = durations.map(el => el.valueAsNumber);
    const close = until < from ? until + 1440 : until;
    const ready = from + crane + gap;
    const finish = ready + lift;
    const spare = close - finish;
    const lines = [
      'Один въезд, доступ с ' + clock(from) + ' до ' + clock(close) + ' (МСК).',
      'Автокран с ' + clock(from) + ' до ' + clock(from + crane) + ', затем пауза ' + gap + ' мин.',
      'Автовышка с ' + clock(ready) + ' до ' + clock(finish) + '.',
      'На объекте нужно ' + (finish - from) + ' мин, ' +
        (spare < 0 ? 'не хватает ' + (-spare) + ' мин. Нужно согласовать другое время.' :
          spare === 0 ? 'без запаса.' : 'запас ' + spare + ' мин.')
    ];
    if (crane > 480) lines.push('Автокран сверх 8 часов на ' + (crane - 480) + ' мин.');
    if (lift > 480) lines.push('Автовышка сверх 8 часов на ' + (lift - 480) + ' мин.');
    return {plan: lines.join('\n')};
  }

  function notify(field) {
    for (const name of ['input', 'change']) field.dispatchEvent(new Event(name, {bubbles: true}));
  }

  const place = get('br-place');
  const area = get('f-order-area');
  const links = Array.from(document.querySelectorAll('[data-br-card]'), link => [link, link.getAttribute('href')]);

  function syncLocation() {
    const selected = Array.from(place.options).find(option => option.dataset.town === area.value.trim());
    place.selectedIndex = selected ? selected.index : -1;
    const city = place.value === 'city';
    // В справочнике карточек есть город, но нет посёлка. Не передаём туда произвольный ввод.
    for (const [link, original] of links) {
      link.setAttribute('href', city ? original : original.replace(/place=[^&]+&/, ''));
    }
    get('br-location-note').textContent = city ? '' :
      'Место подачи указано в заявке на этой странице. При переходе в карточку модели впишите его вручную.';
  }

  place.addEventListener('change', () => {
    area.value = place.selectedOptions[0].dataset.town;
    notify(area);
  });
  area.addEventListener('input', syncLocation);
  area.addEventListener('change', syncLocation);
  window.addEventListener('pageshow', syncLocation);
  saved.form.addEventListener('reset', () => setTimeout(syncLocation, 0));
  get('br-destination').hidden = false;
  syncLocation();

  function clear() {
    box.hidden = true;
    if (!saved.value) return;
    saved.value = '';
    notify(saved);
    status.textContent = 'График убран. После изменений добавьте его заново.';
  }

  function update() {
    const {plan, error} = schedule();
    result.textContent = plan || error;
    apply.disabled = !plan;
    const text = plan ? 'Прошу проверить график.\n' + plan : '';
    if (kind.value !== 'Обе машины' || saved.value !== text) clear();
    return text;
  }

  for (const el of [start, end, ...durations, kind]) {
    el.addEventListener('input', update);
    el.addEventListener('change', update);
  }
  apply.addEventListener('click', () => {
    const text = update();
    if (!text) return;
    kind.value = 'Обе машины';
    notify(kind);
    saved.value = text;
    notify(saved);
    box.hidden = false;
    const link = document.createElement('a');
    link.href = '#order';
    link.textContent = 'Проверить адрес и запросить подачу';
    status.replaceChildren('График добавлен. ', link, '.');
  });
  remove.addEventListener('click', clear);
  saved.form.addEventListener('submit', update, true);
  saved.form.addEventListener('reset', clear);
  window.addEventListener('pageshow', update);
  calc.hidden = false;
  update();
})();
