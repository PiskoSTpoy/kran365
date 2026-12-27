// Время у общих ворот остаётся в форме и попадает в текст только по кнопке.
(() => {
  const byId = id => document.getElementById(id);
  const panel = byId('sh-times');
  const form = byId('orderForm');
  const mode = byId('local-mode');
  if (!panel || !form || !mode) return;
  const fields = [...panel.querySelectorAll('input[type="time"]')];
  const output = byId('sh-result');
  const apply = byId('sh-apply');
  const town = byId('f-order-area');
  const box = document.createElement('div');
  box.id = 'sh-selected';
  box.hidden = true;
  const label = document.createElement('span');
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.dataset.liftDetail = 'Общие ворота, время по Москве';
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.textContent = 'Убрать график из заявки';
  box.append(label, detail, remove);
  byId('local-summary').after(box);

  function compare() {
    apply.disabled = true;
    for (const f of fields) f.removeAttribute('aria-invalid');
    const times = fields.map(f => f.value);
    if (times.some(t => !/^\d\d:\d\d$/.test(t))) {
      output.textContent = 'Для сравнения заполните все четыре поля.';
      return '';
    }
    const [a,b,c,d] = times.map(t => Number(t.slice(0,2)) * 60 + Number(t.slice(3)));
    if (a >= b || c >= d) {
      const truck = a >= b;
      fields[truck ? 1 : 3].setAttribute('aria-invalid','true');
      output.textContent = (truck ? 'Фура' : 'Автовышка') +
        ' должна выехать позже заезда в тот же день. Для ночного графика укажите даты и часы в комментарии.';
      return '';
    }
    const minutes = Math.min(b,d) - Math.max(a,c);
    const result = minutes > 0
      ? 'Пересечение с ' + times[a >= c ? 0 : 2] + ' до ' + times[b <= d ? 1 : 3] + ' — ' + minutes + ' мин.'
      : minutes === 0 ? 'Один заезд сразу после другого, без перерыва.'
      : (a < c ? 'Сначала фура.' : 'Сначала автовышка.') + ' Перерыв — ' + (-minutes) + ' мин.';
    output.textContent = result;
    apply.disabled = false;
    return 'Фура и разгрузка ' + times[0] + '–' + times[1] + '. Автовышка у светильников ' +
      times[2] + '–' + times[3] + '. ' + result + ' Прошу согласовать очерёдность.';
  }

  function setDetail(text) {
    if (detail.value === text) return;
    label.textContent = detail.value = text;
    box.hidden = !text;
    detail.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function reset() {
    for (const f of fields) f.value = '';
    setDetail('');
    compare();
  }
  for (const event of ['input','change']) {
    panel.addEventListener(event, () => {
      setDetail('');
      compare();
    });
    town.addEventListener(event, reset);
    mode.addEventListener(event, () => {
      if (mode.value !== 'both') setDetail('');
    });
  }
  form.addEventListener('reset', reset);
  remove.addEventListener('click', () => setDetail(''));
  apply.addEventListener('click', () => {
    const text = compare();
    if (!text) return;
    mode.value = 'both';
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    setDetail(text);
    byId('local-summary').focus({preventScroll:true});
    byId('order').scrollIntoView({block:'start'});
  });
  panel.hidden = false;
  compare();
})();
