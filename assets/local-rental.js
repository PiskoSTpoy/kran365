// Сроки задаются независимо. Учитываем только активную технику, даже если клиент уже заполнял другую.
(() => {
  const el = id => document.getElementById(id);
  const form = el('orderForm');
  const choice = el('local-mode');
  const result = el('local-total');
  const quote = el('local-quote');
  if (!form || !choice || !result || !quote) return;

  const machines = ['crane','lift'].map(key => ({
    key, label: key === 'crane' ? 'Автокран' : 'Автовышка',
    unit: key === 'crane' ? 'т' : 'м',
    group: el('local-' + key),
    model: el('local-' + key + '-class'),
    count: el('local-' + key + '-shifts')
  }));
  const money = value => value.toLocaleString('ru-RU') + '\u00a0₽';

  function update() {
    const lines = [];
    let sum = 0;
    let complete = true;
    for (const machine of machines) {
      const {key, label, group, model, count, unit} = machine;
      const active = choice.value === 'both' || choice.value === key;
      group.hidden = !active;
      group.disabled = !active;
      group.querySelectorAll('[data-local-detail]').forEach(field => {
        if (active) field.dataset.liftDetail = field.dataset.localDetail;
        else field.removeAttribute('data-lift-detail');
      });
      if (!active) continue;
      const price = Number(model.selectedOptions[0]?.dataset.price);
      const title = label + (model.value ? ' ' + model.value + ' ' + unit : ', нужен подбор');
      const shifts = Number(count.value);
      if (price && shifts > 0) {
        sum += price * shifts;
        lines.push(title + ' — ' + money(price) + ' × ' + shifts + ' = ' + money(price * shifts));
      } else {
        complete = false;
        const term = shifts > 0 ? 'смен — ' + shifts : count.selectedOptions[0].textContent.toLowerCase();
        lines.push(title + ', ' + term + '. ' + (count.value === 'short'
          ? 'Уточните минимальную оплату и выезд.' : 'Цена по запросу.'));
      }
    }
    const overnight = el('local-overnight');
    const showStay = !machines[0].group.hidden &&
      (Number(machines[0].count.value) > 1 || machines[0].count.value === 'long');
    overnight.closest('[data-local-stay]').hidden = !showStay;
    if (showStay) overnight.dataset.liftDetail = 'Кран между сменами';
    else overnight.removeAttribute('data-lift-detail');
    if (complete && lines.length) lines.push('Без подачи и доплат — от ' + money(sum) + '.');
    else if (lines.length === 2) lines.push('Общая сумма после уточнения обеих ставок.');
    result.textContent = lines.join('\n');
    quote.value = lines.length ? result.textContent + '\nПрошу указать стоимость подачи, часы в смене и итог с доплатами.' : '';
  }

  function selectMode(value) {
    choice.value = value;
    choice.dispatchEvent(new Event('change', {bubbles:true}));
    // Смена режима может сдвинуть форму на мобильном экране.
    requestAnimationFrame(() => el('order').scrollIntoView({block:'start'}));
  }

  form.addEventListener('change', update);
  form.addEventListener('input', event => {
    if (event.target.tagName === 'SELECT') update();
  });
  form.addEventListener('submit', update, true);
  window.addEventListener('pageshow', update);
  // На части страниц есть подробный расчёт крана с печатью сметы.
  const transfer = el('kk-request');
  if (transfer) transfer.addEventListener('click', event => {
    const source = el('kk-type');
    const selected = /^\/avtokrany\/(\d+)-tonn\/$/.exec(source.value);
    const shifts = el('kk-shifts');
    if (!selected || !shifts.value || !shifts.checkValidity()) {
      event.preventDefault();
      (selected ? shifts : source).focus();
      return;
    }
    machines[0].model.value = selected[1];
    machines[0].count.value = String(shifts.valueAsNumber);
    const parking = el('kk-overnight');
    el('local-overnight').value = shifts.valueAsNumber > 1 && parking.value
      ? parking.selectedOptions[0].textContent.trim() : '';
    selectMode(['lift','both'].includes(choice.value) ? 'both' : 'crane');
  });

  // Обычный клик заполняет городскую форму. В новой вкладке открывается карточка с тем же выбором.
  document.querySelectorAll('[data-local-pick]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const lift = machines[1];
      event.preventDefault();
      lift.model.value = link.dataset.localPick;
      lift.count.value = link.dataset.shifts;
      selectMode('lift');
      lift.model.focus({preventScroll: true});
    });
  });
  document.querySelectorAll('[data-order-crane]').forEach(link => {
    link.addEventListener('click', () => {
      const match = /^Автокран (\d+) т, смен: (\d+)$/.exec(link.dataset.orderCrane);
      if (!match) return;
      machines[0].model.value = match[1];
      machines[0].count.value = match[2];
      selectMode('crane');
    });
  });
  document.querySelectorAll('[data-local-mode]').forEach(link => {
    link.addEventListener('click', () => {
      const mode = link.dataset.localMode;
      if (link.dataset.class) {
        const defaults = link.dataset.class.split(',');
        for (const machine of machines) {
          if (mode !== 'both' && mode !== machine.key) continue;
          machine.model.value = defaults.shift();
          machine.count.value = '1';
        }
      }
      selectMode(mode);
    });
  });
  document.querySelectorAll('[data-local-plan]').forEach(link => {
    link.parentElement.hidden = false;
    link.addEventListener('click', () => {
      const plan = link.dataset.localPlan.split(',');
      machines.forEach(({model,count}, i) => {
        model.value = plan[2*i];
        count.value = plan[2*i+1];
      });
      selectMode('both');
    });
  });
  update();
  document.querySelector('.local-actions').classList.add('is-ready');
})();
