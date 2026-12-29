// Автокран для замены оборудования. В ссылках и CSV нет данных формы.
(() => {
  const byId = id => document.getElementById(id);
  const block = byId('roof-visits');
  const budget = byId('steel-budget');
  const order = byId('orderForm');
  if (!block || !budget || !order) return;
  const date = document.currentScript.dataset.priceDate;
  const lines = byId('rv-lines');
  const result = byId('rv-result');
  const save = byId('rv-save');
  const pick = byId('rv-pick');
  const status = byId('rv-class');
  const fields = Array.from(lines.querySelectorAll('input'));
  const note = document.createElement('textarea');
  const summary = document.createElement('details');
  summary.className = 'ym-hide-content';
  summary.hidden = true;
  const label = document.createElement('summary');
  label.textContent = 'Сравнение выездов в заявке';
  const link = document.createElement('a');
  link.href = '#ozhidanie-ili-vyezd';
  link.textContent = 'Изменить условия выездов';
  note.rows = 5;
  note.className = 'input ym-disable-keys';
  note.setAttribute('aria-label', 'Сравнение выездов автокрана');
  note.readOnly = true;
  note.dataset.liftDetail = 'Сравнение выездов крана, без вышки';
  summary.append(label, note, link);
  byId('f-roof-operation').closest('.field').after(summary);
  const fmt = value => (value / 100).toLocaleString('ru-RU', {maximumFractionDigits:2});
  const rub = value => fmt(value) + ' ₽';
  const decimal = value => String(value / 100).replace('.', ',');
  let selection = {};
  let rows;

  function display(text, data) {
    rows = data;
    result.textContent = text;
    save.hidden = !rows;
    save.style.display = rows ? '' : 'none';
    summary.hidden = !rows;
    const message = rows ? status.textContent + '\n' + text : '';
    if (note.value !== message) {
      note.value = message;
      note.dispatchEvent(new Event('input', {bubbles:true}));
    }
  }
  function clear() {
    for (const input of fields) {
      input.value = '';
      input.removeAttribute('aria-invalid');
    }
  }
  function compare() {
    const {swap, tonnes, ready, rate} = selection;
    const active = !!(rate && tonnes && ready);
    lines.hidden = !active;
    pick.hidden = active;
    status.textContent = active ? 'Кран ' + tonnes + ' т, ставка за смену от ' +
      rub(rate * 100) + ' по прайсу от ' + date + ' г.' : '';
    if (!active) return display(swap && rate && !ready ?
      'Сначала проверьте предупреждения в расчёте смен. Итоги сравнения сняты.' : '');

    const values = {};
    const missing = [];
    let invalid = false;
    for (const input of fields) {
      const key = input.id.slice(3);
      const raw = input.value.trim();
      const match = /^(\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:[,.](\d{1,2}))?$/.exec(raw);
      const amount = match ? Number(match[1].replace(/\s/g, '') + (match[2] || '').padEnd(2, '0')) : NaN;
      const fault = !!raw && (!Number.isSafeInteger(amount) || amount > (key === 'hours' ? 99900 : 9999999999));
      input.setAttribute('aria-invalid', String(fault));
      if (fault) invalid = true;
      if (!raw) missing.push(input.closest('label').textContent.trim());
      values[key] = amount;
    }
    if (invalid) return display('Проверьте числа. Укажите от 0 до 999 часов и суммы меньше 100 млн ₽, до двух знаков после запятой.');
    if (missing.length) return display('Для сравнения осталось заполнить ' + missing.length + ' из 6 полей. Сначала — ' + missing[0] + '.');
    // Все денежные суммы в копейках. Время — в сотых долях часа.
    const {one, extra, hours, rate:hourly, both, more} = values;
    const shift = rate * 100;
    const waiting = Math.round(hours * hourly / 100);
    const single = shift + one + extra + waiting;
    const repeat = 2 * shift + both + more;
    const threshold = repeat - (shift + one + extra);
    const verdict = single === repeat ? 'По введённым условиям расходы равны.' :
      (single < repeat ? 'Один выезд' : 'Два выезда') + ' дешевле на ' + rub(Math.abs(repeat - single)) + '.';
    const point = threshold < 0 ? 'Два выезда дешевле даже без ожидания.' :
      'При оплате ожидания свыше ' + rub(threshold) + ' дешевле два выезда.';
    const summary = [
      'Ожидание ' + fmt(hours) + ' ч × ' + rub(hourly) + '/ч = ' + rub(waiting) + '.',
      'Один выезд от ' + rub(single) + ' (подача и возврат ' + rub(one) + ', доплаты без ожидания ' + rub(extra) + ').',
      'Два выезда от ' + rub(repeat) + ' (подача и возврат ' + rub(both) + ', доплаты ' + rub(more) + ').',
      verdict, point, 'Ориентиры по условиям заказчика. Требуется подтверждение обеих смет.'
    ].join('\n');
    display(summary, [
      ['КРАН365', 'Один выезд', 'Два выезда'],
      ['Класс автокрана, т', tonnes, tonnes], ['Полных смен', 1, 2],
      ['Ориентир за смену от, ₽', rate, rate],
      ['Подача и возврат, ₽', decimal(one), decimal(both)],
      ['Прочие доплаты, ₽', decimal(extra), decimal(more)],
      ['Платные часы сверх смены', decimal(hours), 'Учтены в доплатах, если есть'],
      ['Ожидание, ₽/ч', decimal(hourly), ''],
      ['Доплата за ожидание, ₽', decimal(waiting), ''],
      ['Сумма за смены, подачу, возврат и доплаты от, ₽', decimal(single), decimal(repeat)],
      ['Сравнение по условиям заказчика', verdict, point],
      ['Без вышки и цены оборудования. Сметы требуют подтверждения.'],
      ['Прайс от ' + date, 'https://kran365.ru/kran365-avtokrany.csv'],
      ['Расчёт', 'https://kran365.ru/uslugi/podem-na-kryshu/#ozhidanie-ili-vyezd']
    ]);
  }

  budget.addEventListener('roof-visits', event => {
    if (selection.tonnes !== event.detail.tonnes || selection.swap !== event.detail.swap) clear();
    selection = event.detail;
    block.hidden = false;
    compare();
  });
  byId('rv-task').addEventListener('click', event => {
    if (event.button || event.altKey || event.metaKey || event.ctrlKey || event.shiftKey) return;
    const work = byId('roof-work');
    work.value = 'Замена оборудования';
    work.dispatchEvent(new Event('input', {bubbles:true}));
  });
  lines.addEventListener('input', compare);
  byId('rv-clear').addEventListener('click', () => { clear(); compare(); fields[0].focus(); });
  save.addEventListener('click', () => {
    compare();
    if (!rows) return;
    const csv = rows.map(row => row.map(cell => '"' + String(cell).replace(/"/g, '""') + '"').join(';')).join('\r\n');
    const url = URL.createObjectURL(new Blob(['\uFEFF', csv], {type:'text/csv;charset=utf-8'}));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'kran365-vyezdy.csv';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  });
})();
