(() => {
  const get = key => document.getElementById('hp-' + key);
  const plan = document.getElementById('hire-plan');
  if (!plan || !get('request')) return;
  const rows = get('rows');
  const summary = get('total');
  const draft = get('request');
  const print = document.createElement('article');
  print.id = 'hp-paper';
  print.className = 'ym-hide-content';
  print.hidden = true;
  document.body.append(print);
  const money = n => n.toLocaleString('ru-RU').replace(/\u00a0/g, ' ') + ' ₽';
  const input = (row, name) => row.querySelector('[data-key="' + name + '"]');
  const number = (str, digits) => {
    const s = str.replace(/[ \u00a0\u202f]/g, '');
    return s && /^\d+$/.test(s) && s.length <= digits ? Number(s) : NaN;
  };
  let valid, receipt;
  function refresh() {
    let work = 0, delivery = 0, open = 0, pending = 0;
    valid = true;
    const parts = ['Прошу прислать проект договора и смету по графику.'];
    [...rows.children].forEach((row, index) => {
      const select = input(row, 'kind');
      const label = select.selectedOptions[0].text;
      const rate = Number(plan.dataset[select.value]) || 0;
      const text = key => input(row, key).value.trim();
      const n = number(text('days'), 3);
      const trip = text('trip') ? number(text('trip'), 9) : null;
      const line = row.querySelector('[data-result]');
      row.querySelector('legend').textContent = 'Выезд ' + (index + 1);
      row.querySelector('[data-remove]').hidden = rows.children.length < 2;
      input(row, 'task').placeholder = select.value === 'lift' ? 'Высота, отступ от фасада и вес людей с инструментом' :
        select.value === 'other' ? 'Укажите тип машины и условия работы' : 'Груз с оснасткой, вылет в обеих точках и высота';
      if (!n || Number.isNaN(trip)) {
        valid = false;
        line.textContent = 'Укажите от 1 до 999 смен и сумму в целых рублях или оставьте расходы пустыми.';
        return;
      }
      if (!rate) open++;
      if (trip === null) pending++;
      else delivery += trip;
      work += rate * n;
      const subtotal = rate ? money(rate * n) + ' за работу' : 'Ставку уточнить';
      const fee = trip === null ? 'подачу и доплаты уточнить' : 'подача и доплаты по моим данным ' + money(trip);
      line.textContent = subtotal + ', ' + fee + '.';
      parts.push((index + 1) + '. ' + label + ', смен по 8 ч — ' + n + '.\n' +
        'Место: ' + (text('place') || 'уточнить') + '. График: ' + (text('dates') || 'уточнить') +
        '.\nЗадача: ' + (text('task') || 'уточнить') + '.\n' + line.textContent);
    });
    if (!valid) summary.textContent = 'Проверьте значения в строках графика.';
    else if (open) summary.textContent = 'Нужны ставки по строкам без цены. Общую сумму подтвердит диспетчер.';
    else if (pending) summary.textContent = 'Работа без подачи и доплат — ' + money(work) + '. Осталось уточнить расходы по строкам: ' + pending + '.';
    else summary.textContent = 'Предварительно за работу, подачу и доплаты по вашим данным — ' + money(work + delivery) + '.';
    parts.push(summary.textContent);
    parts.push('Уточните порядок оплаты, НДС, простой, перенос выезда и документы после работ.');
    if (get('terms').value.trim()) parts.push(get('terms').value.trim());
    draft.value = valid ? parts.join('\n\n') : '';
    draft.dispatchEvent(new Event('input', {bubbles:true}));
    get('download').disabled = get('print').disabled = !valid;
    receipt = valid ? 'КРАН365   /   Заявка к договору аренды техники\n\n' + draft.value +
       '\n\nКРАН365   ·   +7 (905) 553-58-69   ·   kran365.ru\nДля согласования. Заявка не отправлена.' : '';
    get('add').disabled = rows.children.length >= 10;
  }
  function append(kind) {
    const row = get('row').content.firstElementChild.cloneNode(true);
    input(row, 'kind').value = kind;
    rows.append(row);
    row.querySelector('[data-remove]').addEventListener('click', () => {
      if (rows.children.length > 1) row.remove();
      refresh();
    });
    refresh();
    return row;
  }
  plan.addEventListener('input', e => {
    if (['kind','days','place','dates','task'].includes(e.target.dataset.key)) {
      input(e.target.closest('fieldset'), 'trip').value = '';
    }
    refresh();
  });
  get('add').addEventListener('click', () => input(append('other'), 'kind').focus());
  get('print').addEventListener('click', () => {
    if (!valid) return;
    print.textContent = receipt;
    document.body.classList.add('hp-print');
    try { window.print(); } finally {
      document.body.classList.remove('hp-print');
      print.textContent = '';
    }
  });
  get('download').addEventListener('click', () => {
    if (!valid) return;
    const blob = new Blob(['\uFEFF' + receipt.replace(/\n/g, '\r\n')], {type:'text/plain;charset=utf-8'});
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = 'kran365-zayavka-k-dogovoru.txt';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  });
  draft.form.addEventListener('submit', event => {
    if (valid) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    summary.scrollIntoView({block:'center'});
  }, true);
  plan.hidden = false;
  const mode = {'#grafik-25':'crane','#grafik-50':'50','#grafik-60':'60','#grafik-28':'lift'}[location.hash];
  append(mode || 'other');
  if (mode) document.getElementById('grafik').scrollIntoView({block:'start'});
})();