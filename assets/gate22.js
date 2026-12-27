// В заявку попадают только фактические ограничения со слов заказчика.
(() => {
  const id = key => document.getElementById(key);
  const panel = id('g22-panel');
  const form = id('orderForm');
  if (!panel || !form) return;

  const result = id('g22-result');
  const initial = result.textContent;
  const apply = id('g22-apply');
  const clear = id('g22-clear');
  const fields = [
    [id('g22-width'), 'ширина', 'м', 2500],
    [id('g22-height'), 'высота', 'м', 3500],
    [id('g22-mass'), 'допустимая полная масса', 'т']
  ];
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.id = 'g22-detail';
  detail.className = 'ym-hide-content ym-disable-keys';
  detail.dataset.liftDetail = 'Условия въезда';
  const note = document.createElement('p');
  note.className = 'ym-hide-content';
  note.hidden = true;
  form.prepend(note, detail);

  function attach(value) {
    if (detail.value === value) return;
    detail.value = value;
    note.textContent = value ? 'Условия въезда: ' + value : '';
    note.hidden = !value;
    id('g22-next').hidden = !value;
    // app.js сбрасывает устаревший текст и ожидающее подтверждение копирования.
    detail.dispatchEvent(new Event('input', {bubbles:true}));
  }

  const format = n => String(n / 1000).replace('.', ',');
  function dimension(label, value, size) {
    const title = label[0].toUpperCase() + label.slice(1) + ' проезда';
    if (value === size) return title + ' совпадает с габаритом машины. Запаса нет.';
    return title + (value < size ? ' меньше' : ' больше') + ' на ' + format(Math.abs(value - size)) + ' м.';
  }

  function mass(value) {
    if (value < 8400) return 'Лимит полной массы ниже обоих значений завода.';
    if (value === 8400) return 'Лимит полной массы совпадает с 8,4 т и ниже 8,7 т.';
    if (value < 8700) return 'Лимит полной массы выше 8,4 т, но ниже 8,7 т.';
    if (value === 8700) return 'Лимит полной массы совпадает с 8,7 т. Запаса по этому значению нет.';
    return 'Лимит полной массы выше обоих значений завода.';
  }

  function refresh() {
    const parts = [];
    const messages = [];
    let invalid = false;
    for (const [field, label, unit, size] of fields) {
      const raw = field.value.trim();
      field.removeAttribute('aria-invalid');
      if (!raw) continue;
      const value = Math.round(Number(raw.replace(',', '.')) * 1000);
      if (!/^\d+(?:[.,]\d{1,3})?$/.test(raw) || !Number.isSafeInteger(value) || value <= 0) {
        field.setAttribute('aria-invalid', 'true');
        messages.push('Поле «' + label + '» — укажите положительное число с точностью до трёх знаков после запятой.');
        invalid = true;
        continue;
      }
      parts.push(label + ' ' + format(value) + ' ' + unit);
      messages.push(size ? dimension(label, value, size) : mass(value));
    }
    const value = !invalid && parts.length ? parts.join(', ') + '. Прошу проверить проезд выбранной машины.' : '';
    if (detail.value && detail.value !== value) {
      attach('');
      messages.push('Прежние условия убраны из заявки.');
    }
    apply.disabled = !value || !!detail.value;
    clear.disabled = !fields.some(([field]) => field.value);
    if (parts.length) messages.push('Проезд не подтверждён.');
    if (detail.value) messages.push('Условия добавлены в заявку.');
    result.textContent = messages.join(' ') || initial;
    return value;
  }

  function reset() {
    fields.forEach(([field]) => { field.value = ''; });
    attach('');
    refresh();
  }
  apply.addEventListener('click', () => {
    const value = refresh();
    if (!value) return;
    attach(value);
    refresh();
  });
  clear.addEventListener('click', reset);
  for (const event of ['input', 'change']) panel.addEventListener(event, refresh);
  form.addEventListener('reset', reset);
  form.addEventListener('submit', refresh, true);
  window.addEventListener('pageshow', refresh);
  refresh();
  panel.hidden = false;
})();
