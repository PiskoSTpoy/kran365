// Схема въездов остаётся в этой вкладке. Отдельные поля не передаются в ссылки.
(() => {
  const id = name => document.getElementById(name);
  const panel = id('es-entry');
  const mode = id('local-mode');
  const area = id('f-order-area');
  const summary = id('local-summary');
  const form = id('orderForm');
  if (!panel || !mode || !area || !summary || !form) return;

  const machines = ['crane','lift'].map(key => {
    const field = suffix => id('es-' + key + '-' + suffix);
    return {
      name:key === 'crane' ? 'Автокран' : 'Автовышка',
      park:field('park'), gate:field('gate'), point:field('point'), time:field('time')
    };
  });
  const apply = id('es-apply');
  const hint = id('es-hint');
  const intro = hint.textContent;
  const box = document.createElement('div');
  box.id = 'es-selected';
  box.hidden = true;
  const text = document.createElement('span');
  text.className = 'ym-hide-content';
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.id = 'es-detail';
  detail.dataset.liftDetail = 'Подача в Есипово';
  const edit = document.createElement('a');
  edit.href = '#esipovo';
  edit.textContent = 'Изменить';
  const remove = document.createElement('button');
  remove.id = 'es-remove';
  remove.type = 'button';
  remove.textContent = 'Убрать въезды из заявки';
  box.append(text, detail, edit, remove);
  summary.after(box);

  function attach(value) {
    if (detail.value === value) return;
    text.textContent = detail.value = value;
    box.hidden = !value;
    detail.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function inPark() {
    return ['солнечногорск','есипово'].includes(area.value.trim().toLowerCase());
  }
  function refresh() {
    attach('');
    apply.disabled = !inPark() || machines.some(m => !m.park.value);
    hint.textContent = !inPark() ? 'Для этого парка выберите в заявке Солнечногорск или Есипово.' : apply.disabled ? intro : machines[0].park.value !== machines[1].park.value
      ? 'Очереди указаны по-разному. Приложите отдельную схему проезда для каждой машины.'
      : 'Даже при общем въезде сверяйте ворота и время доступа для каждой машины.';
  }
  function clear(m) {
    m.gate.value = m.point.value = m.time.value = '';
  }
  function reset() {
    machines.forEach(m => { m.park.value = ''; clear(m); });
    refresh();
  }
  function line(m) {
    const park = m.park.value === 'other' ? 'очередь уточнить' : 'Есипово ' + m.park.value;
    const gate = m.gate.value.trim() || 'уточнить';
    const point = m.point.value.trim() || 'уточнить';
    const time = m.time.value.trim() || 'уточнить';
    return m.name + ' — ' + park + '. КПП — ' + gate + '. Место работ — ' + point + '. Доступ — ' + time;
  }

  machines.forEach(m => m.park.addEventListener('change', () => clear(m)));
  for (const event of ['input','change']) {
    panel.addEventListener(event, e => {
      if (event === 'input' || e.target.tagName === 'SELECT') refresh();
    });
    area.addEventListener(event,reset);
    mode.addEventListener(event,() => { if (mode.value !== 'both') attach(''); });
  }
  remove.addEventListener('click',refresh);
  form.addEventListener('reset',reset);
  apply.addEventListener('click', () => {
    if (!inPark() || apply.disabled) return;
    mode.value = 'both';
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    attach(machines.map(line).join('\n'));
    summary.focus({preventScroll:true});
    id('order').scrollIntoView({block:'start'});
  });
  panel.hidden = false;
  refresh();
})();
